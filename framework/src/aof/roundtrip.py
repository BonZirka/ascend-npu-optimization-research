import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from tempfile import mkdtemp

CMD_LINE_RE = re.compile(r"^\[DEBUG\] cmd[_ ]list: (.+)$")
DUMP_LINE_RE = re.compile(r"^Dumping intermediate results to (\S+)")
COMPILER_NAMES = ("bishengir-compile", "hivmc")
HIVM_MODULE_NAME = "module.hivm.opt.mlir"
HIVM_CAPTURE_POINT = (
    "complete compilation input of the recorded hivmc invocation (module.hivm.opt.mlir, "
    "the post-optimization HIVM handoff module; the only steps after it are dialect "
    "lowering to LLVM and bisheng codegen, so edits are compiled verbatim)"
)

HIVMC_PASSTHROUGH = (
    "--target=",
    "--enable-triton-kernel-compile=",
    "--append-bisheng-options=",
    "--link-aicore-bitcode=",
    "--enable-sanitizer",
    "--enable-debug-info",
    "--enable-debug-variables",
)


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
                  runtime_dir: Path | None = None,
                  infra_retries: int = 2, retry_delay_s: float = 20.0) -> RunResult:
    env = os.environ.copy()
    env.update(fixture_env or {})
    env["TRITON_DEBUG"] = "1"
    env["TRITON_ALWAYS_COMPILE"] = "0"
    runtime_dir = runtime_dir or work_dir
    env["TRITON_CACHE_DIR"] = str(runtime_dir / "cache")
    env["TRITON_DUMP_DIR"] = str(runtime_dir / "dump")
    phase_dir = work_dir / f"run-{phase}"
    phase_dir.mkdir(parents=True, exist_ok=True)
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


def npubin_for_run(work_dir: Path, stdout: str, kernel_name: str) -> Path | None:
    for entry in reversed(_dump_dirs(stdout)):
        candidate = work_dir / "cache" / entry.name / f"{kernel_name}.npubin"
        if candidate.is_file():
            return candidate
    return None


BENCH_RE = re.compile(r"^AOF_BENCH: ([0-9.]+) ms/iter")


def parse_bench_ms(stdout: str) -> float | None:
    values = [float(m.group(1)) for line in stdout.splitlines()
              if (m := BENCH_RE.match(line.strip()))]
    return values[-1] if values else None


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


def capture(work_dir: Path, baseline_stdout: str, kernel_name: str, *, recorded_root: Path | None = None,
            saved_temp: Path | None = None) -> Capture:
    cmds = _compiler_cmd_lines(baseline_stdout)
    recorded_dump_root = (recorded_root or work_dir) / "dump"
    saved_temp = saved_temp or work_dir / "inputs" / "kernel.ttadapter.mlir"
    dump_dir = None
    ttadapter = None
    for cmd in reversed(cmds):
        if len(cmd) < 2:
            continue
        original_dump = Path(cmd[1]).parent
        if original_dump == recorded_dump_root or not original_dump.is_relative_to(recorded_dump_root):
            continue
        candidate_dir = work_dir / "dump" / original_dump.relative_to(recorded_dump_root)
        candidate = candidate_dir / "kernel.ttadapter.mlir"
        if candidate.is_file() and kernel_name in candidate.read_text(errors="replace"):
            dump_dir, ttadapter = candidate_dir, candidate
            break
    if dump_dir is None:
        if not saved_temp.is_file() or kernel_name not in saved_temp.read_text(errors="replace"):
            raise RuntimeError(
                f"no prepared dump for kernel {kernel_name!r} matches the {len(cmds)} "
                "captured compiler commands and no saved temp matches either"
            )
        dump_dir = work_dir / "dump"
    triton_binary = dump_dir / "kernel.o" if dump_dir is not None else None

    npubin = None
    if dump_dir is not None:
        npubin = work_dir / "cache" / dump_dir.name / f"{kernel_name}.npubin"
        if not npubin.is_file():
            npubin = (npubin_for_run(work_dir, baseline_stdout, kernel_name)
                      or find_npubin(work_dir / "cache", kernel_name))

    return Capture(
        kernel_name=kernel_name,
        dump_dir=dump_dir,
        ttadapter=ttadapter if ttadapter is not None else saved_temp,
        triton_binary=triton_binary if triton_binary is not None and triton_binary.is_file() else None,
        compiler_cmd=cmd,
        npubin=npubin,
        all_dump_dirs=_dump_dirs(baseline_stdout),
    )


@dataclass
class RecompileResult:
    patched_cmd: list[str]
    binary: Path | None
    stdout: str
    stderr: str
    returncode: int | None
    duration_s: float
    input_mlir: Path
    error: str | None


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


def compile_ir(
    command: list[str],
    ir: bytes,
    artifacts_root: Path,
    *,
    input_name: str = "kernel.ttadapter.mlir",
    timeout_s: int = 1800,
    prefix: str = "compile-",
    captured_command: list[str] | None = None,
    extra_path: Path | None = None,
) -> RecompileResult:
    """Compile an IR snapshot and retain the command and logs for this attempt."""
    artifacts_root.mkdir(parents=True, exist_ok=True)
    artifacts_dir = Path(mkdtemp(prefix=prefix, dir=artifacts_root))
    input_mlir = artifacts_dir / Path(input_name).name
    input_mlir.write_bytes(ir)
    output_obj = artifacts_dir / "kernel.o"

    patched = patch_compiler_cmd(command, input_mlir, output_obj, artifacts_dir / "save-temps")
    (artifacts_dir / "cmd.original.txt").write_text(shlex.join(captured_command or command) + "\n")
    (artifacts_dir / "cmd.patched.txt").write_text(shlex.join(patched) + "\n")

    env = None
    if extra_path is not None:
        env = os.environ.copy()
        env["PATH"] = str(extra_path) + os.pathsep + env["PATH"]

    error = None
    returncode = None
    started = time.monotonic()
    try:
        proc = subprocess.run(patched, capture_output=True, text=True, timeout=timeout_s, env=env)
        stdout, stderr, returncode = proc.stdout, proc.stderr, proc.returncode
        if returncode != 0:
            error = f"compiler failed with exit {returncode}"
        elif not output_obj.is_file() or output_obj.stat().st_size == 0:
            error = f"compiler produced no usable output at {output_obj}"
    except subprocess.TimeoutExpired as timeout:
        stdout = (timeout.stdout or b"").decode(errors="replace")
        stderr = (timeout.stderr or b"").decode(errors="replace")
        error = f"compiler timed out after {timeout_s}s"
    except OSError as exc:
        stdout, stderr = "", ""
        error = f"could not execute compiler: {exc}"
    duration = time.monotonic() - started
    (artifacts_dir / "compile.stdout.txt").write_text(stdout)
    (artifacts_dir / "compile.stderr.txt").write_text(stderr)
    return RecompileResult(patched, output_obj if error is None else None, stdout, stderr,
                           returncode, duration, input_mlir, error)


def find_hivm_modules(dump_root: Path) -> list[Path]:
    """Locate save-temps handoff modules: <dump>/<hash>/bishengir-<rand>/module.hivm.opt.mlir."""
    return sorted(dump_root.glob(f"*/bishengir-*/{HIVM_MODULE_NAME}"))


def hivm_module_problem(text: str) -> str | None:
    """Reject handoff modules that indicate the save-temps layout changed upstream."""
    if "hivm.module_core_type" not in text:
        return "handoff module lacks the hivm.module_core_type attribute"
    if re.search(r"^\s*scf\.", text, re.MULTILINE):
        return "handoff module contains scf operations (pre-optimization capture?)"
    return None


def build_hivmc_command(captured_cmd: list[str], module_path: Path, output_path: Path) -> list[str]:
    """Derive the hivmc argv from the captured bishengir-compile command.

    hivmc has its own option registry; unknown bishengir-compile flags are a hard
    CLI error, so only the allowlisted subset survives (see HIVMC_PASSTHROUGH).
    The hivmc binary shares bishengir/bin/ with the captured compiler.
    """
    argv = [str(Path(captured_cmd[0]).parent / "hivmc"), str(module_path)]
    for arg in captured_cmd[2:]:
        if any(arg.startswith(prefix) for prefix in HIVMC_PASSTHROUGH):
            argv.append(arg)
    argv += ["-o", str(output_path)]
    return argv


def hivmc_back_end_env(env: dict | None = None) -> dict:
    """Augment env so the vendor hivmc resolves its device toolchain.

    hivmc expects the bisheng toolchain at BISHENG_INSTALL_PATH (<root>/bin/bisheng,
    <root>/lib/libbisheng-llc.so) plus BISHENG_LLC_LIBRARY, but new-era (v3-front)
    invocations run without them.  On A5 hosts the toolchain ships inside the CANN
    tree exported by set_env.sh as ASCEND_HOME_PATH
    (<root>/x86_64-linux/ccec_compiler), so derive the three variables from it when
    BISHENG_INSTALL_PATH is not already configured.  Returns env unchanged (a copy
    of os.environ when env is None) when neither variable applies.
    """
    merged = dict(os.environ if env is None else env)
    if merged.get("BISHENG_INSTALL_PATH") or not merged.get("ASCEND_HOME_PATH"):
        return merged
    install = str(Path(merged["ASCEND_HOME_PATH"]) / "x86_64-linux" / "ccec_compiler")
    merged["BISHENG_INSTALL_PATH"] = install
    merged["BISHENG_LLC_LIBRARY"] = str(Path(install) / "lib" / "libbisheng-llc.so")
    merged["PATH"] = str(Path(install) / "bin") + os.pathsep + merged.get("PATH", "")
    return merged


def hivmc_bitcode_args(module_bytes: bytes) -> list[str]:
    """Return the `--link-aicore-bitcode=<aic>,<aiv>` argument for a handoff module.

    Old-era handoffs carry the #hivm.aic_bitcode/#hivm.aiv_bitcode attributes and
    hivmc resolves the bitcodes itself; new-era handoffs lack the attributes, so the
    matching c310 O2 meta-op bitcodes from the CANN tree
    ($ASCEND_HOME_PATH/tools/bishengir/lib) must be linked in explicitly as ONE
    comma-joined argument.  Returns [] when the module already carries the
    attributes or ASCEND_HOME_PATH is unset (nothing to derive).
    """
    if b"aic_bitcode" in module_bytes:
        return []
    root = os.environ.get("ASCEND_HOME_PATH")
    if not root:
        return []
    lib = Path(root) / "tools" / "bishengir" / "lib"
    aic = str(lib / "meta_op.aic.c310.O2.bc")
    aiv = str(lib / "meta_op.aiv.c310.O2.bc")
    return [f"--link-aicore-bitcode={aic},{aiv}"]


def hivmc_identity_check(
    hivmc_cmd: list[str], module_bytes: bytes, stock_sha256: str,
    artifacts_dir: Path, timeout_s: int = 600,
) -> tuple[str, str | None, str, str | None]:
    """Compile the unedited handoff module and compare the sha with the stock npubin.

    Returns (status, error, log, hivmc_sha256) with status in {"ok", "mismatch",
    "failed"}; error is None only for "ok".  hivmc_sha256 is the hivmc object's
    sha — the regime's hivmc-stock reference — whenever the compile succeeded
    ("ok" and "mismatch"), and None on "failed".
    """
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    module = artifacts_dir / HIVM_MODULE_NAME
    module.write_bytes(module_bytes)
    output = artifacts_dir / "identity-check.o"
    cmd = list(hivmc_cmd)
    cmd[1] = str(module)
    cmd[cmd.index("-o") + 1] = str(output)
    cmd += hivmc_bitcode_args(module_bytes)
    env = hivmc_back_end_env(os.environ)
    env["PATH"] = str(Path(cmd[0]).parent) + os.pathsep + env["PATH"]
    try:
        proc = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=timeout_s)
    except subprocess.TimeoutExpired:
        return "failed", f"hivmc identity compile timed out after {timeout_s}s", "", None
    except OSError as exc:
        return "failed", f"could not execute hivmc: {exc}", "", None
    log = ((proc.stderr or "") + (proc.stdout or ""))[-4000:]
    if proc.returncode != 0 or not output.is_file() or output.stat().st_size == 0:
        return "failed", f"hivmc identity compile failed (exit {proc.returncode})", log, None
    digest = hashlib.sha256(output.read_bytes()).hexdigest()
    output.unlink(missing_ok=True)
    if digest != stock_sha256:
        return "mismatch", f"hivmc output sha256 {digest} != stock npubin {stock_sha256}", log, digest
    return "ok", None, log, digest


def recompile(capture_: Capture, work_dir: Path, timeout_s: int = 1800) -> RecompileResult:
    inputs_dir = work_dir / "inputs"
    inputs_dir.mkdir(parents=True, exist_ok=True)
    input_mlir = inputs_dir / "kernel.ttadapter.mlir"
    shutil.copy2(capture_.ttadapter, input_mlir)
    result = compile_ir(capture_.compiler_cmd, input_mlir.read_bytes(), work_dir / "artifacts",
                        timeout_s=timeout_s)
    if result.error:
        raise RuntimeError(f"{result.error}; see {result.input_mlir.parent / 'compile.stderr.txt'}")
    return result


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
