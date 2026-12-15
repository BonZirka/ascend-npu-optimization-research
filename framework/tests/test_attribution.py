import base64
import contextlib
import io
import json
import os
import re
import statistics
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from aof import agent, attribution, cli, optchain, optchain_verify, roundtrip
from hivm_fakes import read_store
from test_optchain import INPUT
from test_optchain_sequence import _chat_seq, _finish, _prepare, _wc, _with_fake_bench

class LineagePrefixTest(unittest.TestCase):
    def _chain(self):
        return {"steps": [{"index": i, "oracle_state": f"STATE{i}\n"} for i in range(5)],
                "snapshot_step": 4}

    def test_prefixes_stock_then_accepted(self):
        chain = self._chain()
        entries = [
            {"step": 1, "accepted": True, "mlir": "EDIT1\n"},
            {"step": 2, "accepted": False, "mlir": "BAD\n"},
            {"step": 3, "accepted": True, "mlir": "EDIT3\n"},
        ]
        ps = attribution.lineage_prefixes(chain, entries)
        self.assertEqual([p["label"] for p in ps], ["stock", "e1", "e2"])
        self.assertEqual(ps[0]["state"], "STATE0\n")
        self.assertEqual(ps[1]["state"], "EDIT1\n")
        self.assertEqual(ps[1]["advance_from"], 1)
        self.assertEqual(ps[2]["advance_from"], 3)

    def test_last_boundary_needs_no_advance(self):
        chain = self._chain()
        entries = [{"step": 4, "accepted": True, "mlir": "FINAL\n"}]
        ps = attribution.lineage_prefixes(chain, entries)
        self.assertIsNone(ps[1]["advance_from"])

    def test_boundary_follows_snapshot_step(self):
        # real chains are 1-based: the hivmc entry is chain["snapshot_step"],
        # not len(steps) - 1
        chain = {"steps": [{"index": i, "oracle_state": f"S{i}\n"} for i in range(1, 4)],
                 "snapshot_step": 3}
        ps = attribution.lineage_prefixes(
            chain, [{"step": 2, "accepted": True, "mlir": "EDIT\n"}])
        self.assertEqual(ps[1]["advance_from"], 2)

    def test_no_accepted_edits_is_stock_only(self):
        ps = attribution.lineage_prefixes(self._chain(), [{"step": 2, "accepted": False, "mlir": "X\n"}])
        self.assertEqual(len(ps), 1)


class BenchNwayTest(unittest.TestCase):
    BENCH = {"fixture": "~/oc-tmp/attribute/fixture.py", "kernel": "demo"}
    VARIANTS = [("stock", b"STOCK-NPUBIN"), ("e1", b"EDIT1-NPUBIN"), ("e2", b"EDIT2-NPUBIN")]

    @staticmethod
    def _runner(line):
        calls = []

        def runner(script):
            calls.append(script)
            return line

        runner.calls = calls
        return runner

    @staticmethod
    def _payload_of(script):
        match = re.search(r'b64decode\("([^"]+)"\)', script)
        return json.loads(base64.b64decode(match.group(1)).decode())

    def test_medians_from_scripted_device(self):
        rounds = 2
        scripted = {"stock": [17.0, 17.2], "e1": [16.5, 16.7], "e2": [15.9, 16.1]}
        line = json.dumps({"ok": True, "rounds": rounds,
                           "variants": {label: {"validation": "PASS", "all": xs}
                                        for label, xs in scripted.items()}})
        runner = self._runner(line)
        res = attribution.bench_nway(self.BENCH, self.VARIANTS, rounds,
                                     {"AOF_M": "32"}, runner)
        self.assertTrue(res["ok"])
        self.assertEqual(res["rounds"], rounds)
        for label, xs in scripted.items():
            row = res["variants"][label]
            self.assertEqual(row["validation"], "PASS")
            self.assertEqual(row["all"], xs)
            self.assertAlmostEqual(row["median"], statistics.median(xs))
            self.assertAlmostEqual(row["min"], min(xs))
            self.assertAlmostEqual(row["max"], max(xs))

    def test_script_carries_the_pinned_payload(self):
        runner = self._runner(json.dumps({"ok": True, "rounds": 2, "variants": {
            label: {"validation": "PASS", "all": [1.0, 1.1]}
            for label, _ in self.VARIANTS}}))
        attribution.bench_nway(self.BENCH, self.VARIANTS, 2, {"AOF_M": "32"}, runner)
        self.assertEqual(len(runner.calls), 1)
        script = runner.calls[0]
        self.assertIn('TRITON_ALWAYS_COMPILE"] = "0"', script)
        payload = self._payload_of(script)
        self.assertEqual(payload["cache_dir"], "~/oc-tmp/attribute/cache")
        self.assertEqual(payload["npubin"], "demo")
        self.assertEqual(payload["fixture"], "~/oc-tmp/attribute/fixture.py")
        self.assertEqual(payload["aof_m"], {"AOF_M": "32"})
        self.assertEqual(payload["rounds"], 2)
        self.assertEqual({label: base64.b64decode(b64)
                          for label, b64 in payload["variants"].items()},
                         dict(self.VARIANTS))

    def test_device_script_expands_env_fixture_paths(self):
        # cli.py stages the bench fixture/cache under $HOME/aof-sequence/<work>
        # on the host; the device script must expand both ~ and $VAR or the
        # warm run gets a nonexistent relative path.  The embedded script runs
        # locally here with faked roundtrip runs, so the recorded fixture path
        # shows exactly what the device would consume.
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp).resolve()
            work = home / "aof-sequence" / "w1"
            work.mkdir(parents=True)
            (work / "fixture.py").write_text("pass\n")
            npubin = home / "npubin" / "demo.npubin"
            npubin.parent.mkdir(parents=True)
            npubin.write_bytes(b"STOCK-NPUBIN")
            bench = {"fixture": "$HOME/aof-sequence/w1/fixture.py",
                     "kernel": "demo",
                     "cache_dir": "$HOME/aof-sequence/w1/cache"}
            calls = []

            def fake_run(fixture, work_dir, phase, timeout_s=1800, *,
                         fixture_env=None, runtime_dir=None, **kw):
                calls.append({"fixture": Path(fixture), "phase": phase,
                              "runtime_dir": None if runtime_dir is None
                              else Path(runtime_dir)})
                return roundtrip.RunResult(0, "VALIDATION: PASS\n"
                                              "AOF_BENCH: 10.0 ms/iter", "", 0.0)

            def local_runner(script):
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    try:
                        exec(compile(script, "<bench-nway-device>", "exec"), {})
                    except SystemExit:
                        pass
                return buf.getvalue()

            with patch.dict(os.environ, {"HOME": str(home)}), \
                 patch.object(roundtrip, "run_user_file", side_effect=fake_run), \
                 patch.object(roundtrip, "find_npubin", side_effect=[None, npubin]):
                res = attribution.bench_nway(
                    bench, [("stock", b"STOCK-NPUBIN"), ("e1", b"EDIT-NPUBIN")],
                    1, {"AOF_M": "32"}, local_runner)
            self.assertTrue(res["ok"], res.get("error"))
            self.assertEqual(res["rounds"], 1)
            self.assertEqual({label: res["variants"][label]["median"]
                              for label in ("stock", "e1")},
                             {"stock": 10.0, "e1": 10.0})
            expanded = work / "fixture.py"
            self.assertEqual([c["fixture"] for c in calls], [expanded] * 5)
            # cache_dir expanded too: the runs target cache_dir.parent
            self.assertEqual([c["runtime_dir"] for c in calls], [work] * 5)
            self.assertEqual(len(calls), 5)  # warm + 2 validations + 1 round x 2
            self.assertTrue(calls[0]["phase"].endswith("-warm"))
            self.assertEqual([c["phase"].rsplit("-", 1)[1] for c in calls[1:3]],
                             ["stock", "e1"])

    def test_validation_failure_aborts_before_rounds(self):
        line = json.dumps({"ok": False,
                           "error": "validation failed: e2: exit 1: VALIDATION: FAIL",
                           "variants": {"stock": {"validation": "PASS"},
                                        "e1": {"validation": "PASS"},
                                        "e2": {"validation": "exit 1: VALIDATION: FAIL"}}})
        res = attribution.bench_nway(self.BENCH, self.VARIANTS, 2, {}, self._runner(line))
        self.assertFalse(res["ok"])
        self.assertIn("e2", res["error"])
        self.assertEqual(res["variants"]["e2"]["validation"], "exit 1: VALIDATION: FAIL")
        for label in ("stock", "e1", "e2"):
            self.assertNotIn("median", res["variants"][label])
            self.assertNotIn("all", res["variants"][label])

    def test_ok_device_with_failed_validation_is_rejected(self):
        line = json.dumps({"ok": True, "rounds": 2, "variants": {
            "stock": {"validation": "PASS", "all": [1.0, 1.1]},
            "e1": {"validation": "VALIDATION: FAIL", "all": [2.0, 2.2]}}})
        res = attribution.bench_nway(self.BENCH, self.VARIANTS[:2], 2, {}, self._runner(line))
        self.assertFalse(res["ok"])
        self.assertEqual(res["variants"]["e1"]["validation"], "VALIDATION: FAIL")
        for label in ("stock", "e1"):
            self.assertNotIn("median", res["variants"][label])

    def test_cache_dir_must_be_named_cache(self):
        # the device swap seeds cache_dir.parent/cache (run_user_file pins
        # TRITON_CACHE_DIR to <runtime>/cache); a differently named pre-seeded
        # dir would make the swap a silent no-op
        bench = {**self.BENCH, "cache_dir": "~/oc-tmp/attribute/work1"}
        with self.assertRaises(ValueError) as ctx:
            attribution.bench_nway(bench, self.VARIANTS, 2, {}, self._runner("{}"))
        self.assertIn("cache", str(ctx.exception))

    def test_unparsable_device_output_is_an_error(self):
        res = attribution.bench_nway(self.BENCH, self.VARIANTS, 2, {},
                                     self._runner("remote: boom\nno json here"))
        self.assertFalse(res["ok"])
        self.assertEqual(res["variants"], {})
        self.assertIn("error", res)


class OptchainVerifyBenchFixtureExpandTest(unittest.TestCase):
    """The sequence bench's device runner consumes the staged bench config the
    same way the N-way payload does: the $HOME-prefixed fixture path from
    cli.py's --host staging must be expanded before the warm run."""

    def test_bench_fixture_env_path_is_expanded(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp).resolve()
            seq = home / "aof-sequence" / "w1"
            seq.mkdir(parents=True)
            (seq / "fixture.py").write_text("pass\n")
            (seq / "cand.mlir").write_text("CAND\n")
            (seq / "stock.mlir").write_text("STOCK\n")
            npubin = home / "npubin-demo.npubin"
            npubin.write_bytes(b"STOCK-NPUBIN")
            task = {"steps": [{"index": i} for i in range(4)],
                    "module_attrs": None,
                    "opt": str(seq / "bishengir-opt"),
                    "hivmc_cmd": ["hivmc", "in", "-o", "out.o"],
                    "stock_sha256": "22" * 32,
                    "bench": {"fixture": "$HOME/aof-sequence/w1/fixture.py",
                              "kernel": "demo"}}
            (seq / "task.json").write_text(json.dumps(task))
            calls = []

            def fake_run(fixture, work_dir, phase, timeout_s=1800, *,
                         fixture_env=None, runtime_dir=None, **kw):
                calls.append({"fixture": Path(fixture), "phase": phase,
                              "runtime_dir": None if runtime_dir is None
                              else Path(runtime_dir)})
                return roundtrip.RunResult(0, "AOF_BENCH: 5.0 ms/iter", "", 0.0)

            def fake_finish(steps, candidate, frm, attrs, opt_bin, hivmc, stock_sha,
                            build_dir, target=None):
                build_dir = Path(build_dir)
                build_dir.mkdir(parents=True, exist_ok=True)
                (build_dir / "finish.o").write_bytes(b"CAND-OBJ")
                return {"verdict": "identity", "sha256": "11" * 32}

            def fake_advance(steps, state, lo, hi, opt_bin, build_dir, target,
                             reanchor=True):
                Path(build_dir).mkdir(parents=True, exist_ok=True)
                return ("STOCK\n", None)

            def fake_hivmc(cmd, snap, out, timeout):
                Path(out).write_bytes(b"STOCK-OBJ")
                return {"verdict": "ok", "sha256": "22" * 32}

            buf = io.StringIO()
            with patch.dict(os.environ, {"HOME": str(home)}), \
                 patch.object(optchain, "finish_chain", side_effect=fake_finish), \
                 patch.object(optchain, "advance_chain", side_effect=fake_advance), \
                 patch.object(optchain, "_hivmc_compile", side_effect=fake_hivmc), \
                 patch.object(roundtrip, "run_user_file", side_effect=fake_run), \
                 patch.object(roundtrip, "find_npubin", side_effect=[None, npubin]), \
                 contextlib.redirect_stdout(buf):
                rc = optchain_verify.main(
                    [str(seq / "task.json"), "bench", "--from", "3",
                     "--candidate", str(seq / "cand.mlir"),
                     "--stock", str(seq / "stock.mlir"),
                     "--regimes", "8", "--rounds", "1"])
            out = json.loads(buf.getvalue().strip().splitlines()[-1])
            self.assertEqual(rc, 0)
            self.assertTrue(out["ok"], out.get("error"))
            self.assertTrue(out["baseline_is_stock"])
            expanded = seq / "fixture.py"
            self.assertEqual([c["fixture"] for c in calls], [expanded] * 3)
            self.assertTrue(calls[0]["phase"].endswith("warm-n8"))
            self.assertEqual([c["runtime_dir"] for c in calls],
                             [seq / "bench-runs" / "n8"] * 3)
            self.assertEqual(out["regimes"]["8"]["stock"]["all"], [5.0])


class OptchainAttributeTest(unittest.TestCase):
    """The optchain-attribute command over the fake chain: two accepted edits
    become prefix rows stock/e1/e2 with scripted finish shas and a scripted
    N-way bench."""

    def _prepared_with_two_edits(self, root: Path):
        work = _prepare(root)
        self.assertEqual(cli.main(["optchain-capture", str(work)]), 0)
        calls2 = [_wc(INPUT.replace('"work.op"', '"marked.work.op"')), _finish(True)]
        calls3 = [_wc(INPUT.replace('    "useless.op"() : () -> ()\n', '')), _finish(True)]
        cfg, chat = (patch.object(agent, "load_provider_config",
                                  return_value=dict(base_url="u", api_key="k")),
                     patch.object(agent.ChatClient, "chat",
                                  side_effect=_chat_seq([calls2, calls3])))
        with cfg, chat:
            self.assertEqual(cli.main(["optchain-sequence", str(work),
                                       "--boundaries", "2,3"]), 0)
        return work

    def test_attribute_report_and_table(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = self._prepared_with_two_edits(root)
            store = read_store(work)
            shas = ["11" * 32, "22" * 32, "33" * 32]
            scripted = json.dumps({"ok": True, "rounds": 2, "variants": {
                "stock": {"validation": "PASS", "all": [17.0, 17.2]},
                "e1": {"validation": "PASS", "all": [16.5, 16.7]},
                "e2": {"validation": "PASS", "all": [15.9, 16.1]}}})
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                with _with_fake_bench({}, finish_shas=shas,
                                      nway=scripted) as (scripts, finishes):
                    rc = cli.main(["optchain-attribute", str(work), "--rounds", "2"])
            self.assertEqual(rc, 0)
            out = buf.getvalue()
            for label in ("stock", "e1", "e2"):
                self.assertIn(label, out)
            self.assertIn(shas[0][:16], out)
            report = store.read_any("optchain/attribute.json")
            self.assertEqual(report["rounds"], 2)
            self.assertEqual(report["aof_m"], 32)
            self.assertIn("created", report)
            rows = report["prefixes"]
            self.assertEqual([r["label"] for r in rows], ["stock", "e1", "e2"])
            medians = {"stock": 17.1, "e1": 16.6, "e2": 16.0}
            samples = {"stock": [17.0, 17.2], "e1": [16.5, 16.7], "e2": [15.9, 16.1]}
            for row, sha in zip(rows, shas):
                self.assertEqual(row["object_sha256"], sha)
                self.assertEqual(row["samples"], samples[row["label"]])
                self.assertAlmostEqual(row["median"], medians[row["label"]])
                self.assertAlmostEqual(row["delta_vs_stock"],
                                       medians[row["label"]] - medians["stock"])
                self.assertAlmostEqual(row["ratio"],
                                       medians[row["label"]] / medians["stock"])
            # the N-way bench payload carried the prefix objects and the regime
            self.assertEqual(len(scripts), 1)
            payload = BenchNwayTest._payload_of(scripts[0])
            self.assertEqual(payload["npubin"], "demo")
            self.assertEqual(payload["rounds"], 2)
            self.assertEqual(payload["aof_m"], {"AOF_M": "32"})
            self.assertEqual({label: base64.b64decode(b64).decode()
                              for label, b64 in payload["variants"].items()},
                             dict(zip(("stock", "e1", "e2"), shas)))
            # every prefix finished from the hivmc entry (the snapshot step);
            # stock was advanced with oracle re-anchoring, e1 was advanced with
            # the edit kept (pass-c applied, no re-anchor), e2 sat at the
            # boundary and needed no advance
            chain = store.read_any("optchain/chain")
            s002 = store.read_any("optchain/sequence/s002.mlir").decode()
            s003 = store.read_any("optchain/sequence/s003.mlir").decode()
            self.assertEqual([step for step, _ in finishes], [3, 3, 3])
            self.assertEqual(finishes[0][1], chain["steps"][-1]["oracle_state"])
            self.assertEqual(finishes[1][1], s002.replace(
                "module attributes {hivm.module_core_type = 0}",
                "module attributes {hivm.module_core_type = 0, final = true}"))
            self.assertEqual(finishes[2][1], s003)

    def test_zero_accepted_edits_is_stock_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = _prepare(root)
            self.assertEqual(cli.main(["optchain-capture", str(work)]), 0)
            calls = [_finish(False)]
            cfg, chat = (patch.object(agent, "load_provider_config",
                                      return_value=dict(base_url="u", api_key="k")),
                         patch.object(agent.ChatClient, "chat",
                                      side_effect=_chat_seq([calls])))
            with cfg, chat:
                self.assertEqual(cli.main(["optchain-sequence", str(work),
                                           "--boundaries", "2"]), 0)
            scripted = json.dumps({"ok": True, "rounds": 1, "variants": {
                "stock": {"validation": "PASS", "all": [9.0]}}})
            with _with_fake_bench({}, finish_shas=["44" * 32],
                                  nway=scripted) as (scripts, _finishes):
                self.assertEqual(cli.main(["optchain-attribute", str(work),
                                           "--rounds", "1"]), 0)
            report = read_store(work).read_any("optchain/attribute.json")
            self.assertEqual([r["label"] for r in report["prefixes"]], ["stock"])
            self.assertEqual(report["prefixes"][0]["delta_vs_stock"], 0.0)
            self.assertAlmostEqual(report["prefixes"][0]["ratio"], 1.0)
            payload = BenchNwayTest._payload_of(scripts[0])
            self.assertEqual(list(payload["variants"]), ["stock"])
