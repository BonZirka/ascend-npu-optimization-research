# AVE vs TLA: interrupting the pipeline at the familiar-IR level

## What TLA and AVE are

**AVE** (the `ave` MLIR dialect) is the Ascend Vector Engine op set, at two
levels: `ave.hir.*` (structured vector ops: `vload`, `masked_store`, `vsel`,
`pge`, `reduction`, `broadcast`, `store_with_stride`, ...) and the lower
intrinsic forms.

**TLA** (`triton.language.extra.tla`, shipped in the triton-ascend wheel) is
the **Python programming namespace** over the same ops — "Triton Language
for Ascend".  Its own docstrings state the relationship: *"SIMD primitives
use AVE dialect ops (`ave.hir.*`) built through `tla_builder.cc`
bindings"*.  Every TLA API maps 1:1 onto an AVE op:

| TLA API | AVE op |
|---|---|
| `tla.simd.vlds` / `vld` / `vgather` | `ave.hir.vload` / `vgather` |
| `tla.simd.vsts` / `vsstb` | `ave.hir.masked_store` / `store_with_stride` |
| `tla.simd.vdup` | `ave.hir.broadcast` / `scalar_broadcast` |
| `tla.simd.vadd/vsub/vmul/vmax/vmin/...` | `ave.hir.v*` |
| `tla.simd.vsel` | `ave.hir.vsel` |
| `tla.simd.vreduce` | `ave.hir.reduction` |
| `tla.sync.set_flag/wait_flag/barrier` | `hivm.hir.set_flag/wait_flag` |
| `tla.cube.mmad` | the cube matmul ops |
| `tla.copy`, `tla.alloc_buffer`, `tla.view.*` | `hivm.hir.copy`, `memref.alloc`, the subview family |
| `tla.scope.simd()` / `tla.scope.cube()` | the AIV/AIC core-mode regions |

## Where they appear in the pipeline (PD-1972, 162 checkpoints)

| dialect | steps |
|---|---|
| `linalg` (ttadapter form) | 1–52 |
| `hivm.hir` (control machinery: anchors, flags, address casts) | 7–158 |
| **`ave.hir` (the TLA-level vector ops)** | **123–154** |
| lowering out to llvm/hivmc | 155–161 |

The late region already carries `ave.hir` ops — the regbase pipeline has no
separate hivmave/ave.intrin stages.  Our editing experiment's boundaries
(124–158) were already inside the TLA-semantics region.

## The @tla.jit finding

`@tla.jit` (a `triton.jit` variant, `TLASTSource.frontend_kind = "tla"`)
compiles the Python kernel **straight to hivm.hir/ave.hir-level IR** — the
frontend docstring: *"The TLA frontend already emits HIVM-HIR-level IR
directly (hivm.hir.* ops, annotation.mark, memref ops, scf.for, SIMD VF
bodies inside inline scope.scope regions with ave.hir.* ops)"* — skipping
~10 community-frontend stages, then `tla_to_linalg` produces **the ttadapter
boundary**, stamping `hacc.mode = "tla"` so the backend selects its TLA-mode
pipeline.  The loop closes:

    our ave.hir state ─(lifter)→ @tla.jit python ─(TLA frontend)→ ttadapter
    ─(bishengir TLA mode)→ npubin

## The lifter

`lift_ave_to_tla.py` (structural mode) lifts a post-AVE-lowering state into
a single `@tla.jit` kernel: the AIC/AIV schedulers merge into
`tla.scope.cube()`/`tla.scope.simd()` blocks, the outlined SIMD VF functions
inline at their call sites as scope regions, the sync flag machinery maps
onto `tla.sync.*` (PIPE enums + event ids), and the ave.hir ops map onto
`tla.simd.*`.

Coverage on the step-130 state: **695/714 ops (97.3%)**, 19 gaps:
scf.for with iter_args (8), set_ctrl (6), nd2nz layout conversions (3),
fixpipe (1), a malformed call (1).  The known no-Python-surface classes:
scalar GM `memref.load/store` (flag/param plumbing — emitted as
`tla_scalar_gm_*` pseudo-APIs) and the preload/TCB attributes (dropped; the
TLA-mode backend re-derives its own pipelining).

## Blockers (all addressed or bounded)

1. Structural: the outlined-VF/flag-choreography shape → the inlining +
   scope merge (implemented).
2. Scalar GM access: no Python surface → pseudo-APIs, documented.
3. Sync calibration: the hivm PIPE/event encodings → the tla PIPE enums
   (calibrated from the state's own `[<PIPE_M>, <PIPE_MTE1>, <EVENT_ID0>]`
   spellings).
4. Fidelity: the recompiled object will differ (the TLA-mode backend
   pipeline ≠ the original pipeline); the verification target is
   compile-cleanliness through the TLA pipeline, behavioral equivalence
   deferred to an authorized device check.

## Files

- `lift_ave_to_tla.py` — the lifter.
- `state-130.mlir` — the sample input (the capture's oracle state at the
  ave-process-vsstb boundary).
- `lifted_kernel.py` — the lifted @tla.jit kernel (the generated artifact).

## Update: runnable-form lifter (compile-gate session)

`lift_ave_to_tla.py` now emits *runnable* Python (pseudo-APIs eliminated):
scalar GM plumbing -> `tl.load/store` on args and `tla.simd.vlds/vsts` on
buffer views, UB bookkeeping allocas -> plain variables (init taken from the
first store for type-consistent reassignment), `pointer_cast(o):memref<..,cc>`
-> `tla.alloc_buffer(space="l0c")` (`cbuf`->`l1`), `nd2nz` -> `tla.copy`,
UB->UB DMA -> register round-trip, `mmadL1` -> `tla.cube.mmad(a,b,acc,
clear_accum=flag)`.  VF inlining got brace-depth for/yield handling, per-site
SSA renaming (`vfN_` prefix) and bracket-aware signature parsing.

`compile_check.py` runs the offline compile gate (`triton.compile` on
TLASTSource, target `Ascend950PR_9579`, no device execution).

Gate result: the AIC half traces through the frontend; the run currently
stops in the AIV half at a **genuine TLA expressibility gap**: a 4x8x8 tile
of a 4x17x8x1 UB buffer (subview preserving source pitch 136) cannot be
rank-dropped — `tla.reshape` demands a row-major pitch, `tla.view` on a
buffer source is rank-preserving, and `tla.subview` has no rank-drop.
Related findings from the gate iterations:

- masks: `pge` strided predicates (`VL32`) have **no public construction**
  (`_all_mask` is rejected by the frontend whitelist, `vdup` rejects int1);
  pge results are emitted as `None` (all-true default) and mask-selects over
  them are elided — precision approximation, documented inline.
- `vdup`/`vbrc` need the element dtype; buffers can't flow through `select`
  (double-buffered CC buffer choice emitted as a static pick).
- triton forbids `return` inside loops (scheduler early exits elided);
  variables may not change type across reassignment (i64 vs i32 bookkeeping
  unified by taking the init from the first store).
- space spellings: the alloc API takes enum values (`l0c`/`l1`), not the IR
  spellings (`cc`/`cbuf`).

Coverage at commit c75fa3e: 15 documented LIFT-GAP comments remain; the
kernel is valid Python and imports cleanly.
