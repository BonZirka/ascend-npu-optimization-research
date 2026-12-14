# Per-Edit Performance Attribution Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A new `optchain-attribute` command that reconstructs every prefix of an accepted edit lineage, compiles each prefix's npubin, and benches them interleaved against stock — producing a per-edit attribution table for the measured speedup.

**Architecture:** Prefix lineage *i* = the chain replayed from accepted candidate *i*'s boundary to the hivmc entry (the later edits absent by construction), then finished. Each prefix's npubin is benched via the seeded-cache N-way swap (validation first, interleaved rounds, medians). Reuses `_optchain_runners` for advance/finish and the sequence ledger for the edit list.

**Tech Stack:** Python; the existing optchain/roundtrip machinery; device runs on A5run (operator-authorized measurement class).

**Spec:** This plan. Grounding: the seq3 lineage (4 edits, ~5 % total) currently has total-only attribution; the user asked for per-edit numbers.

## Global Constraints

- Compile-only for agent edits (unchanged); device runs here are the authorized benching class (validation-gated, stock restored after).
- `TRITON_ALWAYS_COMPILE=0` in every fixture run (the `.bashrc` exports `=1`; every remote runner must override it).
- Bench protocol: validation before benching, interleaved rounds, medians, restore stock bytes in the cache afterwards (same as the existing bench machinery).
- Suite stays green: `PYTHONPATH=src:tests python3 -m unittest discover -s tests -p "test_*.py"` from `framework/`.
- The prefix npubins live on A5run (`~/oc-tmp/attribute/<workname>/prefix<i>.o`); only the report JSON returns to the store.

## Review Focus

- A lineage whose *last* accepted edit sits at the hivmc-entry boundary (no remaining passes) must not run an empty advance — prefix *k* uses the candidate as-is.
- Prefixes with zero accepted edits (stock) must still be benched (the baseline row) — the table needs the stock row even though no edit exists.
- The N-way bench must validate *every* npubin before timing *any* of them (a broken prefix npubin found mid-rounds poisons the interleave).
- Medians computed over rounds per variant, never over the pooled samples of all variants.
- The report must name the exact object shas it measured (attributable to the prefix states, not assumed).

---

### Task 1: Prefix reconstruction

**Files:**
- Create: `framework/src/aof/attribution.py`
- Test: `framework/tests/test_attribution.py`

**Interfaces:**
- Produces: `lineage_prefixes(chain: dict, entries: list[dict]) -> list[Prefix]` where `Prefix = {"label": str, "index": int, "state": str, "advance_from": int | None}` — label `"stock"` for the zero-edit prefix (state = `chain` step-000 text, advance_from = 0), `"e1".."ek"` for accepted edits in boundary order (state = the accepted candidate text, advance_from = that boundary's step index; `None` only when the boundary equals the hivmc-entry step). `entries` = the sequence ledger entries (with `.mlir` texts) in boundary order; only `accepted == True` entries participate.

- [ ] **Step 1: Write the failing tests**

```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `PYTHONPATH=src:tests python3 -m unittest tests.test_attribution -v`
Expected: FAIL — no module `aof.attribution`.

- [ ] **Step 3: Implement `lineage_prefixes`**

Read the stock state from the chain's step-000 oracle/state; map accepted entries (boundary order) to prefixes renumbered e1..ek; `advance_from` = the entry's step; `None` when step == the chain's hivmc-entry (snapshot step boundary count, i.e. `len(chain["steps"]) - 1`).

- [ ] **Step 4: Run tests to verify they pass**

Run: `PYTHONPATH=src:tests python3 -m unittest tests.test_attribution -v`
Expected: 3 PASS.

- [ ] **Step 5: Commit**

```bash
git add framework/src/aof/attribution.py framework/tests/test_attribution.py
git commit -m "attribution: lineage prefix reconstruction"
```

### Task 2: N-way bench runner

**Files:**
- Modify: `framework/src/aof/attribution.py`
- Test: `framework/tests/test_attribution.py`

**Interfaces:**
- Produces: `bench_nway(bench, variants: list[tuple[str, bytes]], rounds: int, env: dict, runner) -> dict` — `bench` = the existing remote bench closure signature from `_optchain_runners` extended per below; each variant = `(label, npubin_bytes)`; returns `{"variants": {label: {"median", "min", "max", "all", "validation"}}, "rounds": rounds}`. Validation (`validation` = `"PASS"`/error) runs for every variant before any timing; any failure aborts the bench with the failure in the result dict.
- The remote runner contract: `runner(script: str) -> str` executes a python snippet on A5run with the CANN env and returns stdout. Implement the device side as a script template `BENCH_NWAY_SCRIPT` in `attribution.py` that: takes the cache dir + npubin path + variant bytes via a JSON payload file, warms once (compile must be skipped: the cache entry pre-seeded), validates each variant, then interleaves `rounds × variants` with `AOF_BENCH=1`, parses `AOF_BENCH` ms lines, and prints one JSON line. TRITON_ALWAYS_COMPILE=0 is exported inside the script.

- [ ] **Step 1: Write the failing test**

Test `bench_nway` with a fake `runner` returning scripted JSON: three variants, two rounds — assert the returned dict has per-variant medians computed from the scripted numbers, and that a scripted validation failure aborts before any round results (the result carries the failure, medians absent). The fake bench/env objects follow the existing `_with_fake_bench` style.

- [ ] **Step 2: Run test to verify it fails**

Run: `PYTHONPATH=src:tests python3 -m unittest tests.test_attribution -v`
Expected: new test FAIL — `bench_nway` undefined.

- [ ] **Step 3: Implement `bench_nway` and the device script template**

Device script mechanics (pinned): payload file `~/oc-tmp/attribute/payload.json` = `{"cache_dir", "npubin", "fixture", "aof_m", "variants": {label: base64 npubin}}`; the script writes each variant's bytes into the cache npubin, runs the fixture once without `AOF_BENCH` (grep `VALIDATION`), then rounds × variants with `AOF_BENCH=1` collecting ms; restores the stock variant's bytes at exit; prints a single JSON line with per-variant samples and validations. Host side: `bench_nway` writes the payload, invokes `runner`, parses the JSON, computes medians.

- [ ] **Step 4: Run tests to verify they pass**

Run: `PYTHONPATH=src:tests python3 -m unittest tests.test_attribution -v`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add framework/src/aof/attribution.py framework/tests/test_attribution.py
git commit -m "attribution: N-way validation-gated interleaved bench"
```

### Task 3: The `optchain-attribute` CLI command

**Files:**
- Modify: `framework/src/aof/cli.py` (new subparser `optchain-attribute`; command implementation reusing `_optchain_runners`).
- Test: `framework/tests/test_attribution.py`

**Interfaces:**
- Produces: CLI `aof optchain-attribute <work_dir> [--host H] [--opt-binary P] [--target T] [--rounds 5] [--aof-m 32] [--remote-python PY] [--remote-src DIR]` → exit 0; prints an attribution table; stores `optchain/attribute.json` in the work dir store: `{"prefixes": [{label, object_sha256, samples, median, delta_vs_stock, ratio}], "rounds", "aof_m", "created"}`.
- Consumes: `attribution.lineage_prefixes`, `attribution.bench_nway`, `cli._optchain_runners` (its `advance`/`finish` closures — finish returns the verdict dict with `sha256`), the work dir's chain + sequence ledger.

- [ ] **Step 1: Write the failing CLI test**

Fake the runners (the `_with_fake_bench` pattern — extend its stub to also fake `finish` returning scripted shas) over a prepared fake work dir with two accepted edits; invoke `cli.main(["optchain-attribute", str(work), ...])`; assert rc 0, the store contains `optchain/attribute.json` with three prefix rows (stock/e1/e2), medians from the scripted bench, and the table printed to stdout mentions each label.

- [ ] **Step 2: Run test to verify it fails**

Run: `PYTHONPATH=src:tests python3 -m unittest tests.test_attribution -v`
Expected: FAIL — unknown command.

- [ ] **Step 3: Implement the command**

Flow: load chain + ledger → `lineage_prefixes` → for each prefix: if `advance_from` is not None, `advance(prefix.state, advance_from → hivmc_entry)` (reanchor False); then `finish(prefix_state)` → object + sha; keep the npubin bytes on the remote host (the finish already leaves the object file; capture its remote path) → `bench_nway` over `[(label, remote_path)]` + stock → build the report JSON → store + print the table (label, sha16, median, delta vs stock median, ratio). Boundaries with zero accepted edits = the stock row only.

- [ ] **Step 4: Run the full suite**

Run: `PYTHONPATH=src:tests python3 -m unittest discover -s tests -p "test_*.py"`
Expected: OK.

- [ ] **Step 5: Commit**

```bash
git add framework/src/aof/cli.py framework/tests/test_attribution.py
git commit -m "attribution: optchain-attribute CLI with prefix finishes and N-way bench"
```

### Task 4: Run it on the real seq3 lineage

**Files:**
- Modify: `research/opt-replay/RESULTS.md` (the findings).

**Interfaces:**
- Consumes: the deployed framework (rsync to A5run), the seq3 work dir `aof-work/pd1972-seq3`.

- [ ] **Step 1: Deploy and run**

Rsync the framework; on the dev box: `aof optchain-attribute ~/aof-work/pd1972-seq3 --host A5run --opt-binary /home/k84372247/oc-tmp/bishengir-opt-v3 --target Ascend950 --rounds 5 --aof-m 32`. Expected: 5 prefix rows (stock + 4 edits), every validation PASS, the final row's median ≈ the previously measured candidate median (~0.0165–0.0178 ms class), the stock row ≈ the previous stock (~0.0172–0.0187).

- [ ] **Step 2: Record the attribution table in RESULTS.md**

Append the table with per-edit deltas and the object shas; note which edit dominates. Commit.

- [ ] **Step 3: Commit**

```bash
git add research/opt-replay/RESULTS.md
git commit -m "per-edit attribution measured for the seq3 lineage"
```
