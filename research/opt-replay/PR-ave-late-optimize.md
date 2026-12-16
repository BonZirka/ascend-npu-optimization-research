# PR draft: ave-late-optimize — late-stage LICM, redundant-fill elimination and orphaned-sync cleanup for the post-AVE pipeline

**Branch**: `test/mcf-dev-fix-port` (fork: BonZer0/AscendNPU-IR) — base: `Ascend/AscendNPU-IR` `feature/mcf-dev` @ 4ec6eddc5 (!5925)
**Commits**: 6 (rebased onto the current upstream head; build verified post-rebase)

## What it does

`ave-late-optimize` is a module-level pass for the region of the pipeline
where the standard analyses no longer run: after AVE/hir conversion and
before intrin lowering, the stock pipeline performs no LICM, no
function-level DCE, and no cross-op redundancy elimination — the
address-space carrier semantics of the hir ops make the standard
analyses conservative to the point of blindness.

The pass implements five composable phases, each independently sound:

1. **LICM-lite** — hoists pure ops (arith/affine/memref views) and
   global-memory loads out of scf loops.  GM loads only when rooted at an
   input-tensor argument (tt.tensor_kind = 0) and disjoint from the loop's
   GM write roots (argument-level alias partitioning; wildcard for
   fabricated pointers).
2. **Dead outlined-fill-call elimination** — a void call to a single-arg
   private fill helper is dead when every user of the written buffer's
   view closure is a write, a view, or occurs after a covering
   full-extent write (see 4).  Callee guards: single-block, single-arg,
   no sync_block ops, no GM writes, writes contained to the argument and
   local scratch.
3. **Paired widen-and-drop** — when a vbrc zero-fill of a fixed-extent
   fragment precedes a partial-extent nd2nz into the same fragment and the
   nd2nz's source chain is rooted at a reinterpret_cast whose static shape
   exactly covers the fragment's ND extent, the transfer is retargeted to
   the full source view and the full fragment and the fill is dropped.
   Sound for any runtime dims under the ttadapter padded-GM-layout ABI.
4. **Shape-aware redundant-fill elimination** — a dynamic write extent is
   provably the whole buffer dimension when its defining chain has the
   clamp form min(a+C, max(a,K)) - a = C with a's range bounded by the
   enclosing loop's static bounds and K >= a_hi + C.  With the proof, a
   covering full-extent write supersedes the fill.
5. **Orphaned sync-only region removal** — a sync op whose guarded device
   op was erased this run is orphaned and removable (guard direction:
   preceding for pipe_barrier/sync_block_set, following for
   set_flag/wait_flag/sync_block_wait); an scf.if containing only
   orphaned syncs, dead views and marked device ops erases whole.

Also included (commit 1, from the fix branch): bishengir-opt
Ascend950-target handling — a5BinaryAvailable guard with a generic-pipeline
fallback that carries --target into the module (aggregate
Ascend950 -> Ascend950PR_950z), so target-flagged opt invocations work
without the bishengir-opt-a5 companion binary; plus the SplitMixKernel
stub-out-operand fallback and the SCF bufferization copy-before-write
guards.

## How it was derived and validated

The patterns come from a gated agent-editing lineage on a real kernel
(pd1972): an editing agent applied candidate optimizations at pass
boundaries, a sync gate rejected unsound edits live, and every accepted
edit was replayed through the remaining pipeline, compiled, and validated
on device.  The five classes above reproduce all of the agent's accepted
edits automatically:

- DCE-parity (canonicalize + symbol-dce after the pass vs the agent's
  hand-cleaned state): ours 48,437 chars vs the agent's 48,484 on the
  validation kernel.
- Device .text: -92 bytes vs the un-passed baseline (-1.4 %), matching
  the agent's manual class amounts.
- All objects validate on device (Ascend950PR, CANN 9.3.0) at M=32 and
  M=512 (the shape-generality of the s124 proof confirmed at a 16x
  different launch shape).
- Never slower in any measured window; the agent's manual lineage of the
  same edits measured ~4-5 % in a verified-stable window
  (launch-overhead-dominated at this shape, so the margin is
  ratio-invariant).

## Commits

1. `Port fix/opt-replay-target-and-splitmix to feature/mcf-dev`
2. `ave-late-optimize: agent-derived LICM-lite, dead fill-call and uncalled-func cleanup`
3. `ave-late-optimize: sound fill-elimination (closure-never-read) and cleanup`
4. `ave-late-optimize: paired widen-and-drop rewrite for partial DMA over pre-zeroed fragments`
5. `ave-late-optimize: shape-aware redundant-fill elimination (the s124 class)`
6. `ave-late-optimize: orphaned sync-only region removal (the coupled-removal port)`

## Test plan

- `ninja -C build bin/bishengir-opt` — builds clean on the Ascend upstream
  head (4ec6eddc5, rebased across the 106 upstream commits that the
  excelsior mirror lacked).
- `bishengir-opt <module> -ave-late-optimize` on the validation kernel's
  step-142/step-148 states: reproduces the documented op-count reductions
  (calls 11->10, funcs 10->9, vbrc 3->0, barriers 6->3, flag pairs
  37->34, tail ifs 9->6).
- Full evidence trail: research/opt-replay/REPORT-pd1972-compiler-integration.md
  in BonZerka/ascend-npu-optimization-research (13 sections: derivation,
  soundness arguments, DCE-parity, device validation, bench protocol).
