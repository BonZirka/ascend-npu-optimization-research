"""Remote verification runner for the optchain sequence.

    Deployed on the NPU host (PYTHONPATH=<framework>/src); reads a task JSON
    produced by `aof optchain-sequence --host` and either advances a lineage
    state across a boundary range, finishes a candidate (the acceptance
    criterion) or benches a candidate interleaved with stock (the
    performance gate).  Usage:

    python -m aof.optchain_verify <task.json> advance --from A --to B
    python -m aof.optchain_verify <task.json> finish --from A
    python -m aof.optchain_verify <task.json> bench --from A --candidate C \
        --stock S --regimes N1,N2 [--rounds R]

The task JSON carries: steps (chain metas), module_attrs, opt (bishengir-opt
path), hivmc_cmd, stock_sha256 (the fixture npubin's sha), hivmc_stock_sha256
(the hivmc-path stock reference recorded by the prepare's identity gate —
verdicts prefer it) and, for bench, {"fixture", "kernel"}.
For "advance", state/candidate names the input lineage file and the advanced
state is written next to it as <state>.advanced.  For "finish", candidate
names the edited state and the verdict JSON is printed to stdout.  For
"bench", candidate/stock name IR files; both are compiled, then benched in
interleaved rounds per regime (drift cancels); the measurements JSON is
printed to stdout.
"""
import hashlib
import json
import os
import shutil
import statistics
import sys
from dataclasses import dataclass
from pathlib import Path

from . import optchain


@dataclass(frozen=True)
class StockRef:
    """The sha pair a work dir verifies against.

    fixture_sha  — the fixture npubin's sha (prepare/kernel.npubin)
    hivmc_sha    — the hivmc-path stock bytes, recorded by the prepare's
                   mismatch-tolerant identity gate (prepare/hivmc-identity)

    Verdicts compare against `reference`: the hivmc-path bytes when recorded,
    else the fixture npubin (pre-gate work dirs, whose stock is the hivmc-path
    bytes anyway).
    """
    fixture_sha: str
    hivmc_sha: str | None = None

    @classmethod
    def resolve(cls, task_or_store) -> "StockRef":
        """Accept a remote task JSON dict or a local CheckpointStore."""
        if isinstance(task_or_store, dict):
            return cls(fixture_sha=task_or_store["stock_sha256"],
                       hivmc_sha=task_or_store.get("hivmc_stock_sha256") or None)
        store = task_or_store
        try:
            hivmc_sha = store.read_any("prepare/hivmc-identity").get("hivmc_stock_sha256")
        except KeyError:
            hivmc_sha = None
        return cls(fixture_sha=hashlib.sha256(
            store.read_any("prepare/kernel.npubin")).hexdigest(),
            hivmc_sha=hivmc_sha or None)

    @property
    def reference(self) -> str:
        return self.hivmc_sha or self.fixture_sha


def verdict_reference_sha(task_or_store) -> str:
    """The reference sha that finish/validate verdicts compare against
    (StockRef.resolve(task_or_store).reference)."""
    return StockRef.resolve(task_or_store).reference


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    task_path, mode = argv[0], argv[1]
    opts = {}
    for i in range(2, len(argv), 2):
        opts[argv[i].lstrip("-")] = argv[i + 1]
    task = json.loads(Path(task_path).read_text())
    work = Path(task_path).parent
    opt_bin = Path(task["opt"])
    steps = task["steps"]
    target = task.get("target")
    if mode == "advance":
        state = Path(opts["state"]).read_text()
        advanced, failed = optchain.advance_chain(steps, state, int(opts["from"]),
                                                  int(opts["to"]), opt_bin, work,
                                                  target,
                                                  reanchor=opts.get("reanchor", "1") != "0")
        if failed is not None:
            print(json.dumps({"ok": False, **failed}))
            return 1
        out = Path(opts["state"] + ".advanced")
        out.write_text(advanced)
        print(json.dumps({"ok": True, "out": str(out)}))
        return 0
    if mode == "finish":
        candidate = Path(opts["candidate"]).read_text()
        verdict = optchain.finish_chain(steps, candidate, int(opts["from"]),
                                        task.get("module_attrs"), opt_bin,
                                        task["hivmc_cmd"], verdict_reference_sha(task), work,
                                        target=target)
        print(json.dumps(verdict))
        return 0 if verdict["verdict"] in ("identity", "divergent") else 1
    if mode == "bench":
        from . import roundtrip
        regimes = [int(x) for x in opts["regimes"].split(",") if x.strip()]
        rounds = int(opts.get("rounds", 3))
        build_root = work / "bench-build"
        cand_verdict = optchain.finish_chain(
            steps, Path(opts["candidate"]).read_text(), int(opts["from"]),
            task.get("module_attrs"), opt_bin, task["hivmc_cmd"],
            verdict_reference_sha(task), build_root / "cand", target=target)
        if cand_verdict["verdict"] not in ("identity", "divergent"):
            print(json.dumps({"ok": False, "error": "candidate compile failed"}))
            return 1
        cand_obj = build_root / "cand" / "finish.o"
        stock_obj = build_root / "stock.o"
        baseline_sha = None
        if not stock_obj.is_file():
            # The no-edit stock baseline IS the oracle lineage: there are no
            # edits to propagate, so re-anchoring every step on its oracle
            # state (unreplayable steps included) is exactly correct.  The
            # unreplayable refusal in finish_chain protects EDITED candidates;
            # the baseline advances like the sequence's unedited base lineage
            # (reanchor=True) and is compiled here directly.
            baseline_state, failed = optchain.advance_chain(
                steps, Path(opts["stock"]).read_text(), 0, len(steps),
                opt_bin, build_root / "stock", target, reanchor=True)
            if failed is not None:
                print(json.dumps({"ok": False, **failed}))
                return 1
            snap = build_root / "stock" / "finish-snapshot.mlir"
            snap.write_text(optchain.ensure_module_attrs(baseline_state,
                                                         task.get("module_attrs")))
            stock_result = optchain._hivmc_compile(task["hivmc_cmd"], snap,
                                                   build_root / "stock" / "finish.o", 900)
            if stock_result["verdict"] == "failed":
                print(json.dumps({"ok": False, "error": "stock compile failed"}))
                return 1
            baseline_sha = stock_result["sha256"]
            shutil.move(str(build_root / "stock" / "finish.o"), str(stock_obj))
        # The bench baseline is the SAME-PIPELINE no-edit replay object: the replay
        # has known canonical-gap divergence from the driver's stock npubin, so
        # comparing candidates against the driver stock would attribute the
        # pipeline's own penalty to the edits.  Identity with the verdict
        # reference (verdict_reference_sha: the hivmc-path stock bytes when the
        # prepare recorded them, else the driver stock) is recorded when it
        # holds, not required.
        bench_cfg = task["bench"]
        # the cli stages the fixture under $HOME/aof-sequence/<work> on the
        # host: expand both ~ and environment variables or the warm run gets
        # a nonexistent relative path
        fixture = Path(os.path.expanduser(os.path.expandvars(bench_cfg["fixture"])))
        kernel = bench_cfg["kernel"]
        env_key = bench_cfg.get("env_key", "AOF_BENCH_N")
        run_root = work / "bench-runs"
        run_root.mkdir(parents=True, exist_ok=True)
        out = {"ok": True, "rounds": rounds, "regimes": {},
               "env_key": env_key,
               "baseline_sha256": baseline_sha,
               "baseline_is_stock": baseline_sha == verdict_reference_sha(task)}
        for n in regimes:
            runtime = run_root / f"n{n}"
            runtime.mkdir(parents=True, exist_ok=True)
            if roundtrip.find_npubin(runtime / "cache", kernel) is None:
                warm = roundtrip.run_user_file(fixture, run_root, f"warm-n{n}",
                                               fixture_env={env_key: str(n)},
                                               runtime_dir=runtime)
                if warm.returncode != 0:
                    print(json.dumps({"ok": False, "error": f"warm run failed n={n}: "
                                                            f"{warm.stderr[-200:]}"}))
                    return 1
            npubin = roundtrip.find_npubin(runtime / "cache", kernel)
            stock_bytes = npubin.read_bytes()
            cand_bytes = cand_obj.read_bytes()
            samples = {"stock": [], "cand": []}
            for r in range(rounds):
                for name, blob in (("stock", stock_bytes), ("cand", cand_bytes)):
                    npubin.write_bytes(blob)
                    b = roundtrip.run_user_file(fixture, run_root, f"b-n{n}-r{r}-{name}",
                                                fixture_env={env_key: str(n),
                                                             "AOF_BENCH": "1"},
                                                runtime_dir=runtime)
                    ms = roundtrip.parse_bench_ms(b.stdout)
                    if ms is None:
                        print(json.dumps({"ok": False, "error": f"bench parse failed "
                                                                f"n={n} {name} "
                                                                f"round={r}"}))
                        return 1
                    samples[name].append(ms)
                npubin.write_bytes(stock_bytes)
            out["regimes"][str(n)] = {
                name: {"median": statistics.median(xs), "min": min(xs), "max": max(xs),
                       "all": xs}
                for name, xs in samples.items()}
        print(json.dumps(out))
        return 0
    raise SystemExit(f"unknown mode {mode!r}")


if __name__ == "__main__":
    raise SystemExit(main())
