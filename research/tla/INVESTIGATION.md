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
