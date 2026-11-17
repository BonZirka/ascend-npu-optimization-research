import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from aof import cli
from aof.checkpoints import CheckpointStore


class CheckpointsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.store = CheckpointStore(self.root / "store.sqlite3")

    def test_history_survives_overwrites_deletion_and_transfer(self):
        source = self.root / "kernel"
        source.write_bytes(b"\0original")
        with self.store.transaction("capture") as first:
            first.put("case", {"dimensions": [8, 16], "target": None})
            first.file("kernel", source)
        source.write_bytes(b"updated")
        with self.store.transaction("edit") as second:
            second.file("kernel", source)
            second.delete("case")
            second.put("proposal", [{"benefit": 2}, True])
        with self.store.transaction("new case", fresh=True) as third:
            third.put("record", 42)
        source.unlink()
        copied = CheckpointStore(self.root / "transferred.sqlite3")
        shutil.copyfile(self.store.path, copied.path)
        self.assertEqual([None, first.checkpoint.id, second.checkpoint.id],
                         [c.parent for c in copied.history()])
        self.assertEqual(copied.read(first.checkpoint.id, "kernel"), b"\0original")
        self.assertEqual(copied.read(first.checkpoint.id, "case")["dimensions"], [8, 16])
        self.assertEqual(copied.read(second.checkpoint.id, "kernel"), b"updated")
        self.assertEqual(copied.read(second.checkpoint.id, "proposal"), [{"benefit": 2}, True])
        self.assertEqual(copied.keys(third.checkpoint.id), ["record"])
        with self.assertRaises(KeyError):
            copied.read(second.checkpoint.id, "case")

    def test_exception_and_process_death_publish_nothing(self):
        with self.store.transaction("prepare") as first:
            first.put("value", "committed")
        with self.assertRaises(FileNotFoundError):
            with self.store.transaction("failed") as tx:
                tx.put("value", "incomplete")
                tx.file("missing", self.root / "absent")
        script = """from aof.checkpoints import CheckpointStore
import os, sys
with CheckpointStore(sys.argv[1]).transaction('killed') as tx:
    tx.put('value', 'interrupted')
    os._exit(23)
"""
        env = dict(os.environ, PYTHONPATH=str(Path(__file__).resolve().parents[1] / "src"))
        proc = subprocess.run([sys.executable, "-c", script, str(self.store.path)], env=env)
        self.assertEqual(proc.returncode, 23)
        self.assertEqual(self.store.history(), [first.checkpoint])
        with self.store.transaction("retry") as retry:
            retry.put("continued", True)
        self.assertEqual(self.store.read(retry.checkpoint.id, "value"), "committed")

    def test_inspect_reports_snapshot_changes_against_parent(self):
        store = CheckpointStore(self.root / "checkpoints.sqlite3")
        same_bytes = self.root / "object"
        same_bytes.write_bytes(b"true")
        with store.transaction("first") as first:
            first.put("status", "PASS")
            first.file("object", same_bytes)
            first.put("inherited", 1)
            first.put("metadata", True)
        with store.transaction("failed") as failed:
            failed.put("status", "COMPILE_FAIL")
            failed.delete("object")
            failed.file("metadata", same_bytes)
            failed.put("diagnostic", "compile failed")

        self.assertEqual(store.diff(first.checkpoint.id), {
            "added": ["inherited", "metadata", "object", "status"], "changed": [], "removed": [],
        })
        self.assertEqual(store.diff(failed.checkpoint.id), {
            "added": ["diagnostic"], "changed": ["metadata", "status"], "removed": ["object"],
        })
        output = StringIO()
        with redirect_stdout(output):
            self.assertEqual(cli.main(["inspect", str(self.root)]), 0)
        self.assertIn("Checkpoint history\n  1  'first'\n  2  'failed'", output.getvalue())
        self.assertIn("Parent: 1\nAdded (1)\n  'diagnostic'\nChanged (2)", output.getvalue())
        self.assertIn("Removed (1)\n  'object'", output.getvalue())
        self.assertNotIn("inherited", output.getvalue())

        output = StringIO()
        with redirect_stdout(output):
            self.assertEqual(cli.main(["inspect", str(self.root), "--checkpoint", "1"]), 0)
        self.assertIn("Checkpoint 1  'first'\nParent: none\nAdded (4)", output.getvalue())
        with self.assertRaisesRegex(SystemExit, "checkpoint 3 does not exist"):
            cli.main(["inspect", str(self.root), "--checkpoint", "3"])

    def test_concurrent_writers_inherit_last_committed_state(self):
        def write(value):
            with self.store.transaction(str(value)) as tx:
                tx.put(str(value), value)
        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(write, range(6)))
        commits = self.store.history()
        self.assertEqual([None] + [c.id for c in commits[:-1]], [c.parent for c in commits])
        self.assertEqual(self.store.keys(commits[-1].id), list("012345"))

    def test_corrupt_artifact_is_detected(self):
        with self.store.transaction("capture") as tx:
            tx.put("value", 8)
        with sqlite3.connect(self.store.path) as db:
            db.execute("UPDATE objects SET data = ?", (b"9",))
        with self.assertRaisesRegex(ValueError, "checksum mismatch"):
            self.store.read(tx.checkpoint.id, "value")
