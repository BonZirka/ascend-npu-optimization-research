import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from aof import agent, cli, roundtrip
from aof.checkpoints import CheckpointStore


class EvaluationReportsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name).resolve()
        self.original = b"module { /* original */ }\n"
        self.edited = b"module { /* edited */ }\n"
        inputs = self.work / "inputs"
        inputs.mkdir()
        (inputs / "kernel.ttadapter.mlir").write_bytes(self.original)
        baseline = self.work / "run-baseline"
        baseline.mkdir()
        for filename, value in (("stdout.txt", "PASS"), ("stderr.txt", ""), ("exit.txt", "0")):
            (baseline / filename).write_text(value)
        case = dict(kernel_name="demo", user_file="fixture.py", capture_point="test", compiler_version="test")
        (self.work / "case.json").write_text(json.dumps(case))

        client = Mock(model="test")
        calls = [
            ("write_file", {"path": "candidate.mlir", "content": self.edited.decode()}),
            ("finish", {"proposal": True, "changed_operations": "test rewrite"}),
        ]
        client.chat.return_value = ({"tool_calls": [
            {"function": {"name": name, "arguments": json.dumps(args)}} for name, args in calls
        ]}, {})
        agent.run_edit_session(self.work, client, agent.Limits(), case)
        self.candidate = self.work / "agent" / "candidate.mlir"
        cache = self.work / "demo.npubin"
        cache.write_bytes(self.original)
        capture = SimpleNamespace(compiler_cmd=["compiler", "input", "-o", "output"], npubin=cache)
        self.enterContext(patch.object(roundtrip, "capture", return_value=capture))
        self.run_fixture = self.enterContext(
            patch.object(roundtrip, "run_user_file", side_effect=self.populate_cache)
        )
        self.enterContext(patch.object(cli, "toolchain_versions", return_value={}))
        self.compile = self.enterContext(patch.object(cli.subprocess, "run", side_effect=self.copy_ir))

    def populate_cache(self, fixture, work_dir, phase, *, runtime_dir, **kwargs):
        if phase.startswith("stock-"):
            binary = runtime_dir / "cache/key/demo.npubin"
            binary.parent.mkdir(parents=True)
            binary.write_bytes(self.original)
        return roundtrip.RunResult(0, "PASS", "", 0)

    @staticmethod
    def copy_ir(cmd, **kwargs):
        Path(cmd[cmd.index("-o") + 1]).write_bytes(Path(cmd[1]).read_bytes())
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    def evaluate(self, *args):
        return cli.main(["evaluate", str(self.work), *args])

    def test_candidate_then_baseline(self):
        self.assertEqual(self.evaluate("--candidate-from-agent"), 0)
        candidate_report = self.work / "report-candidate.md"
        report = candidate_report.read_text()
        compiled_candidate = Path(self.compile.call_args.args[0][1])
        self.assertIn(hashlib.sha256(self.edited).hexdigest(), report)
        self.assertIn("test rewrite", report)
        self.assertIn("+module { /* edited */ }", report)
        self.assertEqual(self.evaluate(), 0)
        baseline = (self.work / "report-baseline.md").read_text()
        self.assertIn(hashlib.sha256(self.original).hexdigest(), baseline)
        self.assertNotIn("test rewrite", baseline)
        self.assertNotIn("```diff", baseline)
        self.assertEqual(candidate_report.read_text(), report)
        self.assertEqual(compiled_candidate.read_bytes(), self.edited)
        self.assertEqual(Path(self.compile.call_args.args[0][1]).read_bytes(), self.original)
        store = CheckpointStore(self.work / "checkpoints.sqlite3")
        candidate, baseline_checkpoint = store.history()
        self.assertEqual(candidate.id, baseline_checkpoint.parent)
        self.assertEqual(store.read(candidate.id, "evaluate/candidate/input.mlir"), self.edited)
        self.assertEqual(store.read(baseline_checkpoint.id, "evaluate/baseline/report.md").decode(), baseline)

    def test_rejects_changed_candidate_before_compile(self):
        self.candidate.write_bytes(self.original)
        with self.assertRaisesRegex(SystemExit, "differs from the submitted IR hash"):
            self.evaluate("--candidate-from-agent")
        self.compile.assert_not_called()

    def test_refuses_injection_when_stock_run_creates_no_target_cache_slot(self):
        self.run_fixture.side_effect = None
        self.run_fixture.return_value = roundtrip.RunResult(0, "PASS", "", 0)
        self.assertEqual(self.evaluate("--candidate-from-agent"), 1)
        self.run_fixture.assert_called_once()
        self.assertEqual((self.work / "demo.npubin").read_bytes(), self.original)
        store = CheckpointStore(self.work / "checkpoints.sqlite3")
        result = store.read(1, "evaluate/candidate/result")
        self.assertIsNone(result["npubin_path"])
        self.assertIn("no cache entry", result["checks"]["reason"])

    def test_rejects_report_without_submitted_ir_hash(self):
        path = self.work / "agent" / "agent-report.json"
        summary = json.loads(path.read_text())
        del summary["candidate_sha256"]
        path.write_text(json.dumps(summary))
        with self.assertRaisesRegex(SystemExit, "lacks the submitted IR hash"):
            self.evaluate("--candidate-from-agent")
        self.compile.assert_not_called()

    def test_records_compile_failure_instead_of_rolling_back(self):
        def failing_compile(cmd, **kwargs):
            Path(cmd[cmd.index("-o") + 1]).write_bytes(Path(cmd[1]).read_bytes())
            return SimpleNamespace(returncode=1, stdout="", stderr="error: boom")
        self.compile.side_effect = failing_compile
        self.assertEqual(self.evaluate("--candidate-from-agent"), 1)
        store = CheckpointStore(self.work / "checkpoints.sqlite3")
        revision = store.history()[-1].id
        self.assertEqual(store.read(revision, "evaluate/candidate/result")["verdict"], "COMPILE_FAIL")
        self.assertIn("boom", store.read(revision, "evaluate/candidate/compile.stderr.txt").decode())
        report = (self.work / "report-candidate.md").read_text()
        self.assertIn("Compilation failed", report)

    def test_exit_zero_without_binary_is_compile_failure(self):
        self.compile.side_effect = None
        self.compile.return_value = SimpleNamespace(returncode=0, stdout="", stderr="")
        self.assertEqual(self.evaluate("--candidate-from-agent"), 1)
        self.run_fixture.assert_not_called()
        store = CheckpointStore(self.work / "checkpoints.sqlite3")
        result = store.read(1, "evaluate/candidate/result")
        self.assertEqual(result["verdict"], "COMPILE_FAIL")
        self.assertIn("no usable output", result["error"])
