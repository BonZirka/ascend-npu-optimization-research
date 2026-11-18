import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from aof import agent, cli
from aof.checkpoints import CheckpointStore


class ArchiveTest(unittest.TestCase):
    def test_continue_profiling_history_after_transfer(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            work, restored = root / "profile", root / "continued"
            work.mkdir()
            trace = work / "trace.bin"
            trace.write_bytes(b"\xff\x00profile")
            store = CheckpointStore(work / "checkpoints.sqlite3")
            with store.transaction("profile") as first:
                first.put("samples", [{"unit": "cycles", "values": [25, 30]}, None])
                first.file("binary trace", trace)
            portable = root / "profile.aof"
            cli.main(["pack", str(work), str(portable)])
            with ZipFile(portable) as contents:
                self.assertEqual(set(contents.namelist()), {"manifest.json", "checkpoints.sqlite3"})
                self.assertIsNone(json.loads(contents.read("manifest.json"))["runtime"])
            shutil.rmtree(work)
            cli.main(["unpack", str(portable), str(restored)])
            continued = CheckpointStore(restored / "checkpoints.sqlite3")
            self.assertEqual(continued.history(), [first.checkpoint])
            self.assertEqual(continued.read(first.checkpoint.id, "samples")[0]["values"], [25, 30])
            with continued.transaction("analyze") as second:
                second.put("median", 27.5)
            self.assertEqual(second.checkpoint.parent, first.checkpoint.id)
            self.assertEqual(continued.read(second.checkpoint.id, "binary trace"), b"\xff\x00profile")
            self.assertEqual(continued.read(second.checkpoint.id, "median"), 27.5)
            self.assertNotIn("median", continued.keys(first.checkpoint.id))

    def test_prepare_transfer_edit_transfer_and_execute(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            tools = root / "tools"
            tools.mkdir()
            compiler = tools / "bishengir-compile"
            compiler.write_text("""#!/usr/bin/env python3
import pathlib, sys
if sys.argv[1] == '--version': print('stand-in compiler')
else: pathlib.Path(sys.argv[sys.argv.index('-o')+1]).write_bytes(pathlib.Path(sys.argv[1]).read_bytes())
""")
            compiler.chmod(0o755)
            fixtures = root / "fixtures"
            fixtures.mkdir()
            (fixtures / "helper.py").write_text("EXPECTED = b'@demo'\n")
            fixture = fixtures / "launch.py"
            fixture.write_text("""import os, json, shutil
from pathlib import Path
from helper import EXPECTED
assert os.environ['AOF_N'] == '4080'
key = 'aaa-local' if Path('continuation.json').is_file() else 'key'
slot = Path(os.environ['TRITON_CACHE_DIR']) / key / 'demo.npubin'
group = slot.with_name('__grp__demo.json')
if not slot.is_file():
    ir = Path(os.environ['TRITON_DUMP_DIR']) / key / 'kernel.ttadapter.mlir'
    ir.parent.mkdir(parents=True)
    ir.write_bytes(EXPECTED)
    slot.parent.mkdir(parents=True)
    slot.write_bytes(EXPECTED)
    group.write_text(json.dumps({'child_paths': {'demo': str(slot)}}))
    print('Dumping intermediate results to', ir.parent)
    print('[DEBUG] cmd_list:', shutil.which('bishengir-compile'), ir, '-o', ir.with_suffix('.o'))
assert Path(json.loads(group.read_text())['child_paths']['demo']) == slot
assert EXPECTED in slot.read_bytes()
print('ran:', slot.read_bytes().decode())
""")
            original, editor, npu = (root / n for n in ("original", "editor", "npu"))
            first, second = root / "prepared.aof", root / "edited.aof"
            env = {"PATH": str(tools) + os.pathsep + os.environ["PATH"]}
            with patch.dict(os.environ, env):
                self.assertEqual(cli.main(["prepare", str(fixture), "--kernel", "demo", "--work-dir", str(original),
                                           "--fixture-env", "AOF_N=4080"]), 0)
                moved = root / "elsewhere" / original.name
                moved.parent.mkdir()
                shutil.move(str(original), str(moved))
                original = moved
                cli.main(["pack", str(original), str(first), "--fixture-root", str(fixtures)])
                shutil.rmtree(original)
                shutil.rmtree(fixtures)
                cli.main(["unpack", str(first), str(editor)])
                calls = [{"function": {"name": name, "arguments": json.dumps(args)}} for name, args in [
                    ("write_file", {"path": "candidate.mlir", "content": "@demo optimized"}),
                    ("finish", {"proposal": True})]]
                with patch.object(agent, "load_provider_config", return_value=dict(base_url="unused", api_key="unused")), \
                     patch.object(agent.ChatClient, "chat", return_value=({"tool_calls": calls}, {})):
                    self.assertEqual(cli.main(["edit", str(editor)]), 0)
                cli.main(["pack", str(editor), str(second)])
                shutil.rmtree(editor)
                npu.mkdir()
                cli.main(["unpack", str(second), str(npu)])
                self.assertEqual(cli.main(["evaluate", str(npu), "--candidate-from-agent"]), 0)
                store = CheckpointStore(npu / "checkpoints.sqlite3")
                self.assertEqual([c.label for c in store.history()],
                                 ["prepare", "edit", "evaluate/candidate"])
                self.assertIsNone(store.history()[0].parent)
                self.assertEqual(store.history()[1].parent, 1)
                self.assertEqual(store.read(1, "prepare/kernel.npubin"), b"@demo")
                self.assertNotIn("run-baseline/stdout.txt", store.keys(2))
                self.assertNotIn("agent/transcript.jsonl", store.keys(1))
                self.assertIn("run-baseline/stdout.txt", store.keys(3))
                self.assertEqual(store.read(3, "evaluate/candidate/kernel.o"), b"@demo optimized")
                self.assertEqual(store.read(3, "evaluate/candidate/result")["verdict"], "PASS")
                candidate_key = "evaluate/candidate"
                self.assertTrue(store.read(3, f"{candidate_key}/stock-run")["stdout"].endswith("ran: @demo\n"))
                self.assertEqual(store.read(3, f"{candidate_key}/validation")["stdout"], "ran: @demo optimized\n")
                self.assertEqual(cli.main(["evaluate", str(npu)]), 0)
                baseline_key = "evaluate/baseline"
                self.assertTrue(store.read(4, f"{baseline_key}/stock-run")["stdout"].endswith("ran: @demo\n"))
                self.assertEqual(store.read(4, f"{baseline_key}/validation")["stdout"], "ran: @demo\n")
                candidate_slot = Path(store.read(3, f"{candidate_key}/result")["npubin_path"])
                baseline_slot = Path(store.read(4, f"{baseline_key}/result")["npubin_path"])
                self.assertEqual(candidate_slot.parent.name, "aaa-local")
                self.assertEqual(baseline_slot.parent.name, "aaa-local")
                self.assertNotEqual(candidate_slot, baseline_slot)
                self.assertFalse((npu / "cache").exists())

                compiler.write_text("#!/usr/bin/env python3\nimport sys\nsys.exit('compile rejected')\n")
                self.assertEqual(cli.main(["evaluate", str(npu), "--candidate-from-agent"]), 1)
                self.assertEqual(store.read(5, f"{candidate_key}/result")["verdict"], "COMPILE_FAIL")
                for artifact in ("kernel.o", "stock.npubin", "stock-run", "validation"):
                    self.assertNotIn(f"{candidate_key}/{artifact}", store.keys(5))
                self.assertIn(b"**PASS**", store.read(3, f"{candidate_key}/report.md"))
                self.assertEqual(store.read(3, f"{candidate_key}/kernel.o"), b"@demo optimized")

                failed = root / "failed.aof"
                restored = root / "restored-failure"
                cli.main(["pack", str(npu), str(failed)])
                cli.main(["unpack", str(failed), str(restored)])
                report = (restored / "report-candidate.md").read_bytes()
                self.assertEqual(report, (npu / "report-candidate.md").read_bytes())
                self.assertIn(b"compile rejected", report)
                self.assertIn(b"**PASS**", (restored / "report-baseline.md").read_bytes())

                old_report = root / "old-pass.md"
                old_report.write_bytes(store.read(3, f"{candidate_key}/report.md"))
                with store.transaction(candidate_key) as legacy:
                    legacy.put(f"{candidate_key}/result", {"verdict": "COMPILE_FAIL"})
                    legacy.file(f"{candidate_key}/report.md", old_report)
                legacy_archive = root / "legacy-failure.aof"
                legacy_restore = root / "restored-legacy-failure"
                cli.main(["pack", str(npu), str(legacy_archive)])
                cli.main(["unpack", str(legacy_archive), str(legacy_restore)])
                self.assertFalse((legacy_restore / "report-candidate.md").exists())

    def _fake_toolchain(self, root: Path) -> Path:
        tools = root / "tools"
        tools.mkdir()
        compiler = tools / "bishengir-compile"
        compiler.write_text("""#!/usr/bin/env python3
import pathlib, sys
if sys.argv[1] == '--version': print('stand-in compiler')
else: pathlib.Path(sys.argv[sys.argv.index('-o')+1]).write_bytes(pathlib.Path(sys.argv[1]).read_bytes())
""")
        compiler.chmod(0o755)
        return tools

    _MINIMAL_FIXTURE = """import os, json, shutil
from pathlib import Path
key = 'aaa-local' if Path('continuation.json').is_file() else 'key'
slot = Path(os.environ['TRITON_CACHE_DIR']) / key / 'demo.npubin'
group = slot.with_name('__grp__demo.json')
if not slot.is_file():
    ir = Path(os.environ['TRITON_DUMP_DIR']) / key / 'kernel.ttadapter.mlir'
    ir.parent.mkdir(parents=True)
    ir.write_bytes(b'@demo')
    slot.parent.mkdir(parents=True)
    slot.write_bytes(b'@demo')
    group.write_text(json.dumps({'child_paths': {'demo': str(slot)}}))
    print('[DEBUG] cmd_list:', shutil.which('bishengir-compile'), ir, '-o', ir.with_suffix('.o'))
assert Path(json.loads(group.read_text())['child_paths']['demo']) == slot
assert b'@demo' in slot.read_bytes()
print('ran:', slot.read_bytes().decode())
"""

    def _prepare_minimal(self, root: Path) -> Path:
        tools = self._fake_toolchain(root)
        fixture = root / "launch.py"
        fixture.write_text(self._MINIMAL_FIXTURE)
        work = root / "work"
        with patch.dict(os.environ, {"PATH": str(tools) + os.pathsep + os.environ["PATH"]}):
            self.assertEqual(cli.main(["prepare", str(fixture), "--kernel", "demo",
                                       "--work-dir", str(work)]), 0)
        return work

    def test_unpack_selects_checkpoint(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = self._prepare_minimal(root)
            store = CheckpointStore(work / "checkpoints.sqlite3")
            with store.transaction("analyze", carry=("case",)) as extra:
                extra.put("median", 27.5)
            archive = root / "work.aof"
            cli.main(["pack", str(work), str(archive)])

            first = root / "only-prepare"
            cli.main(["unpack", str(archive), str(first), "--checkpoint", "1"])
            self.assertTrue((first / "inputs/kernel.ttadapter.mlir").is_file())
            self.assertFalse((first / "median.json").exists())
            self.assertFalse((first / "cache").exists())

            latest = root / "latest"
            cli.main(["unpack", str(archive), str(latest)])
            self.assertEqual(CheckpointStore(latest / "checkpoints.sqlite3").read(2, "median"), 27.5)
            self.assertFalse((latest / "inputs").exists())

    def test_unpack_every_checkpoint(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = self._prepare_minimal(root)
            store = CheckpointStore(work / "checkpoints.sqlite3")
            with store.transaction("analyze", carry=("case",)) as extra:
                extra.put("median", 27.5)
            archive = root / "work.aof"
            cli.main(["pack", str(work), str(archive)])

            everything = root / "all"
            cli.main(["unpack", str(archive), str(everything), "--all"])
            self.assertEqual(sorted(p.name for p in (everything / "checkpoints").iterdir()),
                             ["0001-prepare", "0002-analyze"])
            prepare = everything / "checkpoints/0001-prepare"
            self.assertTrue((prepare / "inputs/kernel.ttadapter.mlir").is_file())
            self.assertFalse((prepare / "median.json").exists())
            analyze = everything / "checkpoints/0002-analyze"
            self.assertTrue((analyze / "case.json").is_file())
            self.assertTrue((everything / "checkpoints.sqlite3").is_file())

    def test_invalid_archive_leaves_destination_unpublished(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = root / "bad.aof"
            with ZipFile(archive, "w") as zipfile:
                zipfile.writestr("cache/../unrelated", b"invalid")
            with self.assertRaisesRegex(ValueError, "invalid archive path"):
                cli.main(["unpack", str(archive), str(root / "restored")])
            self.assertFalse((root / "restored").exists())
