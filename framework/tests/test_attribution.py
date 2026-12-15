import base64
import json
import re
import statistics
import unittest
from aof import attribution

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

    def test_unparsable_device_output_is_an_error(self):
        res = attribution.bench_nway(self.BENCH, self.VARIANTS, 2, {},
                                     self._runner("remote: boom\nno json here"))
        self.assertFalse(res["ok"])
        self.assertEqual(res["variants"], {})
        self.assertIn("error", res)
