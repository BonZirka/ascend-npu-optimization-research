import json
import os
import unittest
from pathlib import Path
from unittest.mock import patch

from hivm_fakes import HIVM_CONTENT, FIXTURE, make_toolchain, run_prepare, read_store


class HivmPrepareTest(unittest.TestCase):
    def setUp(self):
        self._tmp = __import__("tempfile").TemporaryDirectory()
        self.root = Path(self._tmp.name).resolve()
        self.addCleanup(self._tmp.cleanup)

    def _fixture(self) -> Path:
        fixture = self.root / "launch.py"
        fixture.write_text(FIXTURE)
        return fixture

    def test_prepare_captures_hivm_handoff(self):
        fixture = self._fixture()
        tools = make_toolchain(self.root)
        work, status = run_prepare(self.root, fixture, tools)
        self.assertEqual(status, 0)
        store = read_store(work)
        self.assertEqual(store.read(1, "prepare/hivmc-identity")["status"], "ok")
        self.assertEqual(store.read(1, "inputs/module.hivm.opt.mlir"), HIVM_CONTENT)
        hivmc_cmd = store.read(1, "prepare/hivmc-command")
        self.assertEqual(hivmc_cmd[0].rsplit("/", 1)[-1], "hivmc")
        self.assertIn("--enable-triton-kernel-compile=true", hivmc_cmd)
        self.assertTrue(any(a.startswith("--append-bisheng-options=") for a in hivmc_cmd))
        self.assertNotIn("--custom-aic-number=28", hivmc_cmd)
        case = store.read(1, "case")
        self.assertEqual(case["stages"], ["ttadapter", "hivm"])
        self.assertEqual(case["stage"], "ttadapter")
        self.assertEqual(case["stage_done"], [])
        self.assertIsNone(case.get("prepare_failed"))
        self.assertEqual((work / "inputs/module.hivm.opt.mlir").read_bytes(), HIVM_CONTENT)

    def test_scf_bearing_module_rejected(self):
        fixture = self._fixture()
        tools = make_toolchain(self.root)
        with patch.dict(os.environ, {"AOF_FAKE_MODULE": "hivm.module_core_type = 0\nscf.for %i = 1 to 10 {\n}\n"}):
            work, status = run_prepare(self.root, fixture, tools)
        self.assertEqual(status, 1)
        store = read_store(work)
        failed = store.read_any("prepare/hivm-capture-failed")
        self.assertIn("scf", failed["reason"])
        self.assertIn("scf", store.read_any("case")["prepare_failed"])
        with self.assertRaises(KeyError):
            store.read_any("prepare/hivmc-command")
        self.assertFalse((work / "inputs/module.hivm.opt.mlir").exists())

    def test_multiple_handoff_modules_rejected(self):
        fixture = self._fixture()
        tools = make_toolchain(self.root)
        work = self.root / "work"
        stale = work / "dump" / "STALEHASH" / "bishengir-old" / "module.hivm.opt.mlir"
        stale.parent.mkdir(parents=True)
        stale.write_bytes(HIVM_CONTENT)
        env = {"PATH": str(tools) + os.pathsep + os.environ["PATH"]}
        with patch.dict(os.environ, env):
            status = __import__("aof").cli.main(
                ["prepare", str(fixture), "--kernel", "demo", "--work-dir", str(work),
                 "--stages", "ttadapter,hivm", "--force"])
        self.assertEqual(status, 1)
        store = read_store(work)
        failed = store.read_any("prepare/hivm-capture-failed")
        self.assertIn("found 2", failed["reason"])
        self.assertIn("bishengir-old", failed["reason"])

    def test_identity_mismatch_aborts_and_flag_continues(self):
        fixture = self._fixture()
        tools = make_toolchain(self.root, hivmc_mismatch=True)
        work, status = run_prepare(self.root, fixture, tools)
        self.assertEqual(status, 1)
        store = read_store(work)
        failed = store.read_any("prepare/hivm-capture-failed")
        self.assertIn("!= stock npubin", failed["reason"])
        self.assertNotIn("prepare/hivmc-identity", store.keys(1))

        work2, status2 = run_prepare(self.root, fixture, tools,
                                     extra=("--allow-hivm-mismatch",), work_name="work2")
        self.assertEqual(status2, 0)
        identity = read_store(work2).read(1, "prepare/hivmc-identity")
        self.assertEqual(identity["status"], "mismatch")
        self.assertIn("log", identity)
        self.assertNotIn("prepare/hivm-capture-failed", read_store(work2).keys(1))

    def test_ttadapter_only_prepare_has_no_hivm_gate(self):
        fixture = self._fixture()
        tools = make_toolchain(self.root, hivmc_mismatch=True)
        work, status = run_prepare(self.root, fixture, tools, stages="ttadapter")
        self.assertEqual(status, 0)
        store = read_store(work)
        self.assertEqual(store.read(1, "case")["stage"], "ttadapter")
        with self.assertRaises(KeyError):
            store.read_any("prepare/hivmc-command")


if __name__ == "__main__":
    unittest.main()
