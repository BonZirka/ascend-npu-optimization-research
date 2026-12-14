import unittest
from aof import patching

BASE = "\n".join(f"line {i}" for i in range(20)) + "\n"

class ApplyUnifiedDiffTest(unittest.TestCase):
    def test_clean_apply_middle_hunk(self):
        # replaces line 10, one-line context either side
        patch = ("--- a\n+++ b\n@@ -9,3 +9,3 @@\n"
                 " line 8\n-line 9\n+REPLACED\n line 10\n")
        out, err = patching.apply_unified_diff(BASE, patch)
        self.assertIsNone(err)
        self.assertIn("REPLACED", out)
        self.assertNotIn("line 9\n", out)

    def test_context_drift_applies_by_search(self):
        # hunk claims old start 9 but context matches at 11
        patch = ("--- a\n+++ b\n@@ -9,3 +9,3 @@\n"
                 " line 10\n-line 11\n+REPLACED\n line 12\n")
        out, err = patching.apply_unified_diff(BASE, patch)
        self.assertIsNone(err)
        self.assertIn("REPLACED", out)

    def test_context_mismatch_refuses(self):
        patch = ("--- a\n+++ b\n@@ -9,3 +9,3 @@\n"
                 " NOPE\n-line 9\n+REPLACED\n line 10\n")
        out, err = patching.apply_unified_diff(BASE, patch)
        self.assertIsNone(out)
        self.assertIn("context", err.lower())

    def test_malformed_hunk_header_refuses(self):
        out, err = patching.apply_unified_diff(BASE, "@@ garbage @@\n")
        self.assertIsNone(out)
        self.assertTrue(err)

    def test_empty_result_guard(self):
        # deletes everything
        patch = "--- a\n+++ b\n@@ -1,20 +1,0 @@\n" + "".join(f"-line {i}\n" for i in range(20))
        out, err = patching.apply_unified_diff(BASE, patch)
        self.assertIsNone(out)
        self.assertIn("empty", err.lower())

    def test_no_header_lines_ignored(self):
        patch = ("diff --git a/candidate.mlir b/candidate.mlir\n"
                 "index 123..456 100644\n"
                 "--- a\n+++ b\n@@ -9,3 +9,3 @@\n line 8\n-line 9\n+REPLACED\n line 10\n")
        out, err = patching.apply_unified_diff(BASE, patch)
        self.assertIsNone(err)
        self.assertIn("REPLACED", out)

if __name__ == "__main__":
    unittest.main()
