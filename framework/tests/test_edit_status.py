import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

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
