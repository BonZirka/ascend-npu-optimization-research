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
slot = Path(os.environ['TRITON_CACHE_DIR']) / 'key/demo.npubin'
group = slot.with_name('__grp__demo.json')
if not slot.is_file():
    ir = Path(os.environ['TRITON_DUMP_DIR']) / 'key/kernel.ttadapter.mlir'
    ir.parent.mkdir(parents=True)
    ir.write_bytes(EXPECTED)
    slot.parent.mkdir(parents=True)
    slot.write_bytes(EXPECTED)
    group.write_text(json.dumps({'child_paths': {'demo': str(slot)}}))
    print('[DEBUG] cmd_list:', shutil.which('bishengir-compile'), ir, '-o', ir.with_suffix('.o'))
assert Path(json.loads(group.read_text())['child_paths']['demo']) == slot
assert EXPECTED in slot.read_bytes()
print('PASS')
""")
            original, editor, npu = (root / n for n in ("original", "editor", "npu"))
            first, second = root / "prepared.aof", root / "edited.aof"
            env = {"PATH": str(tools) + os.pathsep + os.environ["PATH"]}
            with patch.dict(os.environ, env):
                self.assertEqual(cli.main(["prepare", str(fixture), "--kernel", "demo", "--work-dir", str(original),
                                           "--fixture-env", "AOF_N=4080"]), 0)
                cli.main(["pack", str(original), str(first), "--fixture-root", str(fixtures)])
                # Version 1 kept the Triton bindings at the top level of its manifest.
                legacy = root / "v1.aof"
                with ZipFile(first) as current, ZipFile(legacy, "w") as old:
                    manifest = json.loads(current.read("manifest.json"))
                    self.assertEqual(manifest["runtime"], "triton")
                    old_manifest = dict(format=manifest["format"], version=1,
                                        checkpoint=manifest["checkpoint"], **manifest["bindings"])
                    old.writestr("manifest.json", json.dumps(old_manifest))
                    for member in current.infolist():
                        if member.filename != "manifest.json":
                            old.writestr(member, current.read(member))
                records_only = root / "store.aof"
                cli.main(["pack", str(original), str(records_only), "--store-only"])
                with ZipFile(records_only) as contents:
                    self.assertEqual(set(contents.namelist()), {"manifest.json", "checkpoints.sqlite3"})
                shutil.rmtree(original)
                shutil.rmtree(fixtures)
                cli.main(["unpack", str(legacy), str(editor)])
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
                self.assertEqual([c.label for c in store.history()], ["prepare", "edit", "evaluate/candidate"])
                self.assertEqual(store.read(3, "evaluate/candidate/kernel.o"), b"@demo optimized")
                self.assertEqual(store.read(3, "evaluate/candidate/result")["verdict"], "PASS")

    def test_invalid_archive_leaves_destination_unpublished(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = root / "bad.aof"
            with ZipFile(archive, "w") as zipfile:
                zipfile.writestr("cache/../unrelated", b"invalid")
            with self.assertRaisesRegex(ValueError, "invalid archive path"):
                cli.main(["unpack", str(archive), str(root / "restored")])
            self.assertFalse((root / "restored").exists())
