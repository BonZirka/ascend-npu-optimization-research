import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from aof import agent, cli
from aof.checkpoints import CheckpointStore


class EditStatusTest(unittest.TestCase):
    def test_cli_exit_and_saved_outcome(self):
        write = ("write_file", {"path": "candidate.mlir", "content": "edited module"})
        submit = ("finish", {"proposal": True})
        decline = ("finish", {"proposal": False, "reason": "no useful edit"})
        cases = [
            ("submission", [write, submit], 0, True, None),
            ("no proposal", [decline], 0, False, None),
            ("claimed edit", [submit], 1, False, "unchanged"),
            ("unsubmitted edit", [write, decline], 1, False, "was changed"),
            ("invalid submission", [("finish", {"proposal": "false"})], 1, False, "boolean"),
            ("provider timeout", TimeoutError("provider timed out"), 1, False, "timed out"),
        ]
        for name, calls, status, candidate, diagnostic in cases:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                work = Path(tmp)
                (work / "inputs").mkdir()
                (work / "inputs/kernel.ttadapter.mlir").write_text("original module")
                (work / "case.json").write_text(json.dumps(dict(compiler_version="test", capture_point="test")))
                config = work / "config.json"
                config.write_text(json.dumps({"provider": {"test": {"options": {"baseURL": "http://unused"}}}}))
                with patch.object(agent.ChatClient, "chat") as chat:
                    if isinstance(calls, Exception):
                        chat.side_effect = calls
                    else:
                        chat.return_value = ({"tool_calls": [
                            {"function": {"name": tool, "arguments": json.dumps(args)}} for tool, args in calls
                        ]}, {})
                    self.assertEqual(cli.main(["edit", tmp, "--opencode-config", str(config), "--provider", "test"]), status)
                report = json.loads((work / "agent/agent-report.json").read_text())
                store = CheckpointStore(work / "checkpoints.sqlite3")
                checkpoint, = store.history()
                self.assertEqual(json.loads(store.read(checkpoint.id, "agent/agent-report.json")), report)
                self.assertEqual(report["has_candidate"], candidate)
                if diagnostic:
                    self.assertIn(diagnostic, report["failure"] or " ".join(report["inconsistencies"]))

    def test_compile_feedback_repairs_candidate(self):
        import json as jsonlib
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            case = dict(kernel_name="demo", user_file="fixture.py", capture_point="test", compiler_version="test")
            (work / "case.json").write_text(jsonlib.dumps(case))
            inputs = work / "inputs"
            inputs.mkdir()
            (inputs / "kernel.ttadapter.mlir").write_text("module { original }")
            calls = iter([
                [{"function": {"name": "write_file", "arguments": jsonlib.dumps(
                    {"path": "candidate.mlir", "content": "module { broken })"})}},
                 {"function": {"name": "finish", "arguments": jsonlib.dumps({"proposal": True})}}],
                [{"function": {"name": "write_file", "arguments": jsonlib.dumps(
                    {"path": "candidate.mlir", "content": "module { fixed }"})}},
                 {"function": {"name": "finish", "arguments": jsonlib.dumps(
                    {"proposal": True, "changed_operations": "repaired"})}}],
            ])
            checks = iter([(False, "error: expected '{'"), (True, "")])
            client = Mock(model="test")
            client.chat.side_effect = [
                ({"tool_calls": next(calls)}, {"prompt_tokens": 1, "completion_tokens": 2}),
                ({"tool_calls": next(calls)}, {"prompt_tokens": 3, "completion_tokens": 4}),
            ]
            record = agent.run_edit_session(
                work, client, agent.Limits(max_turns=4), case,
                compile_check=lambda path: next(checks),
            )
            self.assertEqual(record.compile_attempts, [{"ok": False, "error": "error: expected '{'"},
                                                       {"ok": True, "error": ""}])
            self.assertEqual(record.turns_used, 2)
            self.assertTrue((work / "agent" / "candidate.mlir").read_text() == "module { fixed }")
            summary = jsonlib.loads((work / "agent" / "agent-report.json").read_text())
            self.assertTrue(summary["has_candidate"])
            self.assertIn("compile_feedback", (work / "agent" / "transcript.jsonl").read_text())

    def test_failed_compile_round_exhaustion_marks_failure(self):
        import json as jsonlib
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            case = dict(kernel_name="demo", user_file="fixture.py", capture_point="test", compiler_version="test")
            (work / "case.json").write_text(jsonlib.dumps(case))
            inputs = work / "inputs"
            inputs.mkdir()
            (inputs / "kernel.ttadapter.mlir").write_text("module { original }")
            call = [{"function": {"name": "finish", "arguments": jsonlib.dumps({"proposal": True})}}]
            client = Mock(model="test")
            client.chat.side_effect = [({"tool_calls": call}, {})] * 3
            record = agent.run_edit_session(
                work, client, agent.Limits(max_turns=4, max_compile_rounds=2), case,
                compile_check=lambda path: (False, "boom"),
            )
            self.assertEqual(len(record.compile_attempts), 2)
            self.assertIn("compile rounds budget", record.failure)
            summary = jsonlib.loads((work / "agent" / "agent-report.json").read_text())
            self.assertFalse(summary["has_candidate"])
