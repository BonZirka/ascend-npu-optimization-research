# Multi-Regime Measurement Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Extend the PD-1972 result from the launch-overhead-dominated M=32 regime to M=1024 and M=16384: repair the Triton front-end on A5run, capture chains at the new regimes, run gated editing sequences there, and produce a three-regime stock-vs-candidate report.

**Architecture:** The front-end repair is a wrapper rewrite that execs the known-good v3 compiler (fix-branch build, wheel-equivalent codegen) with the vendor toolchain env and bitcode flags — restoring the normal Triton compile+cache+launch flow, which the captures and benches then use unmodified. Each new regime gets: a capture (chain + oracle states + identity validation), a gated 5-boundary sequence run, and an interleaved bench vs its own stock.

**Tech Stack:** The existing aof capture/sequence/bench machinery; the v3 bishengir-compile binary already on A5run (`~/oc-tmp/bishengir-compile-v3`, sha-verified); the CANN 9.3.0 vendor toolchain.

**Spec:** This plan. Grounding: the M=32-only result carries the biggest caveat ("larger-M regimes would likely amplify it"); the front-end breakage (wrapper → hybrid build without Ascend950 target values; missing `BISHENG_INSTALL_PATH`) is documented in RESULTS.md addendum 6.

## Global Constraints

- All framework/C++ builds link with mold (`-fuse-ld=/home/huawei/.local/bin/mold`).
- Every fixture/bench run exports `TRITON_ALWAYS_COMPILE=0` (the `.bashrc` exports `=1`).
- Large binary transfers to A5run use the chunked protocol (4 MB chunks, per-chunk sha, retries); plain scp of >4 MB is forbidden.
- The wrapper repair only touches `~/.../triton/backends/ascend/bishengir/bin/bishengir-compile.wrapper` on A5run (the current wrapper is already backed up as `.wrapper.bak`); the repair is scripted in the repo and idempotent.
- Agent experiments: compile-only, max 10 boundaries, sync gate active (unchanged).
- Device runs: the authorized measurement class — validation before benching, interleaved rounds, medians, stock bytes restored.
- Suite stays green: `PYTHONPATH=src:tests python3 -m unittest discover -s tests -p "test_*.py"`.

## Review Focus

- The repaired front-end must compile the *old* stock kernel byte-compatibly with the capture-era result (the cache npubin for M=32 must validate and bench in the stock's range) — a front-end that compiles *differently* would silently invalidate cross-regime comparisons.
- New-regime captures must verify the identity at the hivmc entry (stock sha for that regime) before any sequence runs on the chain — a broken chain poisons everything downstream.
- The boundary states at M=1024/16384 differ from M=32 (the M constexpr is in the IR); boundary *indices* are reused, but no text is ported between regimes — edits are re-proposed by the agent against each regime's own states.
- Each regime's bench compares against *its own* stock (the regime's identity object), never the M=32 stock.
- A device-health failure (Alarm state, ERR9999x) must abort the run and re-check `npu-smi` before retrying — the box is shared and has gone sick before.

---

### Task 1: Script the front-end wrapper repair

**Files:**
- Create: `scripts/repair-a5run-frontend.sh` (repo root `scripts/` — create if absent).
- Test: none in the suite (operator-side; verified in Task 2).

**Interfaces:**
- Produces: an idempotent script that, run on A5run, rewrites `bishengir-compile.wrapper` to: keep the `--enable-optimized-metaop=*` filter; export `BISHENG_INSTALL_PATH=/home/k84372247/cann93/cann-9.3.0`; append `--link-aicore-bitcode=<cann meta_op.aic.c310.O2.bc>,<cann meta_op.aiv.c310.O2.bc>,<triton libdevice.10.bc>` to the filtered args (if not already present); `export TRITON_ALWAYS_COMPILE=0`; exec `~/oc-tmp/bishengir-compile-v3` (plain exec — the v3 is a native binary, no bundled loader needed) with the args.

- [ ] **Step 1: Write the script**

Bash, `set -euo pipefail`; verify the v3 binary exists and is executable before patching; write the new wrapper atomically (temp file + `mv`); refuse to run twice destructively (grep for a `# repaired 2026-12-14` marker; if present, print "already repaired" and exit 0). Pin the exact paths as constants at the top.

- [ ] **Step 2: Shellcheck-style review and local dry syntax check**

Run: `bash -n scripts/repair-a5run-frontend.sh`
Expected: no syntax errors. Commit after Task 2 verifies behavior end-to-end.

### Task 2: Verify the repaired front-end restores the Triton flow

**Files:**
- Modify: none (remote verification).

**Interfaces:**
- Consumes: Task 1's script on A5run; the vec_add fixture `/tmp/opencode/vecadd_test.py` (copy to `~/oc-tmp/` if absent).

- [ ] **Step 1: Repair and run the vec_add test**

`scp` the script; run it on A5run; then `bash -ic "source ~/cann93/cann/set_env.sh; timeout 600 ~/.conda/envs/A5VK-aof/bin/python3 ~/oc-tmp/vecadd_test.py npu"` with `TRITON_CACHE_DIR` pointed at a fresh dir. Expected: `TORCH-MATMUL OK` **and** `TRITON-VECADD: OK` — the compile happens through the repaired wrapper, the kernel launches, results correct.

- [ ] **Step 2: Verify stock-class codegen**

With the same cache dir, run the pd1972 fixture at M=32 (`AOF_M=32`, fresh `TRITON_CACHE_DIR`) — the compile must succeed; the produced npubin must be **byte-identical to the stock sha `84f8405ebdb268e7...`** (the v3 compiler is the wheel-equivalent source; identical flags modulo the wrapper's additions must reproduce the stock binary — if the sha differs, STOP and record the divergence: the added `--link-aicore-bitcode` flags must be reconciled until byte-equality holds before any capture).

- [ ] **Step 3: Commit the script**

```bash
git add scripts/repair-a5run-frontend.sh
git commit -m "scripts: idempotent A5run front-end repair (v3 compiler + vendor toolchain)"
```

### Task 3: Capture chains at M=1024 and M=16384

**Files:**
- Modify: none (runs produce work dirs on the dev box + A5run).

**Interfaces:**
- Consumes: `aof prepare`/`aof optchain-capture` with `--fixture-env AOF_M=<M> --opt-binary ~/oc-tmp/bishengir-opt-v3 --target Ascend950 --host A5run` (the existing capture path with the env passthrough; the runner pattern from the seq3 runs).

- [ ] **Step 1: Capture M=1024**

Copy the fixture case: `aof prepare` with `fixture_env={"AOF_M": "1024"}` into a fresh work dir; `optchain-capture` on it. Expected: the chain captured (≈160 steps, hivmc entry), the identity validation at the entry passes (the regime's stock sha recorded in the task). Record the stock sha for M=1024.

- [ ] **Step 2: Capture M=16384 identically; record its stock sha.**

- [ ] **Step 3: Commit the record**

Append both stock shas + step counts to `research/opt-replay/RESULTS.md`; commit.

### Task 4: Gated sequence runs at the new regimes

**Files:**
- Modify: `research/opt-replay/RESULTS.md` (findings).

**Interfaces:**
- Consumes: the Task 3 work dirs; `optchain-sequence --boundaries 124,142,148,152,156 --session-budget-s 5400 --max-turns 12 --host A5run --opt-binary /home/k84372247/oc-tmp/bishengir-opt-v3 --target Ascend950 --max-compile-rounds 3` (the seq3 configuration verbatim; with Plan-1's diff editing deployed, the sessions use `candidate.patch`).

- [ ] **Step 1: Run the M=1024 sequence; record acceptances, gate verdicts, final object sha.**

- [ ] **Step 2: Run the M=16384 sequence; record the same.**

- [ ] **Step 3: Commit the run summaries.**

```bash
git add research/opt-replay/RESULTS.md
git commit -m "gated sequences at M=1024 and M=16384"
```

### Task 5: The three-regime report

**Files:**
- Create: `research/opt-replay/REPORT-pd1972-multi-regime.md`
- Modify: `research/opt-replay/RESULTS.md` (addendum).

**Interfaces:**
- Consumes: the bench machinery (or `optchain-attribute` from the attribution plan, which subsumes this bench when available) over each regime's work dir: stock vs its candidate, 5 interleaved rounds, validation first, medians.

- [ ] **Step 1: Bench each regime**

For each M ∈ {32, 1024, 16384}: validation for both binaries, 5 interleaved rounds, medians, ratios. The M=32 numbers may be re-measured in the same session for inter-regime comparability.

- [ ] **Step 2: Write the report**

Table: M × {stock median, candidate median, ratio, validations}; per-regime accepted-edit counts and gate verdicts; the caveats (single device state, shared box, one kernel). State plainly which regimes amplified the win and which did not.

- [ ] **Step 3: Commit and push**

```bash
git add research/opt-replay/REPORT-pd1972-multi-regime.md research/opt-replay/RESULTS.md
git commit -m "multi-regime report: PD-1972 across M=32/1024/16384"
git push origin main
```
