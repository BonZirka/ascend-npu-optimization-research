"""Auto-generated from ttadapter MLIR (ttadapter_to_tla.py)."""
import triton
import triton.language as tl
import triton.language.extra.tla as tla


@tla.jit
def probe_pxor(arg0):
# SIG: {"arg0": "*fp32"}
    vc0 = 0
    vc2_i32 = 2
    vcst = 2.0
    with tla.scope.simd():
        valloc = tla.alloc_buffer([64], tl.float32, space="ub")
        valloc_0 = tla.alloc_buffer([64], tl.int32, space="ub")
        vres = tla.simd.vlds(valloc, [vc0])
        vres_1 = tla.simd.vlds(valloc_0, [vc0])
        v0 = None  # was ave.hir.pge <ALL>
        v1 = tla.simd.vdup(vcst, tl.float32, mask=v0)
        v2 = None  # was ave.hir.pge <ALL>
        v3 = tla.simd.vcmp(vres, v1, mask=v2, op=tla.simd.CMP.LT)
        v4 = None  # was ave.hir.pge <ALL>
        v5 = tla.simd.vdup(vc2_i32, tl.int32, mask=v4)
        v6 = None  # was ave.hir.pge <ALL>
        v7 = tla.simd.vcmp(vres_1, v5, mask=v6, op=tla.simd.CMP.LT)
        v8 = None  # was ave.hir.pge <ALL>
        v9 = tla.simd.pxor(v3, v7)
        v10 = tla.simd.vsel(v9, vres, mask=vres)
        v11 = None  # was ave.hir.pge <ALL>
        tla.simd.vsts(valloc, [vc0], v10, mask=v11)

