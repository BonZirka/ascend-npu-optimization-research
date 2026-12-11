# PD-1972 seq3: the agent’s actual edits

Extracted on 2026-12-12 from `experiments/pd1972-gated-lineage-final.aof` with the framework’s `archive.unpack` and `CheckpointStore` APIs. This is a source-artifact audit, not a fresh compilation, device run or equivalence proof. The original report is unchanged.

**Semantic follow-up:** [bounds, memory and speculation review](semantic-review/README.md) finds an unreported A-row limit change (32 to 128) and states the additional contract needed for the scalar-load hoist. The normal fixture does not exercise the expanded-launch counterexample.

The archive has 15 checkpoints. Accepted edits are s124, s142, s148 and s156; s152 was not accepted. The final recorded object SHA-256 is `ffcc7409396ae2d1d3ebaa52e22a66be820dfd3ed2f10403370663077bc550b3`. All exported accepted modules match their session’s final `write_file` content exactly. Raw exports retain original whitespace; transcript prefixes may end partway through an IR line. `CheckpointStore` checks each stored object’s content hash on read.

## Evidence boundary

The archive stores full accepted modules and session transcripts, but **does not store a complete pre-edit module or `changes.diff` for each sequential session**. Its `read_file` results are truncated to 20,000 characters. Comparing a later accepted module to its genuine checkpoint would conflate the current edit, earlier accepted edits and intervening compiler passes.

For s124, the full genuine checkpoint is the initial unedited input and its prefix matches the first session read. A full before/after diff is therefore available. For s142, the entire AIC function occurs before the transcript cutoff, so its function-level diff is exact. Later AIV changes are described below using full accepted modules and explicitly attributed session claims; their complete per-edit diffs cannot be reconstructed independently from this archive.

## s124 — delete one overwritten UB zero-fill call

**Verified actual patch:** [full diff](s124.diff), [before](s124.before.mlir), [accepted module](s124.after.mlir). Apart from adding the final newline, the entire file differs by one removed call:

```diff
-func.call @n6_pd1972_combination_kernel_mix_aiv_fused_1_outlined_vf_0(%110) {hivm.vector_function, no_inline} : (memref<8x16xf32, #hivm.address_space<ub>>) -> ()
```

The destination is an `8x16xf32` UB staging buffer at offset 3744. The retained code creates its subview, waits on the FIX/VECTOR synchronization and copies from the buffer at offset 3232 into it before invoking the reduction helper. The session argues that the dynamic width is always 16 for the captured N-tile loop (`arg13` runs 0 through 7), so the fill is fully overwritten. That is the agent’s correctness argument; no new formal proof is claimed here.

**Correction to the report:** the agent did not flatten/restructure the accumulator loop or hoist its broadcast at s124. It deleted a call to a zero-fill helper, leaving the helper definition present. A larger downstream change cannot be described as a direct loop rewrite by this agent session. The record reports a changed object (`82bc13bd91eafe6c`).

## s142 — specialize full-tile shapes and remove dead guarded fills

**Verified AIC patch:** [function-level diff](s142.aic.diff), [actual function before](s142.aic.before.mlir), [actual function after](s142.aic.after.mlir). [Full accepted module](s142.after.mlir).

The actual AIC changes remove three conditional `vbrc` zero-fill blocks, their local SET/WAIT/barrier operations, clamp/predicate calculations and identity view chains. The existing `nd2nz` transfers are changed from dynamic views to static `32x16` GM and `2x2x16x8` CBUF operands. A dead intermediate counter store is also removed. The session’s argument is that these tiles are always full, so the fill branches are never executed for this captured specialization.

One of the removed blocks, verbatim from the session’s input:

```mlir
          %cast_3 = memref.cast %subview_2 : memref<?x2x16x8xf32, strided<[256, 128, 8, 1]>, #hivm.address_space<cbuf>> to memref<?x?x16x8xf32, strided<[256, 128, 8, 1]>, #hivm.address_space<cbuf>>
          scf.if %37 {
            hivm.hir.set_flag[<PIPE_MTE1>, <PIPE_MTE2>, <EVENT_ID0>]
            %collapse_shape = memref.collapse_shape %27 [[0, 1, 2, 3]] : memref<2x2x16x8xf32, #hivm.address_space<cbuf>> into memref<512xf32, #hivm.address_space<cbuf>>
            hivm.hir.wait_flag[<PIPE_MTE1>, <PIPE_MTE2>, <EVENT_ID0>]
            hivm.hir.vbrc ins(%cst : f32) outs(%collapse_shape : memref<512xf32, #hivm.address_space<cbuf>>)
            hivm.hir.pipe_barrier[<PIPE_MTE2>]
          } {hivm.unlikely_condition}
```

**Additional verified change, omitted from the agent’s summary:** two control-register writes were inserted inside the eight-iteration AIC N-tile loop, in addition to the pair already present in the outer loop:

```mlir
        scf.for %arg13 = %c0_i32 to %c8_i32 step %c1_i32  : i32 {
          hivm.hir.set_ctrl false at ctrl[60]
          hivm.hir.set_ctrl true at ctrl[48]
          %8 = memref.load %alloca[%c0] : memref<1xi64>
```

The session says the `set_ctrl` sequence was unchanged, but the exact AIC diff shows these extra instructions. Their necessity and effect have not been established by this inspection. The [follow-up control-bit investigation](ctrl-study/README.md) identifies their meaning, explains the existing dominating configuration and supplies an untested isolated ablation. The measured result therefore cannot be attributed solely to the advertised fill/shape cleanup without reviewing them.

For the AIV function, the session additionally claims constant-folded bounds, static load/subview widths, a simpler condition, a dead-store deletion and a static `8x16` copy. Its full accepted code is available; its complete pre-edit AIV body lies beyond the transcript cutoff. The accepted record reports object `2ca1dcb40f914b3a` and a `coupled` sync-gate verdict.

**Correction to the report:** the direct source edit removes guarded `hivm.hir.vbrc` blocks and specializes the existing DMA shapes; it does not directly delete a call to `set_l1_2d_float`. A missing helper in final lowered IR may be the downstream consequence. No new padding dataflow is established by this inspection.

## s148 — hoist a scalar GM load and its view

[Full accepted module](s148.after.mlir), lines 339–341, verbatim:

```mlir
    %reinterpret_cast = memref.reinterpret_cast %arg3 to offset: [0], sizes: [1], strides: [1] : memref<?xf32, #hivm.address_space<gm>> to memref<1xf32, strided<[1]>, #hivm.address_space<gm>>
    %24 = memref.load %reinterpret_cast[%c0] : memref<1xf32, strided<[1]>, #hivm.address_space<gm>>
    scf.for %arg12 = %5 to %3 step %c28_i32  : i32 {
```

The accepted module places the scalar load before the outer AIV loop. The session says these two operations were moved out of the guarded loop body; the earlier s142 accepted snapshot contains them inside that body. Intervening compiler passes renumber aliases/SSA values, and the complete s148 pre-edit AIV body is not recorded, so this export does not manufacture a byte-exact per-edit diff.

**Correction to the report:** this is a **GM** load (`#hivm.address_space<gm>`), not a scalar UB load. The recorded object becomes `ffcc7409396ae2d1`.

## s156 — remove an unused helper and write-only counter bookkeeping

[Full accepted module](s156.after.mlir). The full session claim is preserved in [session-claims-and-feedback.json](session-claims-and-feedback.json).

The session says it removed both the uncalled `n6_pd1972_combination_kernel_mix_aiv_fused_1_outlined_vf_0` definition and the AIV loop’s write-only `normalize_matmul_counter` alloca plus its initialization/increments. The accepted module has neither that function nor an AIV `normalize_matmul_counter`; the AIC counter remains. The complete s156 pre-edit AIV body is beyond the transcript cutoff, so the exact deletion text is not independently recoverable here.

The object hash remains `ffcc7409396ae2d1`, identical to s148’s. Thus this accepted IR edit contributes no binary change in the recorded run. The report mentions only the unused function and omits the counter cleanup.

## s152 — rejected, outside the accepted lineage

The archived record is `accepted: false`, `proposal: null`, with two failed compile/gate attempts. The second reports increased WAIT-minus-SET imbalance in both a CUBE and a VECTOR group. Later writes exhausted the session without a recorded accepted candidate. It should not be described as a completed voluntary withdrawal. No `s152.mlir` accepted artifact exists.

## Reading the evidence through AOF

```python
from pathlib import Path
from aof import archive
from aof.checkpoints import CheckpointStore

archive.unpack(Path("experiments/pd1972-gated-lineage-final.aof"), Path("review-work"))
store = CheckpointStore(Path("review-work/checkpoints.sqlite3"))
store.history()
record = store.read_any("optchain/sequence/s124.json")
module = store.read_any("optchain/sequence/s124.mlir")  # bytes
transcript = store.read_any("optchain/sequence/s124-transcript.jsonl")
```

The runtime and compatible AOF installation are supplied by the reading machine. This inspection only unpacks and reads; it does not launch a compiler or NPU. [Checkpoint records](sequence-records.json), [full finish-tool claims and compiler feedback](session-claims-and-feedback.json), and [archive/key/hash provenance](provenance.json) accompany the source exports.
