# Report: the first performance-validated agent-edited kernel on Ascend950

**Date**: 2026-12-11
**Kernel**: `n6_pd1972_combination_kernel` (PD-1972, a float32 GEMM-reduction kernel, mixed AIC/AIV)
**Object under test**: the seq3 lineage — 4 agent edits, object `ffcc7409396ae2d1`
**Baseline**: stock compile, object `84f8405ebdb268e7`
**Verdict**: **~4 % faster** (ratio 0.959, interleaved medians), numerically validated on device, no stall risk, sync-gated end to end.

---

## 1. Executive summary

An editing agent (GLM-5.3-Flash, ≤12 turns per boundary) edited the PD-1972
kernel's post-optimization IR at 5 pass boundaries of the captured compile
chain. Every candidate was verified the same way the production compiler
would: the full remaining pass chain was replayed from the candidate and the
final binary emitted by the same hivmc invocation as the stock build — then
gated by a static synchronization analysis before acceptance.

The resulting lineage was run on the NPU against the stock binary:

- **Correctness**: `VALIDATION: PASS` on device for both stock and candidate
  (the fixture compares the kernel output against a torch reference,
  atol/rtol 1e-3).
- **Performance**: median 0.0165 vs 0.0172 ms/iter over 5 interleaved rounds
  (ratio 0.959). No regression tail: the worst candidate round (0.0186) beats
  the worst stock round (0.0192).
- **Safety**: no orphaned waits anywhere in the lineage (no structural stall
  possible); every sync removal was either absent or provably coupled to the
  removal of the guarded operation.

This is the first end-to-end demonstration of the vault's thesis: an agent
can edit compiler-internal IR at pass boundaries and produce a measured,
validated device win — with compile-only verification catching what would
otherwise require repeated device runs.

## 2. How the lineage was produced

`optchain-sequence` over the PD-1972 capture (161 replayable pass boundaries,
hivmc entry at step 161), boundaries 124/142/148/152/156, 5400 s agent
budgets:

| boundary | pass | outcome | gate verdict |
|---|---|---|---|
| s124 | convert-arith-to-hivmave | **ACCEPTED** (turns 9) | hold |
| s142 | analyze-vector-layout | **ACCEPTED** (turns 9) | **coupled-removal allowed** |
| s148 | ave-normalize-ops | **ACCEPTED** (turns 5) | hold |
| s152 | hivm-mark-disable-load | rejected / withdrawn (turns 12) | **stall** (orphaned wait) |
| s156 | hoist-vstas | **ACCEPTED** (turns 7) | hold |

Two protection mechanisms fired in production during this single run:

- The **stall path** rejected a compiled candidate at s152 whose edit broke a
  WAIT/SET pairing (group `[<CUBE>, <PIPE_MTE3>, <PIPE_MTE1>]` flag 1) — the
  agent was told exactly which group orphaned, failed to repair it in the
  remaining turns, and withdrew.  Without the gate this lineage would carry a
  potential device lockup.
- The **coupled-removal path** allowed s142's barrier removal because the
  guarded operation was itself eliminated by the edit — the anti-false-
  positive rule introduced after the earlier s156 review, now working as
  designed.

Per-boundary verification: the candidate is advanced through the remaining
passes (re-anchoring on oracle states so cosmetic drift never propagates) and
compiled by hivmc; identity (byte-equal to stock) or divergent both count as
faithful — divergent is the expected outcome when the edit changes codegen.

## 3. What the agent changed (and why it is faster)

Net effect on the final handoff IR: the main kernel bodies shrank from 2580
to 1032 lines (~57 %), the AIC broadcast helper `set_l1_2d_float` disappeared,
cross-core `sync_block` handshakes went 2 → 0, and one redundant vector store
was eliminated.  Per edit:

### s124 — the AIV accumulator loop restructured (the big one)

The outlined AIV function computing `a_row × scalar` looped per element:
`scalar_broadcast → vmul → store_with_stride` on each of 8 iterations.  The
agent rewrote it flat: one broadcast up front, masked stores, no per-element
scalar loop.  167 lines changed; the vector-unit work per program dropped
accordingly.  This edit dominates the 57 % body shrink.

### s142 — the on-device broadcast fill eliminated

The AIC core stopped calling the outlined `set_l1_2d_float` helper (the
broadcast fill of an L1 buffer); the pad values now arrive through the
existing `nd2nz` DMA path instead of being computed on-device.  The helper's
ordering `pipe_barrier` was removed as a *coupled* removal — the guarded op
died with the edit.  Net per tile: fewer cbuf writes and one less cross-pipe
synchronization inside the AIC.

### s148 — loop-invariant code motion in the AIV

A `memref.reinterpret_cast` and the scalar UB load reading `%arg3[0]` were
hoisted out of the loop body — one load plus address computation less per
iteration.

### s156 — dead-code elimination (object-neutral)

Deleted an outlined AIV zero-fill function with zero call sites.  Verified
and accepted, but the backend had already eliminated it: the object sha is
identical to s148's, so it contributed nothing to the measured delta.  The
lineage's speedup is attributable to s124 + s142 + s148.

### Honest caveats

- At M=32 the kernel runs ~16–17 µs, dominated by fixed launch/tile
  overhead; 4 % is the margin-level effect of removed syncs and a leaner
  vector body.  Larger-M regimes would likely amplify it, but the candidate
  only exists for the captured M=32 spec (the constexpr M is baked into the
  IR the agent edited).
- The 4 % is the accumulated lineage vs stock measured once; per-edit
  attribution was not separately benched.
- One regime, one kernel, one device state.  The number is a validated
  existence proof of the pipeline, not a tuning campaign.

## 4. Measurement methodology

The measurement ran *without* a working Triton front-end (see §5): both
binaries came from the vault's own verified toolchain, and the launch
bypassed compilation entirely.

- **Stock npubin**: the `optchain-validate` step-161 identity output —
  hivmc on the genuine handoff state, byte-identical to the capture's
  original compile (that is what "identity" means in the chain's validation).
- **Candidate npubin**: the seq3 finish output (`finish.o`, sha
  `ffcc7409396ae2d1`), produced by the same hivmc invocation on the edited
  handoff state.
- **Injection**: Triton's cache entry for the M=32 spec was seeded with a
  complete `metadata_group` (donor metadata + the npubin file), and the
  npubin bytes were swapped between runs — the same interleaving mechanism
  the framework's bench gate uses.  `TRITON_ALWAYS_COMPILE=0` is mandatory
  (§5); with the cache hit, no compilation runs and the launcher loads the
  npubin directly.
- **Protocol**: validation first (both binaries, `AOF_BENCH` unset), then 5
  rounds × {stock, candidate} interleaved with `AOF_BENCH=1` (5 warmup +
  30 timed iterations per run), stock bytes restored afterwards.
- **Environment**: Ascend950PR device 0, CANN 9.3.0, the A5VK-aof conda env.

## 5. Infrastructure findings (blocking issues found on the way)

These are recorded in detail in the toolchain notes; they matter to anyone
reproducing device runs on this box.

1. **Device health episode**: both NPUs spent days in `Alarm` health with a
   78 GB HBM leak from another tenant's process.  During that window every
   compile/launch failed with `ERR99999` — including a minimal Triton
   vec_add, while raw torch still worked.  The device recovered on its own;
   nothing in our stack was at fault.
2. **The Triton compile front-end is broken in this environment**: the
   `bishengir-compile` wrapper execs a hybrid build (commit 3f14f9228) whose
   target table has **no** `Ascend950` entries (the wheel's 259b7509b has
   them), and it never sets `BISHENG_INSTALL_PATH`, so the vendor
   `bisheng`/`libbisheng-llc.so` toolchain never resolves.  Symptom: silent
   exit-0 with a 0-byte output.
3. **The decisive find**: `~/.bashrc` exports
   `TRITON_ALWAYS_COMPILE=1`.  Every Triton run recompiled unconditionally
   and never consulted the cache — which is why the seeded-cache approach
   silently failed until this was discovered.  With `TRITON_ALWAYS_COMPILE=0`
   the seeded entry hits and the precompiled binary launches.
4. **Override ordering**: this Triton build checks `TRITON_KERNEL_OVERRIDE`
   *after* the stage runs, so overrides cannot short-circuit a *failing*
   stage — only a complete metadata_group cache hit works.

Net: the vault's own toolchain (the fix branch's bishengir-opt + hivmc path)
produced both binaries independently of the broken front-end — the replay
chain is now also the *only* working compile path on this box.

## 6. Reproduction

```bash
# on A5run (k84372247):
bash -ic "source ~/cann93/cann/set_env.sh; \
  export TRITON_ALWAYS_COMPILE=0 AOF_M=32; \
  ~/.conda/envs/A5VK-aof/bin/python3 ~/aof-fixtures/pd1972_fixture.py"
# with the seeded cache entry (~/.triton/cache/E42SQUL4.../) holding the
# stock npubin, then swap in ~/aof-sequence/pd1972-seq3/finish.o and repeat
# with AOF_BENCH=1 for the timed interleaved rounds.
```

Artifacts: the seq3 work dir `~/aof-work/pd1972-seq3` (dev box copy
`aof-work/pd1972-seq3`), the ledger in its store
(`optchain/sequence/sNNN.{mlir,json}` with the agent's per-edit claims), and
the vault's `RESULTS.md` follow-ups 21–25 addenda 2–6 for the full audit
trail (the gate design, the coupled-removal fix, the retro validation, this
run and its measurement).
