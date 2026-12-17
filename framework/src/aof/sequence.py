"""The sequential optimization walk: SequenceDriver + CandidateVerifier.

The driver owns the boundary walk (advance → agent session → commit), the
progress event stream, the single-writer lock and the final finish.  The
verifier owns ONE candidate's gate pipeline — patch apply, finish, sync gate,
bench — as explicit stages, so gate verdicts survive the bench and every
caller assembles them in the same order.
"""
import fcntl
import json
import time
from dataclasses import dataclass, field
from pathlib import Path

from . import agent, patching, optchain_verify

OPTCHAIN_CARRY = ("case", "prepare/", "inputs/", "optchain/")


def emit_print(message: str):
    print(message, flush=True)


def _ratios_text(ratios: dict) -> str:
    return ", ".join(f"{n}: {r:.3f}x" for n, r in sorted(ratios.items(), key=lambda kv: int(kv[0])))


@dataclass
class GateReport:
    """Everything the gates said about one candidate."""
    finish: dict
    sync: dict | None = None
    bench: dict | None = None
    patch_applied: bool = False
    ok: bool = False
    message: str = ""

    def as_ledger(self) -> dict:
        out = {}
        if self.sync is not None:
            out["sync_gate"] = self.sync
        if self.bench is not None:
            out["bench"] = self.bench
        return out


class CandidateVerifier:
    """One boundary's gate pipeline, applied to every agent submission.

    Stage order (each stage may reject with feedback to the agent):
    1. patch apply — candidate.patch materialized onto the boundary state;
       apply errors are repair feedback, a directly edited candidate.mlir wins
       over a stale patch;
    2. finish — the acceptance criterion (chained replay + hivmc);
    3. sync gate — static WAIT/SET structure analysis, boundaries at/after the
       graph-sync-solver step;
    4. bench — protected-regime regression gate.

    `last_report` carries the per-stage verdicts for the driver's ledger (the
    sync verdict can no longer be clobbered by the bench result).
    """

    def __init__(self, base_state: str, step: int, finish, verdict_sha: str,
                 bench_check=None, gss_idx: int | None = None, emit=print):
        self.base = base_state
        self.step = step
        self.finish = finish
        self.verdict_sha = verdict_sha
        self.bench_check = bench_check
        self.gss_idx = gss_idx
        self.emit = emit
        self.patch_state = {"text": None, "materialized": None}
        self.last_report: GateReport | None = None

    def check(self, candidate_path: Path) -> tuple[bool, str]:
        report = GateReport(finish={})
        self.last_report = report
        current = candidate_path.read_text()
        if current in (self.base, self.patch_state["materialized"]):
            patch_path = candidate_path.parent / "candidate.patch"
            if patch_path.is_file():
                result, apply_error = patching.apply_unified_diff(
                    self.base, patch_path.read_text())
                if result is None:
                    self.patch_state = {"text": None, "materialized": None}
                    report.message = f"the patch did not apply: {apply_error}"
                    self.emit(f"  [verify] step {self.step}: FAIL — {report.message[:150]}")
                    return False, report.message
                candidate_path.write_text(result)
                self.patch_state = {"text": patch_path.read_text(),
                                    "materialized": result}
                report.patch_applied = True
            else:
                self.patch_state = {"text": None, "materialized": None}
        else:
            self.patch_state = {"text": None, "materialized": None}

        verdict = self.finish(self.step, candidate_path.read_text())
        report.finish = verdict
        ok = verdict["verdict"] in ("identity", "divergent")
        if not ok:
            report.message = (verdict.get("error") or verdict.get("log")
                              or "compilation failed")
            self.emit(f"  [verify] step {self.step}: FAIL — {report.message[:150]}")
            return False, report.message
        report.message = (f"compiles; object {verdict.get('sha256', '')[:16]} "
                          f"(stock {self.verdict_sha[:16]})")

        if self.gss_idx is not None and self.step >= self.gss_idx:
            sg = optchain_verify.sync_gate(self.base, candidate_path.read_text())
            report.sync = sg
            if sg["verdict"] == "stall":
                ok = False
                report.message = ("SYNCHRONIZATION GATE: the edit can stall the device "
                                  "(orphaned wait: " + str(sg["orphans"][:2]) + ") — "
                                  "fix the edit so every wait keeps its set, or withdraw")
            elif sg["verdict"] == "removed":
                ok = False
                report.message = ("SYNCHRONIZATION GATE: the edit removed synchronization "
                                  "operations (" + str(sg["removed"][:2]) + ") — restore them "
                                  "or withdraw; removals break device clearance")
            else:
                report.message += "; sync gate hold"

        if ok and self.bench_check is not None:
            b = self.bench_check(self.step, candidate_path.read_text())
            report.bench = b
            if b["verdict"] == "hold":
                report.message += "; bench hold: " + _ratios_text(b["ratios"])
            elif b["verdict"] == "regress":
                ok = False
                report.message = (report.message
                                  + "; but REGRESSED the protected regimes: "
                                  + _ratios_text(b["ratios"])
                                  + f" (tolerance {b['tol']:.2f}) — revise the edit so it "
                                    "holds these regimes, or withdraw")
            else:
                ok = False
                report.message = report.message + "; bench failed: " + b.get("error", "?")[:120]

        report.ok = ok
        self.emit(f"  [verify] step {self.step}: {'OK' if ok else 'FAIL'} — {report.message[:150]}")
        return ok, report.message


class SequenceDriver:
    """The boundary walk.  Single-writer per work dir (flock), progress events
    on every long operation, per-boundary timing with an ETA."""

    def __init__(self, work_dir: Path, store, case_meta: dict, chain: dict,
                 advance, finish, verdict_sha: str, session_runner, limits,
                 boundaries: list[int], gss_idx: int | None = None,
                 bench_check_factory=None, avoid: str | None = None,
                 emit=emit_print):
        self.work_dir = Path(work_dir)
        self.store = store
        self.case_meta = case_meta
        self.chain = chain
        self.advance = advance
        self.finish = finish
        self.verdict_sha = verdict_sha
        self.session_runner = session_runner
        self.limits = limits
        self.boundaries = boundaries
        self.gss_idx = gss_idx
        self.bench_check_factory = bench_check_factory
        self.avoid = avoid
        self.emit = emit

    def _emit(self, message: str):
        self.emit(message)  # the default sink prints flush=True

    def run(self) -> int:
        lock_path = self.work_dir / "sequence.lock"
        lock = open(lock_path, "w")
        try:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                self._emit("[aof] another sequence is already running on this work dir")
                return 1
            return self._walk()
        finally:
            lock.close()

    def _walk(self) -> int:
        total = len(self.chain["steps"])
        started = time.monotonic()
        accepted_edits: list[str] = []
        bench_ledger: list[dict] = []
        bench_by_step: dict = {}
        inputs = self.work_dir / "inputs"
        inputs.mkdir(exist_ok=True)
        try:
            lineage = self.store.read_any("optchain/lineage.mlir").decode(errors="replace")
            prev = self.store.read_any("optchain/lineage-step")
        except KeyError:
            lineage = self.store.read_any("optchain/step-000.mlir").decode(errors="replace")
            prev = 0

        for i, step in enumerate(self.boundaries):
            boundary_started = time.monotonic()
            self._emit(f"[aof] advance {prev}→{step} started "
                       f"(boundary {i + 1}/{len(self.boundaries)})")
            advanced, failed = self.advance(prev, step, lineage,
                                            reanchor=not accepted_edits)
            if failed is not None:
                self._emit(f"[aof] step {step}: lineage advance FAILED at "
                           f"{failed.get('failed_at')} ({failed.get('arg')}): "
                           f"{str(failed.get('error'))[:160]}")
                return 1
            self._emit(f"[aof] advance done in {time.monotonic() - boundary_started:.0f}s")
            (inputs / "optchain-candidate.mlir").write_text(advanced)
            pass_name = next(m["arg"] for m in self.chain["steps"]
                             if m["index"] == step)
            session_case = {**self.case_meta, "stage": "optchain",
                            "pass_boundary": pass_name, "chain_step": step,
                            "sequential": True,
                            "note": "verified accumulated edits: "
                                    + (", ".join(accepted_edits) or "none")}
            bench_check = None
            if self.bench_check_factory is not None:
                session_case["protected_regimes"] = self.bench_check_factory.regimes
                session_case["bench_ledger"] = list(bench_ledger)
                bench_check = self.bench_check_factory(step)
            if self.avoid:
                session_case["avoid"] = self.avoid

            verifier = CandidateVerifier(
                advanced, step, self.finish, self.verdict_sha,
                bench_check=bench_check, gss_idx=self.gss_idx, emit=self.emit)

            turn_emit = (lambda turn, max_turns=self.limits.max_turns, s=step:
                         self._emit(f"[aof] session s{s}: turn {turn}/{max_turns}"))
            self.session_runner(self.work_dir, self.limits, session_case,
                                verifier.check, stage="optchain", progress=turn_emit)
            summary = json.loads((self.work_dir / "agent" / "agent-report.json").read_text())
            accepted = bool(summary.get("has_candidate"))

            with self.store.transaction(f"optchain/sequence/s{step:03d}",
                                        carry=OPTCHAIN_CARRY) as tx:
                tx.put("case", self.case_meta)
                if accepted:
                    for meta in self.chain["steps"]:
                        if meta["index"] == step:
                            meta["status"] = "edited"
                    tx.put("optchain/chain", self.chain)
                    candidate_text = (self.work_dir / "agent" / "candidate.mlir").read_text()
                    self._store_bytes(tx, "optchain/lineage.mlir", candidate_text.encode())
                    self._store_bytes(tx, f"optchain/sequence/s{step:03d}.mlir",
                                      candidate_text.encode())
                    accepted_edits.append(f"s{step} {pass_name}")
                    if verifier.last_report is not None and verifier.last_report.bench \
                            and verifier.last_report.bench.get("ratios"):
                        bench_ledger.append({"step": step, "pass": pass_name,
                                             "ratios": verifier.last_report.bench["ratios"],
                                             "verdict": "hold"})
                else:
                    self._store_bytes(tx, "optchain/lineage.mlir", advanced.encode())
                if verifier.last_report is not None:
                    gates = verifier.last_report.as_ledger()
                    if gates:
                        tx.put("bench", (verifier.last_report.bench
                                         if verifier.last_report.bench is not None
                                         else {"sync_gate": verifier.last_report.sync}))
                if verifier.last_report is not None and verifier.patch_state["text"] is not None:
                    self._store_bytes(tx, f"optchain/sequence/s{step:03d}.patch",
                                      verifier.patch_state["text"].encode())
                tx.put("optchain/lineage-step", step)
                entry = {
                    "step": step, "pass": pass_name, "accepted": accepted,
                    "turns": summary.get("turns_used"), "wall_s": summary.get("wall_s"),
                    "proposal": summary.get("proposal"),
                    "compile_attempts": [a.get("ok") for a in summary.get("compile_attempts", [])],
                    "no_proposal_reason": (summary.get("no_proposal_reason") or "")[:220],
                    "changed_operations": (summary.get("changed_operations") or "")[:220],
                    "last_error": (summary.get("compile_attempts") or [{}])[-1].get("error", "")[-220:],
                }
                if verifier.last_report is not None:
                    if verifier.last_report.sync is not None:
                        entry["sync_gate"] = verifier.last_report.sync
                    if verifier.last_report.bench is not None:
                        entry["bench"] = verifier.last_report.bench
                    if verifier.last_report.as_ledger():
                        entry["gates"] = verifier.last_report.as_ledger()
                tx.put(f"optchain/sequence/s{step:03d}.json", entry)
                transcript = self.work_dir / "agent" / "transcript.jsonl"
                if transcript.is_file():
                    tx.file(f"optchain/sequence/s{step:03d}-transcript.jsonl", transcript)
            dt = time.monotonic() - boundary_started
            eta = ((time.monotonic() - started) / (i + 1)
                   * (len(self.boundaries) - i - 1))
            self._emit(f"[aof] step {step} ({pass_name}): "
                       f"{'ACCEPTED (verified)' if accepted else 'rejected / no candidate'} "
                       f"turns={summary.get('turns')} wall={dt:.0f}s "
                       f"[{i + 1}/{len(self.boundaries)}, eta ~{eta / 60:.0f} min]")
            lineage = (self.work_dir / "agent" / "candidate.mlir").read_text() if accepted else advanced
            prev = step

        verdict = self.finish(prev, lineage)
        with self.store.transaction("optchain/sequence-finish",
                                    carry=OPTCHAIN_CARRY) as tx:
            tx.put("case", self.case_meta)
            tx.put("optchain/final-verdict", verdict)
            snapshot = Path(verdict.get("snapshot", ""))
            if snapshot.is_file():
                tx.file("optchain/final-snapshot.mlir", snapshot)
        detail = verdict.get("error") or verdict.get("sha256", "")[:16]
        self._emit(f"[aof] final object: {verdict['verdict']} ({detail})")
        return 0 if verdict["verdict"] in ("identity", "divergent") else 1

    def _store_bytes(self, tx, name: str, data: bytes):
        import os
        tmp = self.work_dir / ".store-tmp.bin"
        tmp.write_bytes(data)
        tx.file(name, tmp)
        os.unlink(tmp)
