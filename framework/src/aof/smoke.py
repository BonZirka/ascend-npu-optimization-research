"""Local and SSH smoke compiles for agent feedback."""

import json
import shlex
import subprocess
from collections.abc import Callable
from pathlib import Path

from . import roundtrip
from .checkpoints import CheckpointStore


def _active_stage(work_dir: Path) -> str:
    case_path = work_dir / "case.json"
    case = json.loads(case_path.read_text()) if case_path.is_file() else {}
    stage = case.get("stage") or (case.get("stages") or ["ttadapter"])[-1]
    return stage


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
    stage = _active_stage(work_dir)
    if stage == "hivm":
        if compiler is not None and host is None:
            raise SystemExit(
                "stage hivm requires --smoke-host: there is no local hivmc/bisheng on this host"
            )
        captured_cmd = store.read_any("prepare/hivmc-command")
    else:
        captured_cmd = store.read_any("prepare/command")
    if host:
        return _remote_check(work_dir, captured_cmd, host, timeout_s)
    return _local_check(work_dir, captured_cmd, compiler, libdevice, timeout_s)


def _remote_check(work_dir, captured_cmd, host, timeout_s):
    remote_home = subprocess.run(
        ["ssh", host, "echo $HOME"], stdout=subprocess.PIPE, text=True, timeout=60,
    ).stdout.strip()
    stage = f"{remote_home}/aof-smoke/{work_dir.name}"
    prepend = str(Path(captured_cmd[0]).parent)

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
        shell = f"export PATH={shlex.quote(prepend)}:$PATH; {shlex.join(remote_cmd)} 2>&1"
        proc = subprocess.run(
            ["ssh", host, "bash -ic " + shlex.quote(shell)],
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
