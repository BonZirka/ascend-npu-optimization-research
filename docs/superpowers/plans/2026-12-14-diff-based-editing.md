# Diff-Based Agent Editing Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** The editing agent emits a unified diff (`candidate.patch`) against the boundary state instead of re-typing the whole 60–80 KB state file; the framework applies it, materializes `candidate.mlir`, and feeds patch errors back as repair rounds.

**Architecture:** A new pure-python patch applier module; the sequence's candidate-collection step accepts either `candidate.patch` (applied to the base state) or a full `candidate.mlir` (legacy path, unchanged). Everything downstream of materialization — compile check, sync gate, bench gate, ledger — is untouched.

**Tech Stack:** Python 3.11+ (no new dependencies; the applier is hand-written because the stdlib has no unified-diff applier).

**Spec:** This plan; grounded in the session evidence that full-file editing burned compile rounds on transcription typos (s124: two rounds; s152: fatal) and session budget on megabyte re-typing.

## Global Constraints

- All C/C++ linking uses mold (workspace rule; irrelevant here but applies if toolchain is rebuilt).
- Tests run with `PYTHONPATH=src:tests python3 -m unittest discover -s tests -p "test_*.py"` from `framework/`; the suite must stay green (67 tests as of this writing).
- The agent never runs objects on the NPU unsupervised; per-boundary verification stays compile-only.
- No more than 10 edited passes per experiment (existing rule; unchanged).
- The ledger must keep the candidate MLIR (downstream machinery reads it); the patch is stored *additionally*.

## Review Focus

- A patch whose context no longer matches (agent used a stale view of the base) must produce a targeted error message, not a silently mis-applied edit — the applier must refuse on context mismatch.
- Hunks whose line offsets drifted slightly (insertions above) must still apply via context search; exact-offset-only application would reject valid agent patches.
- A patch that applies cleanly but produces empty content or truncates the module must be caught before the compile check (cheap guard, clear feedback).
- The legacy full-file path must keep working (old transcripts/tests) — no behavior change when no `.patch` is written.
- A patch naming a different file than `candidate.patch` must not be picked up (the tool call writes files into the session dir; only the exact name is checked).

---

### Task 1: The unified-diff applier

**Files:**
- Create: `framework/src/aof/patching.py`
- Test: `framework/tests/test_patching.py`

**Interfaces:**
- Produces: `apply_unified_diff(base_text: str, patch_text: str) -> tuple[str, None] | tuple[None, str]` — `(result, None)` on success, `(None, error_message)` on any failure. The error message is user-facing (fed back to the agent verbatim).

- [ ] **Step 1: Write the failing tests**

```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `PYTHONPATH=src:tests python3 -m unittest tests.test_patching -v`
Expected: FAIL — module `aof.patching` does not exist.

- [ ] **Step 3: Implement `apply_unified_diff`**

Algorithm (the signature and tests leave the parsing details open, this pins it):
- Split the patch into lines; skip `diff`, `index`, `---`, `+++` header lines; require each hunk to start with `@@ -a[,n] +b[,m] @@`.
- Apply hunks in order, tracking a running offset. For each hunk, try the claimed old-start; on context/prefix mismatch, search the whole remaining base for the hunk's context block (leading context lines) — first unique match wins; refuse if none.
- ` ` lines must match base, `-` lines must match base (consumed), `+` lines emitted. A `-`/` ` mismatch = context mismatch error naming the hunk and line.
- Refuse when the result is empty or only whitespace; also refuse `\ No newline at end of file` handling — our states always end with newline; treat a missing trailing newline in the patch as an error.
- Return `(result, None)` or `(None, message)` where message names hunk number and the base line where matching failed.

- [ ] **Step 4: Run tests to verify they pass**

Run: `PYTHONPATH=src:tests python3 -m unittest tests.test_patching -v`
Expected: 6 PASS.

- [ ] **Step 5: Commit**

```bash
git add framework/src/aof/patching.py framework/tests/test_patching.py
git commit -m "patching: unified-diff applier with context drift search"
```

### Task 2: The sequence accepts `candidate.patch`

**Files:**
- Modify: `framework/src/aof/cli.py` — the candidate-collection path inside `do_optchain_sequence` (where the session's written files are inspected and `candidate.mlir` is read; near the `compile_check` closure and the per-boundary loop).
- Modify: `framework/src/aof/agent.py` — the session prompt note describing how to submit an edit.
- Test: `framework/tests/test_optchain_sequence.py`

**Interfaces:**
- Consumes: `patching.apply_unified_diff` (Task 1).
- Produces: no new public API — behavior: a session that writes only `candidate.patch` gets it applied to the boundary's advanced state; on apply failure the boundary enters a repair round with the patch error in the feedback (same loop as compile failures); a session that writes `candidate.mlir` behaves exactly as before. The store gains `optchain/sequence/sNNN.patch` when a patch was used.

- [ ] **Step 1: Write the failing sequence test**

In `test_optchain_sequence.py`, add a fake-chat case that writes only `candidate.patch` (a one-line change against the fake chain's state) and asserts: rc 0, the entry accepted, `optchain/sequence/sNNN.mlir` contains the patched content, and `optchain/sequence/sNNN.patch` stored. Add a second test whose patch context does not match — assert a repair round occurs (the feedback string contains the applier's error) and the boundary ends rejected when the agent never repairs. Reuse the existing `_chat`, `_prepare`, `_wc` helpers; add `_patch(content)` helper building the write_file call with path `candidate.patch`.

- [ ] **Step 2: Run tests to verify they fail**

Run: `PYTHONPATH=src:tests python3 -m unittest tests.test_optchain_sequence -v`
Expected: new tests FAIL (patch ignored → no candidate found).

- [ ] **Step 3: Implement the patch path**

In the per-boundary candidate collection: after the session, if `candidate.mlir` is absent and `candidate.patch` is present — read the advanced base state (the same text the compile check uses as its base), call `apply_unified_diff`, write the result to `candidate.mlir` (the session dir), store the patch text as `optchain/sequence/sNNN.patch` in the ledger entry. On `(None, err)`: do not materialize; treat as a failed candidate round with the error appended to the feedback the agent sees next round (mirror the compile-failure feedback shape). If both files are absent: existing "no candidate" path. If both present: `candidate.mlir` wins (document in the prompt note).
In `agent.py`'s prompt note: submit edits as `candidate.patch` — a unified diff against the provided boundary state; full-file `candidate.mlir` remains accepted as fallback; keep diffs minimal.

- [ ] **Step 4: Run the full suite**

Run: `PYTHONPATH=src:tests python3 -m unittest discover -s tests -p "test_*.py"`
Expected: OK (previous 67 + new tests).

- [ ] **Step 5: Commit**

```bash
git add framework/src/aof/cli.py framework/src/aof/agent.py framework/tests/test_optchain_sequence.py
git commit -m "sequence: agent edits via candidate.patch with repair feedback"
```

### Task 3: Exercise on the real kernel (integration)

**Files:**
- Modify: none (operator-side validation).

**Interfaces:**
- Consumes: the deployed framework on A5run (`rsync -q -a framework/src/aof/ A5run:aof/src/aof/`).

- [ ] **Step 1: Deploy and run one boundary**

Rsync the framework to A5run. On the dev box run `optchain-sequence` on a fresh copy of the PD-1972 capture with `--boundaries 124` only, `--session-budget-s 5400`, `--host A5run`, `--opt-binary /home/k84372247/oc-tmp/bishengir-opt-v3`, `--target Ascend950`. Expected: the transcript shows the agent submitting `candidate.patch`; the entry accepted with the gate verdict; the stored `s124.patch` smaller than 2 KB.

- [ ] **Step 2: Record the observation in RESULTS.md**

Append: turns used, patch size, whether a repair round was needed, verdict. Commit with the run log path.

- [ ] **Step 3: Commit**

```bash
git add research/opt-replay/RESULTS.md
git commit -m "diff-editing exercised on PD-1972 boundary 124"
```
