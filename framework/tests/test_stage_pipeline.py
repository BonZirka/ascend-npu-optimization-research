import json
import shutil
import tempfile
import unittest
from pathlib import Path

from aof import cli
from aof.checkpoints import CheckpointStore
from hivm_fakes import HIVM_CONTENT, FIXTURE, make_toolchain, run_prepare, mocked_edit, read_store

TTADAPTER_CANDIDATE = "edited ttadapter module"
HIVM_CANDIDATE = "hivm.module_core_type = 0\n@demo\noptimized\n"


class StagePipelineTest(unittest.TestCase):
    def _work(self, root: Path) -> Path:
        fixture = root / "launch.py"
        fixture.write_text(FIXTURE)
        tools = make_toolchain(root)
        work, status = run_prepare(root, fixture, tools)
        self.assertEqual(status, 0)
        return work

    def _edit(self, work: Path, content: str):
        calls = [
            {"function": {"name": "write_file", "arguments": json.dumps(
                {"path": "candidate.mlir", "content": content})}},
            {"function": {"name": "finish", "arguments": json.dumps({"proposal": True})}},
        ]
        cfg, chat = mocked_edit(calls)
        with cfg, chat:
            self.assertEqual(cli.main(["edit", str(work)]), 0)

    def test_hivm_only_pipeline_never_touches_ttadapter(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            fixture = root / "launch.py"
            fixture.write_text(FIXTURE)
            tools = make_toolchain(root)
            work, status = run_prepare(root, fixture, tools, stages="hivm")
            self.assertEqual(status, 0)
            store = read_store(work)
            case = store.read(1, "case")
            self.assertEqual(case["stages"], ["hivm"])
            self.assertEqual(case["stage"], "hivm")
            self.assertEqual(store.read(1, "prepare/hivmc-identity")["status"], "ok")

            self._edit(work, HIVM_CANDIDATE)
            self.assertEqual(json.loads((work / "agent" / "agent-report.json").read_text())["stage"], "hivm")
            self.assertEqual((work / "inputs/kernel.ttadapter.mlir").read_bytes(), b"@demo")
            self.assertEqual(cli.main(["evaluate", str(work), "--candidate-from-agent"]), 0)
            self.assertEqual(store.read(3, "evaluate/candidate/result")["verdict"], "PASS")

    def test_full_pipeline_refresh_freeze_and_relocation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = self._work(root)
            store = read_store(work)
            case = store.read(1, "case")
            self.assertEqual(case["stages"], ["ttadapter", "hivm"])
            self.assertEqual(case["stage"], "ttadapter")
            self.assertEqual(store.read(1, "prepare/hivmc-identity")["status"], "ok")
            self.assertEqual(store.read(1, "inputs/module.hivm.opt.mlir"), HIVM_CONTENT)

            self._edit(work, TTADAPTER_CANDIDATE)

            self.assertEqual(cli.main(["stage", str(work), "--finish"]), 0)
            case = store.read(3, "case")
            self.assertEqual(case["stage"], "hivm")
            self.assertEqual(case["stage_done"], ["ttadapter"])
            self.assertIn("stage/hivm-refresh", store.keys(3))
            refresh = store.read(3, "stage/hivm-refresh")
            self.assertIn("agent candidate", refresh["provenance"])
            self.assertEqual([c.label for c in store.history()],
                             ["prepare", "edit", "stage/hivm"])

            self._edit(work, HIVM_CANDIDATE)
            self.assertEqual(
                json.loads((work / "agent" / "agent-report.json").read_text())["stage"], "hivm")

            self.assertEqual(cli.main(["evaluate", str(work), "--candidate-from-agent"]), 0)
            result = store.read(5, "evaluate/candidate/result")
            self.assertEqual(result["verdict"], "PASS")
            self.assertEqual(result["capture_command"], store.read_any("prepare/hivmc-command"))
            report = (work / "report-candidate.md").read_text()
            self.assertIn("stage: hivm", report)
            self.assertIn("hivm-identity: ok", report)
            self.assertIn("--enable-triton-kernel-compile=true", report)

            self.assertEqual(cli.main(["stage", str(work), "--finish"]), 0)
            self.assertIsNone(store.read(6, "case")["stage"])
            with self.assertRaises(SystemExit):
                cli.main(["edit", str(work)])
            with self.assertRaises(SystemExit):
                cli.main(["stage", str(work), "--finish"])

            archive = root / "hivm.aof"
            cli.main(["pack", str(work), str(archive)])
            moved = root / "elsewhere" / "work"
            moved.parent.mkdir()
            shutil.move(str(work), str(moved))
            restored = root / "restored"
            cli.main(["unpack", str(archive), str(restored)])
            self.assertIsNone(json.loads((restored / "case.json").read_text())["stage"])
            self.assertEqual(cli.main(["evaluate", str(restored), "--candidate-from-agent"]), 0)
            store2 = CheckpointStore(restored / "checkpoints.sqlite3")
            self.assertEqual(store2.read(7, "evaluate/candidate/result")["verdict"], "PASS")

    def test_finish_without_next_stage_reports_done(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = self._work(root)
            store = read_store(work)
            self.assertEqual(cli.main(["stage", str(work)]), 0)  # status only
            self.assertEqual(cli.main(["stage", str(work), "--finish"]), 0)
            case = store.read(2, "case")
            self.assertEqual(case["stage"], "hivm")
            self.assertEqual(case["stage_done"], ["ttadapter"])
            self.assertEqual(cli.main(["stage", str(work), "--finish"]), 0)
            self.assertIsNone(store.read(3, "case")["stage"])
            self.assertEqual(store.read(3, "case")["stage_done"], ["ttadapter", "hivm"])


if __name__ == "__main__":
    unittest.main()
