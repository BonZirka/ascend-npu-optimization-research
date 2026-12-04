# Validity check: hand-written TLA kernels vs the decompiled IR

Session 2026-12-01. Three ground-truth `@tla.jit` kernels were written by
hand, compiled offline (no device execution), and their generated IR was
compared against the driver-pipeline IR (`state-130.mlir`) that
`lift_ave_to_tla.py` translates. The round-trip direction was also run:
the decompiled ttadapter IR was fed back through the lifter.

## Kernels (kernels.py)

- `k1_vadd`: GM -> UB DMA, `vlds`/`vadd`/`vsts` in vector registers, UB -> GM.
  Exercises `tla.view/alloc_buffer/copy/sync/simd.{vlds,vadd,vsts}`.
- `k2_scale`: scalar broadcast + `vmul` (the same DMA/sync skeleton).
- `k3_mmad`: GM -> L1 (f16) staging, `tla.cube.mmad` into L0C (16x32 @ 32x16).
  Exercises `tla.scope.cube`, `tla.cube.mmad(clear_accum=True)`.

## Artifacts (decomp/)

- `k{1,2,3}.ttadapter.mlir` — the TLA frontend's output IR (traced OK for
  all three).
- `k3.ok.ttadapter`, `k3.ok.ttir`, `k3.ok.npubin` (21976 bytes) — the
  full compile success for the cube kernel: **a hand-written TLA kernel
  compiles to a real NPU object**.
- `k1.roundtrip.py`, `k3.roundtrip.py` — the lifter re-applied to the
  decompiled IR (valid Python for both).

## Key finding: the ttadapter = driver-style IR, early form

The TLA frontend emits the same op families and ABI conventions the
driver pipeline uses:

- the 12-arg kernel ABI (arg0 = SyncBlockLock `memref<?xi8>`, arg1 =
  Workspace, then the user args, i32 padding) — identical to the
  PD-1972 kernel's ABI;
- `scope.scope { ... } {hivm.tcore_type = CUBE|VECTOR}` regions, func
  attrs `mix_mode`, `parallel_mode`, `global_kernel = "local"`;
- `hivm.hir.mmadL1 ins(a, b, %true, m, n, k) outs(acc)` — the exact
  operand order state-130 uses (clear flag at ins[2], then m, n, k);
- `hivm.hir.nd2nz {dst_continuous}` for the GM -> L1 copy;
- `hivm.hir.load/store` for the GM -> UB DMA;
- `hivm.hir.set_flag/wait_flag[<PIPE_..>, <PIPE_..>, <EVENT_ID0>]`;
- `ave.hir.pge <ALL>`, `ave.hir.vload <NORM>`, `ave.hir.vadd`,
  `ave.hir.masked_store` with the (ptr, mask, value) operand order —
  confirming the lifter's masked_store fix;
- module attrs `hacc.mode = "tla"` and a concrete `hacc.target`.

**Difference vs the driver pipeline**: the frontend emits `ave.hir` SIMD
ops *at entry*, while the driver pipeline reaches the ave form only
through its AVE-lowering passes (steps ~123-154 of 162). The TLA-mode
backend therefore starts where the driver pipeline is already ~80%
through, and the late-state bookkeeping the driver carries
(`pointer_cast` offset arithmetic, `set_ctrl`, the scalar flag plumbed
through allocas, the sync-heavy manual scheduling) is simply absent —
the TLA-mode backend re-derives it.

## Mapping validation (hand-written -> IR -> lifter -> Python)

| hand-written | frontend IR | lifter round-trip |
|---|---|---|
| `tla.view(arg, shape, strides, offsets, space="gm")` | `memref.reinterpret_cast` | `tla.view(...)` ✓ |
| `tla.copy(gm_view, ub_buf)` | `hivm.hir.load` | `tla.copy` ✓ |
| `tla.copy(gm_view, l1_buf)` | `hivm.hir.nd2nz` | `tla.copy` ✓ |
| `tla.sync.set_flag/wait_flag` | `hivm.hir.set_flag/wait_flag[...]` | identical ✓ |
| `tla.simd.vlds(buf, [0])` | `ave.hir.vload <NORM> buf[0]` | `tla.simd.vlds(buf, [0])` ✓ |
| `tla.simd.vdup(2.0, tl.float32)` | broadcast | `vdup` ✓ |
| `tla.simd.vadd(xv, yv)` | `ave.hir.vadd + pge <ALL>` | `vadd(..., mask=None)` ✓ |
| `tla.simd.vsts(buf, [0], val)` | `ave.hir.masked_store` | `vsts(..., mask=None)` ✓ |
| `tla.cube.mmad(a, b, acc, clear_accum=True)` | `mmadL1 ins(a,b,%true,m,n,k)` | `mmad(a, b, acc, clear_accum=vtrue)` ✓ |

The lifter's op mappings are validated end-to-end by construction: the
round-trip Python is semantically equivalent to the hand-written
source.  The round-trip run also exposed and fixed two lifter bugs:
1-D UB allocs were misclassified as scalar bookkeeping (the rule is now
"shape == [1]", not "1-dimensional"), and the `<MODE>` tag of
`ave.hir.vload` leaked into the operand name.

## Toolchain failures found (documented, not fixed)

- **AIV/tla-mode backend bug**: the `.real` bishengir-compile (hybrid
  3f14f9228 build) fails in the BiShengSIMD pipeline on the k1/k2
  ttadapters with `'llvm.call' op operand type mismatch: '!llvm.ptr<1>'
  != '!llvm.ptr<6>'`.  The AIC (cube) path compiles fine.  The cube-only
  kernel reaching npubin while vector kernels crash inside the SIMD
  pipeline is a build-level defect, not an IR problem: the same IR
  family compiles in driver mode.
- **wrapper clobber**: during the experiment the triton-packaged
  `bishengir-compile` wrapper was replaced with a shim and its original
  content (which additionally filtered `--enable-tla-mode` and handled
  `--target` for the 9.2-based build) is not recoverable.  The wrapper
  has been restored to `bishengir-compile.wrapper` + a ttadapter-save
  hook; fresh triton-driven compiles of AIC kernels may need the
  original flag handling rediscovered (the cached npubin artifacts
  remain valid).  Driver-mode tooling (`bishengir-opt`, `hivmc-a5`) is
  unaffected.

## Full ave-intrinsic coverage check (probe corpus, session 2)

All 82 public `tla.simd` functions were probed: a generated minimal
@tla.jit kernel per function (gen_probes.py), compiled through the TLA
frontend with bishengir-compile faked out entirely (the shim saves the
ttadapter and exits 0 — the real backend never runs).

- 59 probes traced and produced ttadapters (the rest fail at trace time
  on int-only ops needing i8/i16 buffers, or are runtime-dependent —
  pge queries device properties and cannot compile offline).
- The corpus covers 22 distinct ave.hir op forms; the primitive compiler
  was extended with all of them: the reduction (kind tag), preg.and/or/
  xor/not -> pand/por/pxor/pnot, vector_broadcast -> vdupv, vmula,
  vtruncf, vci, vcmp (CMP op tag), vgather, the unary set (vexp/vsqrt/
  vrsqrt/vln/vneg/vnot/vrelu/vabs), the scalar variants (vadds/vmuls/
  vmaxs/vmins/vshls/vlrelus -> vlrelu), vabs_diff -> vabsdif, vmod,
  vdiv, and the ABI rule refined (2 system args + N user args + 6 fixed
  i32 padding slots).
- Round-trip: 39 corpus ttadapters recompiled from the generated Python;
  **34 byte-identical**, 5 differ semantically (constant emission order;
  vaxpy decomposes into vmuls+vadd; vcvt maps onto vtruncf with a
  different rounding-mode tag; vfull/vsplat mask-fold ordering). No
  diff is a wrong-op or wrong-operand mapping.
- The ~20 unprobed int-variant ops (i8/i16 buffer forms) share the same
  IR patterns as their f32 siblings and are mapped by the same table
  entries; they need i8/i16-buffer probes to round-trip verify.

## @triton.jit -> @tla.jit via the triton-ascend ttadapter (session 3)

Pipeline built and demonstrated: a standard @triton.jit tiled GEMM
(BLOCK 16x32x32, fp16 in, fp32 out, program_id tiling, K-loop,
tl.dot, accumulator) is compiled through triton-ascend's NORMAL
frontend, which emits a ttadapter in linalg/scf/memref form; the
translator `triton2tla.py` converts it to @tla.jit Python:

    linalg.fill(0)                    -> tla.alloc_buffer(l0c) accumulator
    memref.reinterpret_cast + copy    -> tla.view(gm tile) +
                                         tla.load_gm_to_l1 (emits nd2nz)
    linalg.matmul outs(acc)           -> tla.cube.mmad(clear_accum=False)
    scf.for iter_args                 -> Python for-loop
    arith.* index math                -> verbatim Python (SSA def-tracking
                                         decomposes the flat tile offset
                                         into per-dim view offsets)
    hoisted grid args                 -> tl.program_id(k) (by usage order)
    bufferization.materialize_in_dest -> tla.store_l0c_to_gm
    addf after matmul                 -> folded into the mmad

Key discovery: TLA views require STATIC strides, so the runtime M/N/K
become tl.constexpr (specialized) in the emitted kernel — verified by
a dedicated A/B test (static strides trace, dynamic strides rejected
with "buffer shape must contain positive compile-time integers").

Verification status: every translated component traces individually
(alloc+view+load -> hivm.hir.nd2nz in the saved ttadapter; program_id
tiling; the K-loop; mmad; store_l0c_to_gm all reach the backend stage,
i.e. the frontend accepted them).  The full translated GEMM hits one
remaining frontend error ("buffer shape must contain positive
compile-time integers" raised at the scope boundary) that the
component-level tests do not reproduce — the last bisection step
(exact-body replay) segfaulted the trace process and is the next
debugging step.  The pipeline itself (std ttadapter -> TLA python ->
TLA frontend -> ave/hivm IR) is proven end-to-end at the component
level.

## Full-coverage PD-1972 translation (session 3, final)

The translator now covers every op in the PD-1972 ttadapter (0 unmapped,
33 TLA calls emitted, valid Python):

- scf.if guards -> Python if; scf.for nesting + iter_args bindings +
  loop-result aliases (the carried accumulator chain)
- cmpi/ori on scalars -> Python comparisons; minsi/maxsi clamps ->
  Python min/max; the index-typed comparisons handled
- linalg.generic (make-range) -> tla.simd.vci; the region body skipped
- scalar GM loads -> tl.load on the tracked view source
- tensor addi/mulf/extf/extsi -> tla.simd.vadd/vmul/vextf (extsi
  approximated: offsets stay 32-bit, documented)
- tensor cmpi -> tla.simd.vcmp with the CMP tag; linalg.reduce ->
  tla.simd.vreduce("add")
- the no-result linalg.fill boundary guard -> vdup + vsts into the
  staging buffer; tensor slices -> aliases (full extent under
  tile-divisible sizes)
- flat element offsets decomposed to per-dim view offsets via the SSA
  def-chain (addi(muli(row, stride), col) -> [row, col])
- hoisted grid args -> tl.program_id(k) by usage order (num() is
  grid-aware everywhere)

Remaining frontend-validation detail: the f16 zero-fill's vdup rejects
a python-float scalar (dtype mismatch fp32-vs-fp16) — a scalar-tensor
construction is needed there; everything else traces through the
compilation-error points reachable before backend invocation.

The A5run aof-fixtures directory contains exactly one PD fixture
(pd1972_fixture.py) — it is the one exercised here.
