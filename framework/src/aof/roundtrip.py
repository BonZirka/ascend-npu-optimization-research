import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

CMD_LINE_RE = re.compile(r"^\[DEBUG\] cmd[_ ]list: (.+)$")
DUMP_LINE_RE = re.compile(r"^Dumping intermediate results to (\S+)")
COMPILER_NAMES = ("bishengir-compile", "hivmc")


@dataclass
class RunResult:
    returncode: int
    stdout: str
    stderr: str
    duration_s: float


INFRA_ERROR_RE = re.compile(
    r"TsdOpen failed|device retain error|E39999|ERR99999|EZ9999|internal error", re.IGNORECASE
)


def run_user_file(user_file: Path, work_dir: Path, phase: str, timeout_s: int = 1800,
                  *, fixture_env: dict[str, str] | None = None,
                  infra_retries: int = 2, retry_delay_s: float = 20.0) -> RunResult:
    env = os.environ.copy()
    env.update(fixture_env or {})
    env["TRITON_DEBUG"] = "1"
    env["TRITON_ALWAYS_COMPILE"] = "0"
    env["TRITON_CACHE_DIR"] = str(work_dir / "cache")
    env["TRITON_DUMP_DIR"] = str(work_dir / "dump")
    phase_dir = work_dir / f"run-{phase}"
    phase_dir.mkdir(parents=True, exist_ok=True)
    import time

    attempts = []
    result = None
    for attempt in range(1 + infra_retries):
        started = time.monotonic()
        proc = subprocess.run(
            [sys.executable, str(user_file)],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=str(work_dir),
            timeout=timeout_s,
        )
        duration = time.monotonic() - started
        result = RunResult(proc.returncode, proc.stdout, proc.stderr, duration)
        attempts.append({"exit": proc.returncode, "duration_s": duration,
                         "infra_error": bool(INFRA_ERROR_RE.search(proc.stderr))})
        if proc.returncode == 0 or not INFRA_ERROR_RE.search(proc.stderr):
            break
        time.sleep(retry_delay_s)
    (phase_dir / "stdout.txt").write_text(result.stdout)
    (phase_dir / "stderr.txt").write_text(result.stderr)
    (phase_dir / "exit.txt").write_text(f"{result.returncode}\n")
    if len(attempts) > 1:
        (phase_dir / "attempts.json").write_text(json.dumps(attempts, indent=1))
    return result


@dataclass
class Capture:
    kernel_name: str
    dump_dir: Path
    ttadapter: Path
    triton_binary: Path | None
    compiler_cmd: list[str]
    npubin: Path
    all_dump_dirs: list[Path] = field(default_factory=list)


def _compiler_cmd_lines(stdout: str) -> list[list[str]]:
    cmds = []
    for line in stdout.splitlines():
        match = CMD_LINE_RE.match(line.strip())
        if not match:
            continue
        argv = shlex.split(match.group(1))
        if not argv:
            continue
        if any(name in Path(argv[0]).name for name in COMPILER_NAMES):
            cmds.append(argv)
    return cmds


def _dump_dirs(stdout: str) -> list[Path]:
    return [Path(m.group(1)) for m in (DUMP_LINE_RE.match(l.strip()) for l in stdout.splitlines()) if m]


def _kernel_dump_dir(dump_root: Path, kernel_name: str) -> Path | None:
    if not dump_root.is_dir():
        return None
    candidates = []
    for entry in sorted(dump_root.iterdir()):
        if not entry.is_dir():
            continue
        for probe in ("kernel.ttadapter.mlir", "kernel.ttir.mlir"):
            text_file = entry / probe
            if text_file.is_file() and kernel_name in text_file.read_text(errors="replace"):
                candidates.append(entry)
                break
    if not candidates:
        return None
    return candidates[-1]


def _cmd_for_dump(cmds: list[list[str]], dump_dir: Path) -> list[str] | None:
    prefix = str(dump_dir)
    for argv in cmds:
        if len(argv) > 1 and argv[1].startswith(prefix):
            return argv
    return None


def npubin_for_run(work_dir: Path, stdout: str, kernel_name: str) -> Path | None:
    for entry in reversed(_dump_dirs(stdout)):
        candidate = work_dir / "cache" / entry.name / f"{kernel_name}.npubin"
        if candidate.is_file():
            return candidate
    return None


def find_npubin(cache_root: Path, kernel_name: str) -> Path | None:
    if not cache_root.is_dir():
        return None
    matches = []
    for entry in sorted(cache_root.iterdir()):
        candidate = entry / f"{kernel_name}.npubin"
        if candidate.is_file():
            matches.append(candidate)
    if len(matches) == 1:
        return matches[0]
    if not matches:
        return None
    raise RuntimeError(f"multiple cache entries for kernel {kernel_name!r}: {matches}")


def capture(work_dir: Path, baseline_stdout: str, kernel_name: str, *, recorded_root: Path | None = None) -> Capture:
    dump_root = work_dir / "dump"
    dump_dir = _kernel_dump_dir(dump_root, kernel_name)
    if dump_dir is None:
        found = _dump_dirs(baseline_stdout)
        raise RuntimeError(
            f"no dump directory for kernel {kernel_name!r} under {dump_root}; "
            f"stdout mentions {len(found)} dump dirs"
        )
    ttadapter = dump_dir / "kernel.ttadapter.mlir"
    if not ttadapter.is_file():
        raise RuntimeError(f"missing {ttadapter}")
    triton_binary = dump_dir / "kernel.o"

    cmds = _compiler_cmd_lines(baseline_stdout)
    recorded_dump = (recorded_root or work_dir) / dump_dir.relative_to(work_dir)
    cmd = _cmd_for_dump(cmds, recorded_dump)
    if cmd is None:
        raise RuntimeError(
            f"no bishengir-compile/hivmc command captured for dump dir {dump_dir}; "
            f"captured {len(cmds)} compiler commands"
        )

    npubin = (
        npubin_for_run(work_dir, baseline_stdout, kernel_name)
        or find_npubin(work_dir / "cache", kernel_name)
    )
    if npubin is None:
        raise RuntimeError(f"no {kernel_name}.npubin found under {work_dir / 'cache'}")

    return Capture(
        kernel_name=kernel_name,
        dump_dir=dump_dir,
        ttadapter=ttadapter,
        triton_binary=triton_binary if triton_binary.is_file() else None,
        compiler_cmd=cmd,
        npubin=npubin,
        all_dump_dirs=_dump_dirs(baseline_stdout),
    )


@dataclass
class RecompileResult:
    patched_cmd: list[str]
    binary: Path
    stdout: str
    stderr: str
    returncode: int
    duration_s: float


def patch_compiler_cmd(cmd: list[str], input_mlir: Path, output_obj: Path, save_temps: Path) -> list[str]:
    patched = list(cmd)
    patched[1] = str(input_mlir)
    save_temps.mkdir(parents=True, exist_ok=True)
    for i, arg in enumerate(patched):
        if arg.startswith("--save-temps="):
            patched[i] = f"--save-temps={save_temps}"
    if "-o" in patched:
        patched[patched.index("-o") + 1] = str(output_obj)
    else:
        patched.extend(["-o", str(output_obj)])
    return patched


def recompile(capture_: Capture, work_dir: Path, timeout_s: int = 1800) -> RecompileResult:
    import time

    inputs_dir = work_dir / "inputs"
    artifacts_dir = work_dir / "artifacts"
    inputs_dir.mkdir(parents=True, exist_ok=True)
    artifacts_dir.mkdir(parents=True, exist_ok=True)

    input_mlir = inputs_dir / "kernel.ttadapter.mlir"
    shutil.copy2(capture_.ttadapter, input_mlir)
    output_obj = artifacts_dir / "kernel.o"
    save_temps = artifacts_dir / "save-temps"

    patched = patch_compiler_cmd(capture_.compiler_cmd, input_mlir, output_obj, save_temps)
    (artifacts_dir / "cmd.original.txt").write_text(shlex.join(capture_.compiler_cmd) + "\n")
    (artifacts_dir / "cmd.patched.txt").write_text(shlex.join(patched) + "\n")

    started = time.monotonic()
    proc = subprocess.run(
        patched,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        timeout=timeout_s,
    )
    duration = time.monotonic() - started
    (artifacts_dir / "compile.stdout.txt").write_text(proc.stdout)
    (artifacts_dir / "compile.stderr.txt").write_text(proc.stderr)
    if proc.returncode != 0:
        raise RuntimeError(
            f"compiler failed with exit {proc.returncode}; see {artifacts_dir / 'compile.stderr.txt'}"
        )
    if not output_obj.is_file():
        raise RuntimeError(f"compiler produced no output at {output_obj}")
    return RecompileResult(patched, output_obj, proc.stdout, proc.stderr, proc.returncode, duration)


def sha256_of(path: Path) -> str:
    import hashlib

    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


@dataclass
class InjectionResult:
    npubin: Path
    backup: Path
    baseline_sha256: str
    injected_sha256: str


def inject(npubin: Path, compiled_obj: Path) -> InjectionResult:
    backup = npubin.with_suffix(npubin.suffix + ".baseline")
    if not backup.exists():
        shutil.copy2(npubin, backup)
    baseline_sha = sha256_of(backup)
    shutil.copy2(compiled_obj, npubin)
    injected_sha = sha256_of(npubin)
    return InjectionResult(npubin, backup, baseline_sha, injected_sha)


def restore_stock(npubin: Path) -> bool:
    backup = npubin.with_suffix(npubin.suffix + ".baseline")
    if backup.is_file():
        shutil.copy2(backup, npubin)
        return True
    return False


@dataclass
class Validation:
    verdict: str
    details: dict


NOISE_PREFIXES = ("[DEBUG]", "Dumping intermediate results", "SSBUFFER")


def _fixture_output(stdout: str) -> list[str]:
    return [
        line
        for line in stdout.splitlines()
        if not any(line.startswith(prefix) for prefix in NOISE_PREFIXES)
    ]


def validate(
    baseline: RunResult,
    injected: RunResult,
    npubin: Path,
    expected_npubin_sha: str,
) -> Validation:
    npubin_sha_after = sha256_of(npubin)
    recompiled_during_validation = any(
        CMD_LINE_RE.match(line.strip()) for line in injected.stdout.splitlines()
    )
    details = {
        "baseline_exit": baseline.returncode,
        "injected_exit": injected.returncode,
        "npubin_sha_after": npubin_sha_after,
        "expected_npubin_sha": expected_npubin_sha,
        "npubin_unchanged": npubin_sha_after == expected_npubin_sha,
        "recompiled_during_validation": recompiled_during_validation,
        "fixture_output_equal": _fixture_output(baseline.stdout)
        == _fixture_output(injected.stdout),
    }
    checks = {
        "baseline_exit_zero": baseline.returncode == 0,
        "injected_exit_zero": injected.returncode == 0,
        "injected_binary_in_place": npubin_sha_after == expected_npubin_sha,
        "no_recompile_on_validation": not recompiled_during_validation,
    }
    verdict = "PASS" if all(checks.values()) else "FAIL"
    return Validation(verdict, details)
