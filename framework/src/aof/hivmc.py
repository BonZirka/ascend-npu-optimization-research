"""The hivmc concern: command derivation, back-end env, bitcode linking, identity gate.

hivmc is the binary generator behind the captured bishengir-compile pipeline:
every verification verdict (identity / divergent / invalid) is ultimately an
hivmc invocation compared against the stock object sha.
"""
import hashlib
import os
import subprocess
from pathlib import Path

HIVMC_PASSTHROUGH = (
    "--target=",
    "--enable-triton-kernel-compile=",
    "--append-bisheng-options=",
    "--link-aicore-bitcode=",
    "--enable-sanitizer",
    "--enable-debug-info",
    "--enable-debug-variables",
)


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
    module = artifacts_dir / "module.hivm.opt.mlir"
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
