"""Local and SSH smoke compiles for agent feedback."""

import shlex
import subprocess
from collections.abc import Callable
from pathlib import Path

from . import roundtrip
from .checkpoints import CheckpointStore


def make_smoke_check(
    work_dir: Path,
    *,
    compiler: Path | None,
    libdevice: Path | None,
    host: str | None,
    timeout_s: int,
) -> Callable[[Path], tuple[bool, str]] | None:
    if not compiler and not host:
        return None
    work_dir = work_dir.resolve()
    store = CheckpointStore(work_dir / "checkpoints.sqlite3")
    captured_cmd = store.read(store.history()[-1].id, "prepare/command")
    if host:
        return _remote_check(work_dir, captured_cmd, host, timeout_s)
    return _local_check(work_dir, captured_cmd, compiler, libdevice, timeout_s)


def _remote_check(work_dir, captured_cmd, host, timeout_s):
    remote_home = subprocess.run(
        ["ssh", host, "echo $HOME"], stdout=subprocess.PIPE, text=True, timeout=60,
    ).stdout.strip()
    stage = f"{remote_home}/aof-smoke/{work_dir.name}"

    def compile_check(candidate_path: Path) -> tuple[bool, str]:
        remote_cmd = list(captured_cmd)
        remote_cmd[1] = f"{stage}/candidate.mlir"
        for i, arg in enumerate(remote_cmd):
            if arg.startswith("--save-temps="):
                remote_cmd[i] = f"--save-temps={stage}/save-temps"
        if "-o" in remote_cmd:
            remote_cmd[remote_cmd.index("-o") + 1] = f"{stage}/kernel.o"
        subprocess.run(["ssh", host, f"mkdir -p {stage}/save-temps"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
        push = subprocess.run(["rsync", "-a", str(candidate_path),
                               f"{host}:{stage}/candidate.mlir"],
                              stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                              text=True, timeout=120)
        if push.returncode != 0:
            return False, f"candidate transfer failed: {push.stderr}"
        proc = subprocess.run(
            ["ssh", host,
             "bash -ic " + shlex.quote(shlex.join(remote_cmd) + " 2>&1")],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, timeout=timeout_s,
        )
        exists = subprocess.run(
            ["ssh", host, f"test -f {stage}/kernel.o && echo yes"],
            stdout=subprocess.PIPE, text=True, timeout=60,
        )
        ok = proc.returncode == 0 and exists.stdout.strip() == "yes"
        return ok, proc.stdout or proc.stderr

    return compile_check


def _local_check(work_dir, captured_cmd, compiler, libdevice, timeout_s):
    smoke_dir = work_dir / "agent" / "smoke"
    command = list(captured_cmd)
    command[0] = str(compiler)
    if libdevice:
        for index, arg in enumerate(command):
            prefix = "--append-bisheng-options="
            if arg.startswith(prefix):
                option, _, old_path = arg.removeprefix(prefix).partition(" ")
                if old_path:
                    command[index] = f"{prefix}{option} {libdevice}"

    def compile_check(candidate_path: Path) -> tuple[bool, str]:
        result = roundtrip.compile_ir(
            command, candidate_path.read_bytes(), smoke_dir, input_name=candidate_path.name,
            timeout_s=timeout_s, captured_command=captured_cmd,
        )
        diagnostics = result.stderr or result.stdout
        if result.error:
            diagnostics = f"{result.error}\n{diagnostics}" if diagnostics else result.error
        return result.binary is not None, diagnostics

    return compile_check
