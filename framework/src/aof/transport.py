"""Sequence verification runners: one duck-typed interface, two transports.

`_optchain_runners` (cli) builds one of these and hands it to the
SequenceDriver; tests may keep patching `_optchain_runners` wholesale.

The runner interface (both classes):
    advance(prev, step, lineage_text, reanchor=True) -> (state|None, failed|None)
    finish(step, candidate_text) -> verdict dict
with `failed`/verdict shaped {"failed_at", "arg", "error"} / finish_chain's
verdict.  Local mode runs the replay in-process next to the captured
toolchain; host mode stages files over ssh and drives the deployed
aof.optchain_verify on the toolchain host.
"""
import json
import subprocess
from pathlib import Path

from . import optchain

VERIFY_TIMEOUT_S = 5400
STAGE_TIMEOUT_S = 1800


class InProcessRunner:
    """Local mode — the replay runs in this process, next to the captured
    compiler (bishengir-opt must sit beside it)."""

    def __init__(self, chain: dict, opt_bin: Path, hivmc_cmd: list[str],
                 verdict_sha: str, seq_dir: Path, target: str | None = None):
        self.chain = chain
        self.opt_bin = opt_bin
        self.hivmc_cmd = hivmc_cmd
        self.verdict_sha = verdict_sha
        self.seq_dir = Path(seq_dir)
        self.target = target

    def advance(self, prev, step, lineage_text, reanchor=True):
        state, failed = optchain.advance_chain(
            self.chain["steps"], lineage_text, prev, step,
            self.opt_bin, self.seq_dir / f"adv-{step:03d}",
            self.target, reanchor)
        return (None, failed) if failed else (state, None)

    def finish(self, step, candidate_text):
        return optchain.finish_chain(self.chain["steps"], candidate_text, step,
                                     self.chain.get("module_attrs"), self.opt_bin,
                                     self.hivmc_cmd, self.verdict_sha,
                                     self.seq_dir / f"fin-{step:03d}",
                                     target=self.target)


class SshRunner:
    """Host mode — stages lineage/candidate files into $HOME/aof-sequence/<work>
    on the toolchain host and drives the deployed framework there over ssh."""

    def __init__(self, host: str, work_dir: Path, chain: dict, hivmc_cmd: list[str],
                 stock_sha: str, verdict_sha: str, target: str | None,
                 remote_opt: str, remote_python: str, remote_src: str,
                 stock_text: str = "", bench: dict | None = None):
        self.host = host
        self.work_dir = Path(work_dir)
        self.chain = chain
        self.target = target
        self.remote_python = remote_python
        self.remote_src = remote_src
        self.stage = f"$HOME/aof-sequence/{self.work_dir.name}"
        self.stage_rsync = f"aof-sequence/{self.work_dir.name}"  # rsync expands no $HOME
        self.bench_runner = None
        self._stage_task(chain, hivmc_cmd, stock_sha, verdict_sha, remote_opt,
                         stock_text, bench)

    def _stage_task(self, chain, hivmc_cmd, stock_sha, verdict_sha, remote_opt,
                    stock_text, bench):
        remote_task = {
            "steps": chain["steps"],
            "module_attrs": chain.get("module_attrs"),
            "opt": remote_opt,
            "hivmc_cmd": hivmc_cmd,
            "stock_sha256": stock_sha,
            "hivmc_stock_sha256": verdict_sha,
            "target": self.target,
        }
        if bench:
            case_meta = json.loads((self.work_dir / "case.json").read_text())
            fixture = self.work_dir / "fixture" / Path(case_meta["user_file"]).name
            if not fixture.is_file():
                raise SystemExit(f"bench gating needs the fixture in the work dir: {fixture}")
            remote_task["bench"] = {"fixture": f"{self.stage}/{fixture.name}",
                                    "kernel": case_meta["kernel_name"],
                                    "env_key": bench.get("env_key", "AOF_BENCH_N")}
        if stock_text:
            stock_local = self.work_dir / "optchain-sequence-stock.mlir"
            stock_local.write_text(stock_text)
        subprocess.run(["ssh", self.host, f"mkdir -p {self.stage}"], check=True,
                       timeout=60)
        task_local = self.work_dir / "optchain-sequence-task.json"
        task_local.write_text(json.dumps(remote_task))
        subprocess.run(["rsync", "-qz", str(task_local),
                        f"{self.host}:{self.stage_rsync}/task.json"], check=True,
                       timeout=STAGE_TIMEOUT_S)
        if bench:
            subprocess.run(["rsync", "-qz", str(fixture),
                            f"{self.host}:{self.stage_rsync}/{fixture.name}"],
                           check=True, timeout=STAGE_TIMEOUT_S)
        if stock_text:
            subprocess.run(["rsync", "-qz", str(self.work_dir / "optchain-sequence-stock.mlir"),
                            f"{self.host}:{self.stage_rsync}/stock.mlir"],
                           check=True, timeout=STAGE_TIMEOUT_S)

    def _remote(self, args: str, timeout: int) -> str:
        cmd = (f"bash -ic 'export PYTHONPATH={self.remote_src}; "
               f"{self.remote_python} -m aof.optchain_verify {self.stage}/task.json {args}'")
        proc = subprocess.run(["ssh", self.host, cmd], capture_output=True,
                              text=True, timeout=timeout)
        return proc.stdout

    @staticmethod
    def _last_json(stdout: str, stderr: str) -> dict:
        out = stdout.strip().splitlines()
        if out:
            try:
                return json.loads(out[-1])
            except json.JSONDecodeError:
                pass
        return {"ok": False, "error": stderr[-300:] or "no JSON from the remote runner"}

    def advance(self, prev, step, lineage_text, reanchor=True):
        local = self.work_dir / "optchain-sequence" / f"lineage-{step:03d}.mlir"
        local.parent.mkdir(parents=True, exist_ok=True)
        local.write_text(lineage_text)
        subprocess.run(["rsync", "-qz", str(local), f"{self.host}:{self.stage_rsync}/lineage.mlir"],
                       check=True, timeout=STAGE_TIMEOUT_S)
        reanchor_arg = "" if reanchor else " --reanchor 0"
        out = self._remote(f"advance --from {prev} --to {step} "
                           f"--state {self.stage}/lineage.mlir{reanchor_arg}",
                           VERIFY_TIMEOUT_S)
        report = self._last_json(out, "")
        if not report.get("ok"):
            return None, {"failed_at": report.get("failed_at"), "arg": report.get("arg"),
                          "error": report.get("error", "remote advance failed")}
        subprocess.run(["scp", "-q", f"{self.host}:{self.stage_rsync}/lineage.mlir.advanced",
                        str(local)], check=True, capture_output=True, timeout=120)
        return local.read_text(), None

    def finish(self, step, candidate_text):
        local = self.work_dir / "optchain-sequence" / f"cand-{step:03d}.mlir"
        local.parent.mkdir(parents=True, exist_ok=True)
        local.write_text(candidate_text)
        subprocess.run(["rsync", "-qz", str(local),
                        f"{self.host}:{self.stage_rsync}/candidate.mlir"],
                       check=True, timeout=STAGE_TIMEOUT_S)
        out = self._remote(f"finish --from {step} "
                           f"--candidate {self.stage}/candidate.mlir", VERIFY_TIMEOUT_S)
        verdict = self._last_json(out, "")
        if verdict.get("verdict") in ("identity", "divergent"):
            snap_local = self.work_dir / "optchain-sequence" / f"snap-{step:03d}.mlir"
            subprocess.run(["scp", "-q", f"{self.host}:" + verdict["snapshot"],
                            str(snap_local)], check=True, capture_output=True,
                           timeout=STAGE_TIMEOUT_S)
            verdict["snapshot"] = str(snap_local)
        return verdict

    def bench(self, step, candidate_text, env_cmd: str | None, regimes, rounds):
        local = self.work_dir / "optchain-sequence" / f"bcand-{step:03d}.mlir"
        local.parent.mkdir(parents=True, exist_ok=True)
        local.write_text(candidate_text)
        subprocess.run(["rsync", "-qz", str(local),
                        f"{self.host}:{self.stage_rsync}/bcandidate.mlir"],
                       check=True, timeout=STAGE_TIMEOUT_S)
        env_prefix = (f"source {env_cmd} >/dev/null 2>&1; " if env_cmd else "")
        cmd = (f"bash -ic '{env_prefix}export PYTHONPATH={self.remote_src}; "
               f"{self.remote_python} -m aof.optchain_verify {self.stage}/task.json bench "
               f"--from {step} --candidate {self.stage}/bcandidate.mlir "
               f"--stock {self.stage}/stock.mlir --regimes {regimes} "
               f"--rounds {rounds}'")
        proc = subprocess.run(["ssh", self.host, cmd], capture_output=True,
                              text=True, timeout=1800)
        out = proc.stdout.strip().splitlines()
        return json.loads(out[-1]) if out else {"ok": False, "error": proc.stderr[-300:]}
