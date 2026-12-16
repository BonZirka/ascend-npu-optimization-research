import contextlib
import hashlib
import io
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from aof import roundtrip
from hivm_fakes import HIVM_CONTENT, FIXTURE, make_toolchain, run_prepare, read_store


class HivmPrepareTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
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
        identity = store.read(1, "prepare/hivmc-identity")
        self.assertEqual(identity["status"], "ok")
        self.assertEqual(identity["hivmc_stock_sha256"], identity["sha256"])
        self.assertEqual(identity["sha256"], hashlib.sha256(b"@demo").hexdigest())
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

    def test_identity_mismatch_warns_and_records_hivmc_reference(self):
        fixture = self._fixture()
        tools = make_toolchain(self.root, hivmc_mismatch=True)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            work, status = run_prepare(self.root, fixture, tools)
        self.assertEqual(status, 0)
        self.assertIn("back-end divergence", buf.getvalue())
        self.assertIn("proceeding with the hivmc sha as the regime's hivmc-stock reference",
                      buf.getvalue())
        store = read_store(work)
        self.assertNotIn("prepare/hivm-capture-failed", store.keys(1))
        self.assertIsNone(store.read_any("case").get("prepare_failed"))
        identity = store.read(1, "prepare/hivmc-identity")
        self.assertEqual(identity["status"], "mismatch")
        self.assertEqual(identity["sha256"], hashlib.sha256(b"@demo").hexdigest())
        self.assertEqual(identity["hivmc_stock_sha256"],
                         hashlib.sha256(b"@demoAOF-MISMATCH").hexdigest())
        self.assertNotEqual(identity["hivmc_stock_sha256"], identity["sha256"])
        self.assertIn("log", identity)

    def test_identity_compile_failure_aborts(self):
        fixture = self._fixture()
        tools = make_toolchain(self.root, hivmc_failure=True)
        work, status = run_prepare(self.root, fixture, tools)
        self.assertEqual(status, 1)
        store = read_store(work)
        failed = store.read_any("prepare/hivm-capture-failed")
        self.assertIn("hivmc identity gate failed", failed["reason"])
        self.assertIn("identity gate failed", store.read_any("case")["prepare_failed"])
        self.assertNotIn("prepare/hivmc-identity", store.keys(1))

    def test_ttadapter_only_prepare_has_no_hivm_gate(self):
        fixture = self._fixture()
        tools = make_toolchain(self.root, hivmc_mismatch=True)
        work, status = run_prepare(self.root, fixture, tools, stages="ttadapter")
        self.assertEqual(status, 0)
        store = read_store(work)
        self.assertEqual(store.read(1, "case")["stage"], "ttadapter")
        with self.assertRaises(KeyError):
            store.read_any("prepare/hivmc-command")


class HivmcIdentityCheckTest(unittest.TestCase):
    """Direct pins on hivmc_identity_check's (status, error, log, hivmc_sha256) shape."""

    def _check(self, emit: str) -> tuple:
        root = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, root, True)
        tools = root / "tools"
        tools.mkdir()
        hivmc = tools / "hivmc"
        hivmc.write_text(f"#!/usr/bin/env python3\nimport pathlib, sys\n"
                         f"out = pathlib.Path(sys.argv[sys.argv.index('-o') + 1])\n{emit}\n")
        hivmc.chmod(0o755)
        return roundtrip.hivmc_identity_check(
            [str(hivmc), "ignored.mlir", "-o", "out.o"], b"hivm.module_core_type = 0\n",
            hashlib.sha256(b"@demo").hexdigest(), root / "artifacts")

    def test_compile_ok_sha_match_returns_ok_with_identity_sha(self):
        status, error, _log, hivmc_sha = self._check("out.write_bytes(b'@demo')")
        self.assertEqual(status, "ok")
        self.assertIsNone(error)
        self.assertEqual(hivmc_sha, hashlib.sha256(b"@demo").hexdigest())

    def test_compile_ok_sha_mismatch_returns_mismatch_with_identity_sha(self):
        status, error, _log, hivmc_sha = self._check("out.write_bytes(b'@demo' + b'AOF-MISMATCH')")
        self.assertEqual(status, "mismatch")
        self.assertIn("!= stock npubin", error)
        self.assertEqual(hivmc_sha, hashlib.sha256(b"@demoAOF-MISMATCH").hexdigest())

    def test_compile_failure_returns_failed_without_identity_sha(self):
        status, error, _log, hivmc_sha = self._check("raise SystemExit(3)")
        self.assertEqual(status, "failed")
        self.assertIn("exit 3", error)
        self.assertIsNone(hivmc_sha)


if __name__ == "__main__":
    unittest.main()
