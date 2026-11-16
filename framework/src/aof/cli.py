import argparse
import sys
from datetime import datetime
from pathlib import Path

from . import roundtrip


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        prog="aof",
        description="Round-trip a Triton kernel through the captured Ascend compiler command.",
    )
    parser.add_argument("user_file", type=Path, help="Python file that launches the Triton kernel")
    parser.add_argument("--kernel", help="name of the triton kernel (prompted if omitted)")
    parser.add_argument(
        "--work-dir",
        type=Path,
        default=None,
        help="working directory for caches, artifacts and report (default: aof-work/<file>-<timestamp>)",
    )
    parser.add_argument("--force", action="store_true", help="reuse an existing work directory")
    return parser.parse_args(argv)


def request_kernel_name(args):
    if args.kernel:
        return args.kernel
    if sys.stdin.isatty():
        return input("Name of the kernel to investigate: ").strip()
    parser = argparse.ArgumentParser(prog="aof")
    parser.error("--kernel is required when running non-interactively")


def toolchain_versions():
    import subprocess

    probe = (
        "import triton, torch;"
        "import torch_npu;"
        "print(triton.__version__);"
        "print(torch.__version__);"
        "print(torch_npu.__version__)"
    )
    try:
        proc = subprocess.run(
            [sys.executable, "-c", probe],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=120,
        )
        lines = proc.stdout.split()
    except Exception:
        lines = []
    names = ["triton", "torch", "torch_npu"]
    return dict(zip(names, lines)) if lines else {}


def write_report(
    work_dir,
    user_file,
    kernel_name,
    versions,
    baseline,
    capture_,
    recompile_,
    injection,
    validation,
):
    import shlex

    lines = [
        "# Round-trip report",
        "",
        f"- user file: `{user_file}`",
        f"- kernel: `{kernel_name}`",
        f"- generated: {datetime.now().isoformat(timespec='seconds')}",
        f"- triton: `{versions.get('triton', 'unknown')}` "
        f"torch: `{versions.get('torch', 'unknown')}` "
        f"torch_npu: `{versions.get('torch_npu', 'unknown')}`",
        "",
        "## Baseline run",
        "",
        f"- exit code: {baseline.returncode}, duration: {baseline.duration_s:.1f}s",
        f"- dump dir: `{capture_.dump_dir}`",
    ]
    if capture_.triton_binary:
        lines.append(
            f"- triton's own binary `{capture_.triton_binary.name}`: "
            f"sha256 `{roundtrip.sha256_of(capture_.triton_binary)[:16]}…`"
        )
    lines += [
        "",
        "## Captured compiler command (verbatim from TRITON_DEBUG output)",
        "",
        "```sh",
        shlex.join(capture_.compiler_cmd),
        "```",
        "",
        "## Patched command (input, output and save-temps redirected)",
        "",
        "```sh",
        shlex.join(recompile_.patched_cmd),
        "```",
        "",
        f"- recompiled binary: `{recompile_.binary}` "
        f"({recompile_.binary.stat().st_size} bytes, "
        f"sha256 `{roundtrip.sha256_of(recompile_.binary)[:16]}…`, "
        f"duration {recompile_.duration_s:.1f}s)",
        "",
        "## Injection",
        "",
        f"- cache npubin: `{injection.npubin}`",
        f"- baseline sha256: `{injection.baseline_sha256[:16]}…`",
        f"- injected sha256: `{injection.injected_sha256[:16]}…`",
        f"- backup: `{injection.backup}`",
        "",
        "## Validation run",
        "",
        f"- verdict: **{validation.verdict}**",
    ]
    for key, value in validation.details.items():
        lines.append(f"- {key}: {value}")
    lines.append("")
    (work_dir / "report.md").write_text("\n".join(lines))


def main(argv=None):
    args = parse_args(argv)
    user_file = args.user_file.resolve()
    if not user_file.is_file():
        raise SystemExit(f"no such file: {user_file}")
    kernel_name = request_kernel_name(args)

    if args.work_dir is None:
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        args.work_dir = Path.cwd() / "aof-work" / f"{user_file.stem}-{stamp}"
    work_dir = args.work_dir.resolve()
    if work_dir.exists() and any(work_dir.iterdir()) and not args.force:
        raise SystemExit(f"work directory not empty: {work_dir} (use --force to reuse)")
    work_dir.mkdir(parents=True, exist_ok=True)

    print(f"[aof] work dir: {work_dir}")
    print(f"[aof] kernel: {kernel_name}")

    print("[aof] phase 1/5: baseline run (captures TRITON_DEBUG output)")
    baseline = roundtrip.run_user_file(user_file, work_dir, "baseline")
    print(f"[aof]   exit={baseline.returncode} duration={baseline.duration_s:.1f}s")

    print("[aof] phase 2/5: capture dump dir, compiler command, cache npubin")
    capture_ = roundtrip.capture(work_dir, baseline.stdout, kernel_name)
    print(f"[aof]   dump dir: {capture_.dump_dir}")
    print(f"[aof]   npubin: {capture_.npubin}")

    print("[aof] phase 3/5: recompile saved MLIR via patched captured command")
    recompile_ = roundtrip.recompile(capture_, work_dir)
    print(f"[aof]   binary: {recompile_.binary} ({recompile_.binary.stat().st_size} bytes)")

    print("[aof] phase 4/5: inject compiled binary into the triton cache")
    injection = roundtrip.inject(capture_.npubin, recompile_.binary)
    print(f"[aof]   baseline sha256 {injection.baseline_sha256[:16]}…")
    print(f"[aof]   injected sha256 {injection.injected_sha256[:16]}…")

    print("[aof] phase 5/5: validation run (cache hit must load the injected binary)")
    validation_run = roundtrip.run_user_file(user_file, work_dir, "injected")
    print(f"[aof]   exit={validation_run.returncode} duration={validation_run.duration_s:.1f}s")

    validation = roundtrip.validate(baseline, validation_run, capture_.npubin, injection.injected_sha256)

    versions = toolchain_versions()
    write_report(
        work_dir, user_file, kernel_name, versions,
        baseline, capture_, recompile_, injection, validation,
    )
    print(f"[aof] verdict: {validation.verdict}")
    print(f"[aof] report: {work_dir / 'report.md'}")
    return 0 if validation.verdict == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
