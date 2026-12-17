import tempfile
import unittest
from pathlib import Path

from aof.device_bench import swap_bench, validation_outcome


class FakeRun:
    """Scripted fixture runs: validation prints, benches time per (label, round)."""

    def __init__(self, timings, validation="VALIDATION: PASS", exit=0):
        self.timings = timings          # {(label, round): ms}
        self.validation = validation
        self.exit = exit
        self.calls = []
        self.npubin_now = None

    def __call__(self, env, phase="run"):
        self.calls.append((phase, dict(env), self.npubin_now))
        if phase.startswith("val-"):
            return FakeResult(f"{self.validation}\n", self.exit)
        round_no, label = phase[2:].split("-", 1)
        return FakeResult(f"AOF_BENCH: {self.timings[(label, int(round_no[1:]))]} ms/iter\n",
                          self.exit)


class FakeResult:
    def __init__(self, stdout, returncode):
        self.stdout = stdout
        self.returncode = returncode
        self.stderr = ""


class SwapBenchTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.npubin = Path(tmp.name) / "k.npubin"
        self.npubin.write_bytes(b"stock")
        self.stock = b"stock"

    def _run(self, fake, rounds=2, validate=True):
        variants = {"stock": b"stock", "cand": b"cand"}
        return swap_bench(self.npubin, self.stock, fake, variants, rounds,
                          {"AOF_M": "8"}, validate=validate)

    def test_interleaved_rounds_and_medians(self):
        fake = FakeRun({("stock", 0): 10.0, ("cand", 0): 9.0,
                        ("stock", 1): 12.0, ("cand", 1): 11.0})
        fake.npubin_now = None
        seen = []
        real_call = fake.__call__
        def tracking(env, phase="run"):
            seen.append(fake.npubin_now)
            return real_call(env, phase)
        out = swap_bench(self.npubin, self.stock, tracking,
                         {"stock": b"stock", "cand": b"cand"}, 2, {"AOF_M": "8"})
        self.assertTrue(out["ok"])
        self.assertEqual(out["variants"]["stock"]["median"], 11.0)
        self.assertEqual(out["variants"]["cand"]["median"], 10.0)
        # interleaved: val-stock, val-cand, b r0 stock, b r0 cand, b r1 stock, b r1 cand
        self.assertEqual([c[0] for c in fake.calls],
                         ["val-stock", "val-cand", "b-r0-stock", "b-r0-cand",
                          "b-r1-stock", "b-r1-cand"])

    def test_validation_gate_aborts_before_timing(self):
        fake = FakeRun({}, validation="FAIL")
        out = self._run(fake)
        self.assertFalse(out["ok"])
        self.assertIn("validation failed", out["error"])
        self.assertEqual([c[0] for c in fake.calls], ["val-stock", "val-cand"])
        self.assertEqual(self.npubin.read_bytes(), self.stock)

    def test_parse_failure_aborts_and_restores(self):
        class NoBench(FakeResult):
            pass
        fake = FakeRun({("stock", 0): 10.0, ("cand", 0): 9.0, ("stock", 1): 11.0})
        original = fake.__call__
        def broken(env, phase="run"):
            if phase.startswith("b-r1-cand"):
                return FakeResult("garbage\n", 0)
            return original(env, phase)
        out = swap_bench(self.npubin, self.stock, broken,
                         {"stock": b"stock", "cand": b"cand"}, 2, {})
        self.assertFalse(out["ok"])
        self.assertIn("bench parse failed", out["error"])
        self.assertEqual(self.npubin.read_bytes(), self.stock)

    def test_validate_false_skips_the_phase(self):
        fake = FakeRun({("stock", 0): 10.0, ("cand", 0): 9.0, ("stock", 1): 11.0})
        out = swap_bench(self.npubin, self.stock, fake,
                         {"stock": b"stock", "cand": b"cand"}, 1, {}, validate=False)
        self.assertTrue(out["ok"])
        self.assertEqual([c[0] for c in fake.calls], ["b-r0-stock", "b-r0-cand"])

    def test_validation_outcome_shapes(self):
        self.assertEqual(validation_outcome(FakeResult("VALIDATION: PASS\n", 0)), (True, "PASS"))
        ok, detail = validation_outcome(FakeResult("", 3))
        self.assertFalse(ok)
        self.assertIn("exit 3", detail)
