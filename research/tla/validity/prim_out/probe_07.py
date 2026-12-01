"""Auto-generated from ttadapter MLIR (ttadapter_to_tla.py)."""
import triton
import triton.language as tl
import triton.language.extra.tla as tla


@tla.jit
def probe_tail_mask(arg0):
# SIG: {"arg0": "*fp32"}
    vc0 = 0
    vc2_i32 = 2
    vc0_i32 = 0
    with tla.scope.simd():
        valloc = tla.alloc_buffer([64], tl.float32, space="ub")
        v0 = tla.simd.vci(vc0_i32)
        v1 = None  # was ave.hir.pge <ALL>
        v2 = tla.simd.vdup(vc2_i32, tl.int32, mask=v1)
        v3 = None  # was ave.hir.pge <ALL>
        v4 = tla.simd.vcmp(v0, v2, mask=v3, op=tla.simd.CMP.ULT)
        v5 = None  # was ave.hir.pge <ALL>
        tla.simd.vsts(valloc, [vc0], v4, mask=v5)

