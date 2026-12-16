"""Optchain sequence tests: the per-edit acceptance loop over the fake chain."""
import contextlib
import difflib
import hashlib
import io
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from aof import agent, cli, optchain_verify
from hivm_fakes import FIXTURE, hivmc_script, make_toolchain, run_prepare, read_store
from test_optchain import (CAPTURE_OUTPUT_U, INPUT, OPT_SCRIPT_U, STATE_AFTER_C_U,
                           opt_toolchain)

POISON = '    "poison.op"() : () -> ()\n'
FIXED_EDIT = INPUT.replace('    "useless.op"() : () -> ()\n', '    "work.op"() : () -> ()\n')

# the boundary-2 state the sequence hands the agent: the fake chain's pass-a
# and pass-b replayed over INPUT (the same replacements OPT_SCRIPT applies)
ADVANCED_S2 = (INPUT.replace('    "useless.op"() : () -> ()\n', '')
               .replace('    "work.op"() : () -> ()',
                        '  "marked.op"() : () -> ()\n  "work.op"() : () -> ()'))


def _prepare(root: Path, stages: str = "ttadapter,hivm") -> Path:
    fixture = root / "launch.py"
    fixture.write_text(FIXTURE)
    tools = opt_toolchain(root)
    work, status = run_prepare(root, fixture, tools, stages=stages)
    assert status == 0
    (work / "prepare" / "kernel.ttadapter.mlir").write_text(INPUT)
    shutil.copy2(work / "prepare" / "kernel.ttadapter.mlir",
                 work / "inputs" / "kernel.ttadapter.mlir")
    capture_file = root / "capture-output.txt"
    from test_optchain import CAPTURE_OUTPUT
    capture_file.write_text(CAPTURE_OUTPUT)
    os.environ["AOF_CAPTURE_OUTPUT"] = str(capture_file)
    return work


def _chat_seq(calls_list):
    """chat side_effect handing out successive tool-call rounds."""
    state = {"n": 0}

    def chat(messages, tools):
        calls = calls_list[min(state["n"], len(calls_list) - 1)]
        state["n"] += 1
        return {"tool_calls": calls}, {}

    return chat


def _wc(content):
    return {"function": {"name": "write_file", "arguments": json.dumps(
        {"path": "candidate.mlir", "content": content})}}


def _patch(content):
    return {"function": {"name": "write_file", "arguments": json.dumps(
        {"path": "candidate.patch", "content": content})}}


def _udiff(base: str, new: str) -> str:
    return "".join(difflib.unified_diff(base.splitlines(True), new.splitlines(True),
                                        fromfile="candidate.mlir", tofile="candidate.mlir"))


def _finish(proposal=True):
    return {"function": {"name": "finish", "arguments": json.dumps({"proposal": proposal})}}


@contextlib.contextmanager
def _with_fake_bench(ratios_seq, *, finish_shas=None, nway=None):
    """Patch cli._optchain_runners so the local runners gain a scripted bench closure.

    finish_shas scripts the finish verdicts: each finish writes the sha text
    as the fin-<step>/finish.o object (the path the command reads back),
    records (step, finished_text) into the second yielded list and returns
    {"verdict": "identity", "sha256": sha}.  nway scripts the bench_nway
    runner stdout; the first yielded list collects the scripts handed to the
    (patched) runner transport."""
    real = cli._optchain_runners
    if isinstance(ratios_seq, dict):
        ratios_seq = [ratios_seq]
    finish_calls = []

    def wrapper(work_dir, store, host, remote_python, remote_src, bench=None,
                target=None, opt_binary=None):
        advance, finish, chain, stock_sha, stage, _ = real(work_dir, store, None,
                                                           remote_python, remote_src)
        scripted = list(ratios_seq)

        def bench(step, candidate_text):
            ratios = scripted.pop(0) if len(scripted) > 1 else scripted[0]
            return {"ok": True, "regimes": {
                n: {"stock": {"median": 1.0}, "cand": {"median": r}} for n, r in ratios.items()}}

        if finish_shas is not None:
            shas = list(finish_shas)

            def finish(step, candidate_text):
                fin = work_dir / "optchain-sequence" / f"fin-{step:03d}"
                fin.mkdir(parents=True, exist_ok=True)
                sha = shas.pop(0) if len(shas) > 1 else shas[0]
                (fin / "finish.o").write_text(sha)
                finish_calls.append((step, candidate_text))
                return {"verdict": "identity", "sha256": sha,
                        "snapshot": str(fin / "finish-snapshot.mlir")}

        return advance, finish, chain, stock_sha, stage, bench

    with patch.object(cli, "_optchain_runners", side_effect=wrapper):
        if nway is None:
            yield None
            return
        scripts = []

        def nway_runner(script):
            scripts.append(script)
            return nway

        with patch.object(cli, "_attribute_bench_runner", return_value=nway_runner):
            yield scripts, finish_calls


class OptchainSequenceTest(unittest.TestCase):
    def test_sequence_bench_gate_rejects_regression(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = _prepare(root)
            self.assertEqual(cli.main(["optchain-capture", str(work)]), 0)
            store = read_store(work)
            # the candidate compiles, but the bench reports a 32M regression
            calls = [_wc(INPUT.replace('"work.op"', '"marked.work.op"')), _finish(True)]
            cfg, chat = (patch.object(agent, "load_provider_config",
                                      return_value=dict(base_url="u", api_key="k")),
                         patch.object(agent.ChatClient, "chat", side_effect=_chat_seq([calls])))
            with cfg, _with_fake_bench({"33554432": 0.958, "8388608": 0.99}), chat:
                rc = cli.main(["optchain-sequence", str(work), "--boundaries", "2",
                               "--bench-regimes", "33554432,8388608", "--host", "unused"])
            self.assertEqual(rc, 0)
            entry = store.read_any("optchain/sequence/s002.json")
            self.assertFalse(entry["accepted"])
            self.assertEqual(entry["compile_attempts"], [False, False])
            self.assertEqual(entry["bench"]["verdict"], "regress")
            self.assertEqual(store.read_any("optchain/lineage-step"), 2)
            chain = store.read_any("optchain/chain")
            self.assertNotEqual(chain["steps"][1]["status"], "edited")

    def test_sequence_bench_gate_accepts_hold_and_ledgers(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = _prepare(root)
            self.assertEqual(cli.main(["optchain-capture", str(work)]), 0)
            store = read_store(work)
            calls2 = [_wc(INPUT.replace('"work.op"', '"marked.work.op"')), _finish(True)]
            calls4 = [_wc(INPUT.replace('    "useless.op"() : () -> ()\n', '')), _finish(True)]
            seen_cases = []
            real_run = agent.run_edit_session

            def spy_run(work_dir, client, limits, case, compile_check, **kw):
                seen_cases.append(dict(case))
                return real_run(work_dir, client, limits, case, compile_check, **kw)

            cfg, chat, spy = (patch.object(agent, "load_provider_config",
                                           return_value=dict(base_url="u", api_key="k")),
                              patch.object(agent.ChatClient, "chat",
                                           side_effect=_chat_seq([calls2, calls4])),
                              patch.object(agent, "run_edit_session", side_effect=spy_run))
            with cfg, spy, _with_fake_bench([{"33554432": 0.995, "8388608": 1.0},
                                             {"33554432": 0.999, "8388608": 1.001}]), chat:
                rc = cli.main(["optchain-sequence", str(work), "--boundaries", "2,3",
                               "--bench-regimes", "33554432,8388608", "--host", "unused"])
            self.assertEqual(rc, 0)
            entry2 = store.read_any("optchain/sequence/s002.json")
            entry4 = store.read_any("optchain/sequence/s003.json")
            self.assertTrue(entry2["accepted"])
            self.assertTrue(entry4["accepted"])
            self.assertEqual(entry2["bench"]["verdict"], "hold")
            # the second session saw the first boundary's bench in its case facts
            self.assertEqual(seen_cases[1]["bench_ledger"],
                             [{"step": 2, "pass": seen_cases[1]["bench_ledger"][0]["pass"],
                               "ratios": {"33554432": 0.995, "8388608": 1.0},
                               "verdict": "hold"}])
            self.assertEqual(seen_cases[1]["protected_regimes"], [8388608, 33554432])

    def test_bench_requires_host(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = _prepare(root)
            self.assertEqual(cli.main(["optchain-capture", str(work)]), 0)
            with self.assertRaises(SystemExit):
                cli.main(["optchain-sequence", str(work), "--boundaries", "2",
                          "--bench-regimes", "33554432"])

    def test_sequence_local_target_reaches_finish(self):
        # regression: the local finish must pass --target as a keyword to
        # finish_chain (it used to land in the timeout_s parameter slot)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = _prepare(root)
            self.assertEqual(cli.main(["optchain-capture", str(work)]), 0)
            store = read_store(work)
            calls = [_wc(INPUT.replace('"work.op"', '"marked.work.op"')), _finish(True)]
            cfg, chat = (patch.object(agent, "load_provider_config",
                                      return_value=dict(base_url="u", api_key="k")),
                         patch.object(agent.ChatClient, "chat", side_effect=_chat_seq([calls])))
            with cfg, chat:
                self.assertEqual(cli.main(["optchain-sequence", str(work),
                                           "--boundaries", "2",
                                           "--target", "fake950"]), 0)
            entry = store.read_any("optchain/sequence/s002.json")
            self.assertTrue(entry["accepted"])
            self.assertEqual(store.read_any("optchain/final-verdict")["verdict"], "identity")

    def test_sequence_accepts_verified_edits(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = _prepare(root)
            self.assertEqual(cli.main(["optchain-capture", str(work)]), 0)
            store = read_store(work)
            # agent: apply a benign edit at boundary 2, finish, compiles -> accepted
            calls = [_wc(INPUT.replace('"work.op"', '"marked.work.op"')), _finish(True)]
            cfg, chat = (patch.object(agent, "load_provider_config",
                                      return_value=dict(base_url="u", api_key="k")),
                         patch.object(agent.ChatClient, "chat", side_effect=_chat_seq([calls])))
            with cfg, chat:
                self.assertEqual(cli.main(["optchain-sequence", str(work),
                                           "--boundaries", "2"]), 0)
            chain = store.read_any("optchain/chain")
            self.assertEqual(chain["steps"][1]["status"], "edited")
            entry = store.read_any("optchain/sequence/s002.json")
            self.assertTrue(entry["accepted"])
            self.assertEqual(entry["compile_attempts"], [True])
            verdict = store.read_any("optchain/final-verdict")
            self.assertEqual(verdict["verdict"], "identity")
            self.assertEqual(store.read_any("optchain/lineage-step"), 2)

    def test_sequence_feedback_round_recovers(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = _prepare(root)
            self.assertEqual(cli.main(["optchain-capture", str(work)]), 0)
            store = read_store(work)
            # first candidate poisons the chain (fake opt fails on poison),
            # verification fails, agent revises to a benign edit -> accepted
            poison_edit = INPUT.replace('"work.op"', '"marked.work.op"').replace(
                '    "marked.work.op"() : () -> ()',
                '    "marked.work.op"() : () -> ()\n    "poison.op"() : () -> ()')
            fixed = INPUT.replace('"work.op"', '"marked.work.op"')
            calls1 = [_wc(poison_edit), _finish(True)]
            calls2 = [_wc(fixed), _finish(True)]
            cfg, chat = (patch.object(agent, "load_provider_config",
                                      return_value=dict(base_url="u", api_key="k")),
                         patch.object(agent.ChatClient, "chat",
                                      side_effect=_chat_seq([calls1, calls2])))
            with cfg, chat:
                self.assertEqual(cli.main(["optchain-sequence", str(work),
                                           "--boundaries", "1"]), 0)
            entry = store.read_any("optchain/sequence/s001.json")
            self.assertTrue(entry["accepted"])
            self.assertEqual(entry["compile_attempts"], [False, True])

    def test_sequence_patch_applied_and_accepted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = _prepare(root)
            self.assertEqual(cli.main(["optchain-capture", str(work)]), 0)
            store = read_store(work)
            # the agent submits a unified diff against the boundary's advanced
            # state; compute that state exactly as the framework does
            from aof import optchain as _oc
            from test_optchain import opt_toolchain
            chain = read_store(work).read_any("optchain/chain")
            opt_bin = opt_toolchain(Path(tempfile.mkdtemp())) / "bishengir-opt"
            base, _failed = _oc.advance_chain(
                chain["steps"], chain["steps"][0]["oracle_state"], 0, 2,
                opt_bin, Path(tempfile.mkdtemp()), None, True)
            patched = base.replace('"work.op"', '"marked.work.op"')
            patch_text = _udiff(base, patched)
            calls = [_patch(patch_text), _finish(True)]
            cfg, chat = (patch.object(agent, "load_provider_config",
                                      return_value=dict(base_url="u", api_key="k")),
                         patch.object(agent.ChatClient, "chat", side_effect=_chat_seq([calls])))
            with cfg, chat:
                self.assertEqual(cli.main(["optchain-sequence", str(work),
                                           "--boundaries", "2"]), 0)
            entry = store.read_any("optchain/sequence/s002.json")
            self.assertTrue(entry["accepted"])
            self.assertEqual(entry["compile_attempts"], [True])
            self.assertEqual(store.read_any("optchain/sequence/s002.mlir").decode(), patched)
            self.assertEqual(store.read_any("optchain/sequence/s002.patch").decode(),
                             patch_text)
            chain = store.read_any("optchain/chain")
            self.assertEqual(chain["steps"][1]["status"], "edited")
            self.assertEqual(store.read_any("optchain/final-verdict")["verdict"], "identity")

    def test_sequence_patch_mismatch_gets_repair_round(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = _prepare(root)
            self.assertEqual(cli.main(["optchain-capture", str(work)]), 0)
            store = read_store(work)
            # the patch was diffed against the pre-chain input, so its context
            # lines cannot match the boundary's advanced state; the agent never
            # repairs and withdraws in the repair round
            stale = _udiff(INPUT, INPUT.replace('"work.op"', '"marked.work.op"'))
            calls = [[_patch(stale), _finish(True)], [_finish(False)]]
            cfg, chat = (patch.object(agent, "load_provider_config",
                                      return_value=dict(base_url="u", api_key="k")),
                         patch.object(agent.ChatClient, "chat", side_effect=_chat_seq(calls)))
            with cfg, chat:
                self.assertEqual(cli.main(["optchain-sequence", str(work),
                                           "--boundaries", "2"]), 0)
            entry = store.read_any("optchain/sequence/s002.json")
            self.assertFalse(entry["accepted"])
            self.assertEqual(entry["compile_attempts"], [False])
            # the failed apply became that round's feedback with the applier's error
            self.assertIn("no matching context", entry["last_error"])
            self.assertEqual(entry["turns"], 2)
            transcript = store.read_any("optchain/sequence/s002-transcript.jsonl").decode()
            self.assertIn("compile_feedback", transcript)
            self.assertIn("the patch did not apply", transcript)
            self.assertIn("no matching context was found in the remaining base", transcript)
            chain = store.read_any("optchain/chain")
            self.assertNotEqual(chain["steps"][1]["status"], "edited")

    def test_sequence_no_proposal_advances_lineage(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = _prepare(root)
            self.assertEqual(cli.main(["optchain-capture", str(work)]), 0)
            store = read_store(work)
            calls = [_finish(False)]
            cfg, chat = (patch.object(agent, "load_provider_config",
                                      return_value=dict(base_url="u", api_key="k")),
                         patch.object(agent.ChatClient, "chat", side_effect=_chat_seq([calls])))
            with cfg, chat:
                self.assertEqual(cli.main(["optchain-sequence", str(work),
                                           "--boundaries", "1,2"]), 0)
            self.assertEqual(store.read_any("optchain/lineage-step"), 2)
            self.assertFalse(store.read_any("optchain/sequence/s001.json")["accepted"])
            self.assertFalse(store.read_any("optchain/sequence/s002.json")["accepted"])
            verdict = store.read_any("optchain/final-verdict")
            self.assertEqual(verdict["verdict"], "identity")

    def test_edit_rollback_on_failed_finish(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = _prepare(root)
            self.assertEqual(cli.main(["optchain-capture", str(work)]), 0)
            store = read_store(work)
            broken = root / "broken.mlir"
            # a module attribute the fake bishengir-opt chokes on downstream
            broken.write_text(INPUT.replace("func.func @demo_kernel() {",
                                            'func.func @demo_kernel() {\n    "poison.op"() : () -> ()'))
            self.assertEqual(
                cli.main(["optchain-edit", str(work), "--step", "1", "--file", str(broken)]), 1)
            chain = store.read_any("optchain/chain")
            self.assertEqual(chain["steps"][0]["status"], "accepted")
            self.assertEqual(store.read_any("optchain/step-001.mlir"),
                             store.read_any("optchain/step-001.genuine.mlir"))
            verdict = store.read_any("optchain/step-001.validate")
            self.assertEqual(verdict["verdict"], "invalid")
            self.assertTrue(verdict.get("rolled_back"))

    def test_evaluate_candidate_from_optchain(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = _prepare(root)
            self.assertEqual(cli.main(["optchain-capture", str(work)]), 0)
            calls = [_wc(INPUT.replace('"work.op"', '"marked.work.op"')), _finish(True)]
            cfg, chat = (patch.object(agent, "load_provider_config",
                                      return_value=dict(base_url="u", api_key="k")),
                         patch.object(agent.ChatClient, "chat", side_effect=_chat_seq([calls])))
            with cfg, chat:
                self.assertEqual(cli.main(["optchain-sequence", str(work),
                                           "--boundaries", "2"]), 0)
            self.assertEqual(cli.main(["evaluate", str(work),
                                       "--candidate-from-optchain", "--no-run"]), 0)
            store = read_store(work)
            revision = next(c.id for c in store.history() if c.label == "evaluate/candidate")
            result = store.read(revision, "evaluate/candidate/result")
            self.assertEqual(result["verdict"], "COMPILED")
            revision = next(c.id for c in store.history() if c.label == "evaluate/candidate")
            binary_sha = hashlib.sha256(store.read(revision, "evaluate/candidate/kernel.o")).hexdigest()
            self.assertEqual(binary_sha,
                             store.read_any("optchain/final-verdict")["sha256"])


class OptchainVerifyBenchBaselineTest(unittest.TestCase):
    """The bench gate's stock baseline is the no-edit oracle lineage: it must
    cross unreplayable steps via their oracle states (optchain_verify bench
    mode drives the deployed runner, which the _with_fake_bench tests fake
    away at the cli level)."""

    def _prepare(self, root: Path) -> Path:
        fixture = root / "launch.py"
        fixture.write_text(FIXTURE)
        tools = opt_toolchain(root)
        (tools / "bishengir-opt").write_text(OPT_SCRIPT_U)
        work, status = run_prepare(root, fixture, tools)
        assert status == 0
        (work / "prepare" / "kernel.ttadapter.mlir").write_text(INPUT)
        capture_file = root / "capture-output.txt"
        capture_file.write_text(CAPTURE_OUTPUT_U)
        os.environ["AOF_CAPTURE_OUTPUT"] = str(capture_file)
        self.addCleanup(os.environ.pop, "AOF_CAPTURE_OUTPUT", None)
        return work

    def test_bench_baseline_compiles_across_unreplayable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = self._prepare(root)
            self.assertEqual(cli.main(["optchain-capture", str(work)]), 0)
            store = read_store(work)
            chain = store.read_any("optchain/chain")
            self.assertTrue(chain["steps"][1]["unreplayable"])
            tools = root / "tools"
            stock_sha = hashlib.sha256(store.read_any("prepare/kernel.npubin")).hexdigest()
            # the remote task layout _optchain_runners stages on the host
            seq = work / "optchain-sequence"
            seq.mkdir()
            fixture = seq / "fixture.py"
            fixture.write_text(FIXTURE)
            task = {"steps": chain["steps"], "module_attrs": chain.get("module_attrs"),
                    "opt": str(tools / "bishengir-opt"),
                    "hivmc_cmd": [str(tools / "hivmc"), "in", "-o", "out.o"],
                    "stock_sha256": stock_sha, "target": None,
                    "bench": {"fixture": str(fixture), "kernel": "demo",
                              "env_key": "AOF_BENCH_N"}}
            (seq / "task.json").write_text(json.dumps(task))
            (seq / "stock.mlir").write_text(store.read_any("optchain/step-000.mlir").decode())
            (seq / "bcandidate.mlir").write_text(
                STATE_AFTER_C_U.replace('"work.op"', '"edited.op"'))
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = optchain_verify.main(
                    [str(seq / "task.json"), "bench", "--from", "3",
                     "--candidate", str(seq / "bcandidate.mlir"),
                     "--stock", str(seq / "stock.mlir"), "--regimes", "8"])
            out = json.loads(buf.getvalue().strip().splitlines()[-1])
            self.assertEqual(rc, 0)
            self.assertTrue(out["ok"], out.get("error"))
            self.assertEqual(out["baseline_sha256"], stock_sha)
            self.assertTrue(out["baseline_is_stock"])
            self.assertEqual(out["regimes"]["8"]["cand"]["median"],
                             out["regimes"]["8"]["stock"]["median"])


class VerdictReferenceShaTest(unittest.TestCase):
    """The verdict-reference rule (62d4dde): compare finished objects against
    hivmc_stock_sha256 when present, else stock_sha256 — the pre-change task
    JSONs carry only the fixture sha and their stock is the hivmc-path bytes."""

    def test_hivmc_sha_wins_when_present(self):
        self.assertEqual(optchain_verify.verdict_reference_sha(
            {"stock_sha256": "aa", "hivmc_stock_sha256": "bb"}), "bb")

    def test_falls_back_to_stock_sha(self):
        self.assertEqual(optchain_verify.verdict_reference_sha(
            {"stock_sha256": "aa"}), "aa")

    def test_empty_hivmc_sha_falls_back(self):
        self.assertEqual(optchain_verify.verdict_reference_sha(
            {"stock_sha256": "aa", "hivmc_stock_sha256": ""}), "aa")


class OptchainVerifyFinishReferenceTest(unittest.TestCase):
    """optchain_verify's finish/bench verdicts on a MISMATCH-regime task: the
    fake hivmc always emits b'@demoAOF-MISMATCH' while the fixture npubin is
    b'@demo', so the fixture sha is the wrong reference for the hivmc-path
    handoffs and the task's hivmc_stock_sha256 must govern."""

    def _prepare(self, root: Path) -> tuple:
        fixture = root / "launch.py"
        fixture.write_text(FIXTURE)
        tools = opt_toolchain(root)
        hivmc = tools / "hivmc"
        hivmc.write_text(hivmc_script(mismatch=True))
        hivmc.chmod(0o755)
        work, status = run_prepare(root, fixture, tools)
        assert status == 0
        (work / "prepare" / "kernel.ttadapter.mlir").write_text(INPUT)
        capture_file = root / "capture-output.txt"
        capture_file.write_text(CAPTURE_OUTPUT_U)
        os.environ["AOF_CAPTURE_OUTPUT"] = str(capture_file)
        self.addCleanup(os.environ.pop, "AOF_CAPTURE_OUTPUT", None)
        return work, tools

    def _finish(self, work: Path, tools: Path, chain: dict, refs: dict) -> dict:
        seq = work / "optchain-sequence"
        seq.mkdir(parents=True, exist_ok=True)
        cand = seq / "cand.mlir"
        cand.write_text(STATE_AFTER_C_U)
        task = {"steps": chain["steps"], "module_attrs": chain.get("module_attrs"),
                "opt": str(tools / "bishengir-opt"),
                "hivmc_cmd": [str(tools / "hivmc"), "in", "-o", "out.o"],
                "target": None, **refs}
        (seq / "task.json").write_text(json.dumps(task))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = optchain_verify.main([str(seq / "task.json"), "finish", "--from", "3",
                                       "--candidate", str(cand)])
        self.assertEqual(rc, 0)
        return json.loads(buf.getvalue().strip().splitlines()[-1])

    def test_hivmc_reference_overrides_matching_stock_sha(self):
        # the object matches the task's stock_sha256, but the task carries a
        # DIFFERENT hivmc reference: the verdict must follow the hivmc sha
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work, tools = self._prepare(root)
            self.assertEqual(cli.main(["optchain-capture", str(work)]), 0)
            chain = read_store(work).read_any("optchain/chain")
            out = self._finish(work, tools, chain, {
                "stock_sha256": hashlib.sha256(b"@demoAOF-MISMATCH").hexdigest(),
                "hivmc_stock_sha256": "ee" * 32})
            self.assertEqual(out["verdict"], "divergent")

    def test_hivmc_reference_gives_identity_despite_foreign_stock(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work, tools = self._prepare(root)
            self.assertEqual(cli.main(["optchain-capture", str(work)]), 0)
            chain = read_store(work).read_any("optchain/chain")
            out = self._finish(work, tools, chain, {
                "stock_sha256": "ff" * 32,
                "hivmc_stock_sha256": hashlib.sha256(b"@demoAOF-MISMATCH").hexdigest()})
            self.assertEqual(out["verdict"], "identity")

    def test_stock_only_task_falls_back(self):
        # the pre-change task JSONs: no hivmc field, stock = the hivmc-path bytes
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work, tools = self._prepare(root)
            self.assertEqual(cli.main(["optchain-capture", str(work)]), 0)
            chain = read_store(work).read_any("optchain/chain")
            out = self._finish(work, tools, chain, {
                "stock_sha256": hashlib.sha256(b"@demoAOF-MISMATCH").hexdigest()})
            self.assertEqual(out["verdict"], "identity")

    def test_bench_mismatch_regime_gates_on_hivmc_reference(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work, tools = self._prepare(root)
            self.assertEqual(cli.main(["optchain-capture", str(work)]), 0)
            store = read_store(work)
            chain = store.read_any("optchain/chain")
            hivmc_sha = hashlib.sha256(b"@demoAOF-MISMATCH").hexdigest()
            stock_sha = hashlib.sha256(store.read_any("prepare/kernel.npubin")).hexdigest()
            self.assertNotEqual(hivmc_sha, stock_sha)
            seq = work / "optchain-sequence"
            seq.mkdir()
            fixture = seq / "fixture.py"
            fixture.write_text(FIXTURE)
            task = {"steps": chain["steps"], "module_attrs": chain.get("module_attrs"),
                    "opt": str(tools / "bishengir-opt"),
                    "hivmc_cmd": [str(tools / "hivmc"), "in", "-o", "out.o"],
                    "stock_sha256": stock_sha, "hivmc_stock_sha256": hivmc_sha,
                    "target": None,
                    "bench": {"fixture": str(fixture), "kernel": "demo",
                              "env_key": "AOF_BENCH_N"}}
            (seq / "task.json").write_text(json.dumps(task))
            (seq / "stock.mlir").write_text(store.read_any("optchain/step-000.mlir").decode())
            (seq / "bcandidate.mlir").write_text(
                STATE_AFTER_C_U.replace('"work.op"', '"edited.op"'))
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = optchain_verify.main(
                    [str(seq / "task.json"), "bench", "--from", "3",
                     "--candidate", str(seq / "bcandidate.mlir"),
                     "--stock", str(seq / "stock.mlir"), "--regimes", "8"])
            out = json.loads(buf.getvalue().strip().splitlines()[-1])
            self.assertEqual(rc, 0)
            self.assertTrue(out["ok"], out.get("error"))
            # both the candidate verdict and the baseline provenance follow the
            # hivmc reference: before the fix the candidate finish compared
            # against the fixture sha and bench aborted with "candidate compile
            # failed", and baseline_is_stock pointed at the wrong bytes
            self.assertEqual(out["baseline_sha256"], hivmc_sha)
            self.assertTrue(out["baseline_is_stock"])
            self.assertEqual(out["regimes"]["8"]["stock"]["median"], 10.0)
            self.assertEqual(out["regimes"]["8"]["cand"]["median"], 8.0)


class MismatchRegimeLocalReferenceTest(unittest.TestCase):
    """On a mismatch-regime work dir the LOCAL paths (store-derived) must gate
    against the prepare's hivmc reference too: the local finish closure, the
    sequence loop's feedback, optchain-validate and optchain-edit."""

    def _prepare_mismatch(self, root: Path) -> Path:
        fixture = root / "launch.py"
        fixture.write_text(FIXTURE)
        tools = opt_toolchain(root)
        hivmc = tools / "hivmc"
        hivmc.write_text(hivmc_script(mismatch=True))
        hivmc.chmod(0o755)
        work, status = run_prepare(root, fixture, tools)
        assert status == 0
        (work / "prepare" / "kernel.ttadapter.mlir").write_text(INPUT)
        shutil.copy2(work / "prepare" / "kernel.ttadapter.mlir",
                     work / "inputs" / "kernel.ttadapter.mlir")
        capture_file = root / "capture-output.txt"
        from test_optchain import CAPTURE_OUTPUT
        capture_file.write_text(CAPTURE_OUTPUT)
        os.environ["AOF_CAPTURE_OUTPUT"] = str(capture_file)
        self.addCleanup(os.environ.pop, "AOF_CAPTURE_OUTPUT", None)
        return work

    def test_local_paths_gate_on_hivmc_reference(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = self._prepare_mismatch(root)
            self.assertEqual(cli.main(["optchain-capture", str(work)]), 0)
            store = read_store(work)
            hivmc_sha = hashlib.sha256(b"@demoAOF-MISMATCH").hexdigest()
            stock_sha = hashlib.sha256(b"@demo").hexdigest()
            self.assertNotEqual(hivmc_sha, stock_sha)
            identity = store.read_any("prepare/hivmc-identity")
            self.assertEqual(identity["hivmc_stock_sha256"], hivmc_sha)
            # the store-derived verdict reference prefers the hivmc sha
            self.assertEqual(optchain_verify.verdict_reference_sha(store), hivmc_sha)
            self.assertEqual(cli._optchain_context(work, store)[4], hivmc_sha)
            runners = cli._optchain_runners(work, store, None, remote_python="python3",
                                            remote_src="~/aof/src")
            self.assertEqual(runners[3], hivmc_sha)
            # validate: the unedited input's hivmc object IS the hivmc
            # reference -> identity (was divergent against the fixture sha)
            self.assertEqual(cli.main(["optchain-validate", str(work)]), 0)
            verdict = store.read_any("optchain/step-000.validate")
            self.assertEqual(verdict["verdict"], "identity")
            self.assertEqual(verdict["sha256"], hivmc_sha)
            # the local sequence finish (the acceptance criterion) too
            calls = [_wc(INPUT.replace('"work.op"', '"marked.work.op"')), _finish(True)]
            cfg, chat = (patch.object(agent, "load_provider_config",
                                      return_value=dict(base_url="u", api_key="k")),
                         patch.object(agent.ChatClient, "chat",
                                      side_effect=_chat_seq([calls])))
            with cfg, chat:
                self.assertEqual(cli.main(["optchain-sequence", str(work),
                                           "--boundaries", "2"]), 0)
            final = store.read_any("optchain/final-verdict")
            self.assertEqual(final["verdict"], "identity")
            self.assertEqual(final["sha256"], hivmc_sha)


if __name__ == "__main__":
    unittest.main()


class OptchainStagePipelineTest(unittest.TestCase):
    def test_prepare_stage_finish_edit_accept(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = _prepare(root, stages="ttadapter,optchain")
            self.addCleanup(os.environ.pop, "AOF_CAPTURE_OUTPUT", None)
            store = read_store(work)
            self.assertEqual(store.read(1, "case")["stages"], ["ttadapter", "optchain"])
            self.assertEqual(store.read(1, "prepare/hivmc-identity")["status"], "ok")

            # finishing the ttadapter stage re-captures the chain
            self.assertEqual(cli.main(["stage", str(work), "--finish"]), 0)
            case = store.read(2, "case")
            self.assertEqual(case["stage"], "optchain")
            self.assertIn("stage/optchain-refresh", store.keys(2))
            self.assertEqual(len(store.read_any("optchain/chain")["steps"]), 3)

            # an optchain editing round: the agent edits the lineage base,
            # the finish verification gates it, accept promotes it
            calls = [_wc(INPUT.replace('"work.op"', '"marked.work.op"')), _finish(True)]
            cfg, chat = (patch.object(agent, "load_provider_config",
                                      return_value=dict(base_url="u", api_key="k")),
                         patch.object(agent.ChatClient, "chat",
                                      side_effect=_chat_seq([calls])))
            with cfg, chat:
                self.assertEqual(cli.main(["edit", str(work)]), 0)
            self.assertEqual(cli.main(["accept", str(work)]), 0)
            accept_rev = next(c.id for c in store.history() if c.label == "accept")
            info = store.read(accept_rev, "accept/info")
            self.assertEqual(info["stage"], "optchain")
            self.assertEqual(info["finish_verdict"]["verdict"], "identity")
            self.assertEqual(store.read_any("optchain/lineage.mlir"),
                             store.read_any("optchain/step-000.mlir").replace(b'"work.op"', b'"marked.work.op"'))
