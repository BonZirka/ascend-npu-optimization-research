import unittest, json
from aof import attribution

class LineagePrefixTest(unittest.TestCase):
    def _chain(self):
        return {"steps": [{"index": i, "oracle_state": f"STATE{i}\n"} for i in range(5)],
                "snapshot_step": 4}

    def test_prefixes_stock_then_accepted(self):
        chain = self._chain()
        entries = [
            {"step": 1, "accepted": True, "mlir": "EDIT1\n"},
            {"step": 2, "accepted": False, "mlir": "BAD\n"},
            {"step": 3, "accepted": True, "mlir": "EDIT3\n"},
        ]
        ps = attribution.lineage_prefixes(chain, entries)
        self.assertEqual([p["label"] for p in ps], ["stock", "e1", "e2"])
        self.assertEqual(ps[0]["state"], "STATE0\n")
        self.assertEqual(ps[1]["state"], "EDIT1\n")
        self.assertEqual(ps[1]["advance_from"], 1)
        self.assertEqual(ps[2]["advance_from"], 3)

    def test_last_boundary_needs_no_advance(self):
        chain = self._chain()
        entries = [{"step": 4, "accepted": True, "mlir": "FINAL\n"}]
        ps = attribution.lineage_prefixes(chain, entries)
        self.assertIsNone(ps[1]["advance_from"])

    def test_no_accepted_edits_is_stock_only(self):
        ps = attribution.lineage_prefixes(self._chain(), [{"step": 2, "accepted": False, "mlir": "X\n"}])
        self.assertEqual(len(ps), 1)
