import hashlib
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from aof import cli
from aof.checkpoints import CheckpointStore
from hivm_fakes import FIXTURE, make_toolchain, run_prepare, mocked_edit, read_store


def _edit(work: Path, content: str):
    calls = [
        {"function": {"name": "write_file", "arguments": json.dumps(
            {"path": "candidate.mlir", "content": content})}},
        {"function": {"name": "finish", "arguments": json.dumps({"proposal": True})}},
    ]
    cfg, chat = mocked_edit(calls)
    with cfg, chat:
        assert cli.main(["edit", str(work)]) == 0


class AcceptForkTest(unittest.TestCase):
    def _prepared(self, root: Path) -> Path:
        fixture = root / "launch.py"
        fixture.write_text(FIXTURE)
        tools = make_toolchain(root)
        work, status = run_prepare(root, fixture, tools, stages="ttadapter")
        self.assertEqual(status, 0)
        return work

    def test_accept_promotes_candidate_and_preserves_original(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = self._prepared(root)
            store = read_store(work)
            original = store.read(1, "prepare/kernel.ttadapter.mlir")
            with self.assertRaises(SystemExit):
                cli.main(["accept", str(work)])  # no session yet

            _edit(work, "round one @demo candidate")
            round1 = (work / "agent" / "candidate.mlir").read_bytes()
            self.assertEqual(cli.main(["accept", str(work)]), 0)
            self.assertEqual((work / "inputs/kernel.ttadapter.mlir").read_bytes(), round1)
            self.assertEqual(store.read(3, "inputs/kernel.ttadapter.mlir"), round1)
            self.assertEqual(store.read(3, "accept/info")["round"], 1)
            # the true original is immutable
            self.assertEqual(store.read_any("prepare/kernel.ttadapter.mlir"), original)
            self.assertEqual((work / "prepare/kernel.ttadapter.mlir").read_bytes(), original)

            # baseline evaluation still compiles the true original
            tools_bin = str(root / "tools") + "/:" + __import__("os").environ["PATH"]
            import os
            with __import__("unittest").mock.patch.dict(os.environ, {"PATH": tools_bin}):
                self.assertEqual(cli.main(["evaluate", str(work)]), 0)
                self.assertEqual(cli.main(["evaluate", str(work), "--candidate-from-agent", "--no-run"]), 0)
                self.assertEqual(cli.main(["evaluate", str(work), "--candidate-from-agent"]), 0)
            result = store.read(6, "evaluate/candidate/result")
            self.assertEqual(result["verdict"], "PASS")
            self.assertTrue(result["checks"]["stock_matches_prepare"])
            stock_sha = hashlib.sha256(store.read(1, "prepare/kernel.npubin")).hexdigest()
            self.assertNotEqual(result["checks"]["expected_npubin_sha"], stock_sha)
            bench = result["bench"][0]
            self.assertEqual(bench["speedup"], 1.25)
            self.assertEqual(bench["stock_ms"], 10.0)
            self.assertEqual(bench["candidate_ms"], 8.0)

            # round two seeds from the accepted base
            _edit(work, round1.decode() + "\nround two @demo candidate")
            self.assertEqual(cli.main(["accept", str(work)]), 0)
            info = store.read(8, "accept/info")
            self.assertEqual(info["round"], 2)
            self.assertEqual((work / "inputs/kernel.ttadapter.mlir").read_bytes(),
                             (round1 + b"\nround two @demo candidate"))

    def test_fork_truncates_history_at_checkpoint(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = self._prepared(root)
            _edit(work, "accepted edit")
            self.assertEqual(cli.main(["accept", str(work)]), 0)
            tools_bin = str(root / "tools") + "/:" + __import__("os").environ["PATH"]
            import os
            from unittest.mock import patch
            with patch.dict(os.environ, {"PATH": tools_bin}):
                self.assertEqual(cli.main(["evaluate", str(work), "--candidate-from-agent", "--no-run"]), 0)
            self.assertEqual([c.label for c in read_store(work).history()],
                             ["prepare", "edit", "accept", "evaluate/candidate"])

            fork_archive = root / "fork.aof"
            with patch.dict(os.environ, {"PATH": tools_bin}):
                self.assertEqual(cli.main(["fork", str(work), str(fork_archive), "--at", "edit"]), 0)
            forked = root / "forked"
            cli.main(["unpack", str(fork_archive), str(forked)])
            fstore = CheckpointStore(forked / "checkpoints.sqlite3")
            self.assertEqual([c.label for c in fstore.history()], ["prepare", "edit"])
            self.assertEqual((forked / "agent/candidate.mlir").read_bytes(), b"accepted edit")
            self.assertEqual((forked / "case.json").is_file(), True)
            self.assertEqual((forked / "inputs/kernel.ttadapter.mlir").read_bytes(), b"@demo")
            self.assertEqual((forked / "prepare/kernel.ttadapter.mlir").read_bytes(), b"@demo")
            # redundant data is gone: no accept/evaluate entries survive
            self.assertNotIn("accept/info", fstore.keys(2))

            # the forked line continues cleanly: accept + evaluate
            with patch.dict(os.environ, {"PATH": tools_bin}):
                self.assertEqual(cli.main(["accept", str(forked)]), 0)
                self.assertEqual(cli.main(["evaluate", str(forked), "--candidate-from-agent", "--no-run"]), 0)
            self.assertEqual(fstore.read(4, "evaluate/candidate/result")["verdict"], "COMPILED")

    def test_fork_from_archive_and_bad_labels(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = self._prepared(root)
            _edit(work, "candidate one")
            archive = root / "exp.aof"
            cli.main(["pack", str(work), str(archive)])
            fork_archive = root / "from-archive.aof"
            self.assertEqual(cli.main(["fork", str(archive), str(fork_archive), "--checkpoint", "2"]), 0)
            forked = root / "from-archive"
            cli.main(["unpack", str(fork_archive), str(forked)])
            self.assertEqual([c.label for c in CheckpointStore(forked / "checkpoints.sqlite3").history()],
                             ["prepare", "edit"])
            with self.assertRaises(SystemExit):
                cli.main(["fork", str(archive), str(root / "bad.aof"), "--at", "nope"])
            self.assertFalse((root / "bad.aof").exists())
            with self.assertRaises(SystemExit):
                cli.main(["fork", str(archive), str(root / "ambiguous.aof")])


if __name__ == "__main__":
    unittest.main()
