"""Auto-generated from ttadapter MLIR (ttadapter_to_tla.py)."""
import triton
import triton.language as tl
import triton.language.extra.tla as tla


@tla.jit
def probe_vshls(arg0):
# SIG: {"arg0": "*fp32"}
    vc0 = 0
    vtrue = True
    vc2_i32 = 2
    with tla.scope.simd():
        valloc = tla.alloc_buffer([64], tl.int32, space="ub")
        vres = tla.simd.vlds(valloc, [vc0])
        v0 = None  # was ave.hir.pge <ALL>
        v1 = tla.simd.vdup(vc2_i32, tl.int32, mask=v0)
        v2 = None  # was ave.hir.pge <ALL>
        v3 = tla.simd.vcmp(vres, v1, mask=v2, op=tla.simd.CMP.LT)
        v4 = tla.simd.vshls(vres, vc2_i32, mask=v3)
        v5 = None  # was ave.hir.pge <ALL>
        tla.simd.vsts(valloc, [vc0], v4, mask=v5)

