"""Auto-generated from ttadapter MLIR (ttadapter_to_tla.py)."""
import triton
import triton.language as tl
import triton.language.extra.tla as tla


@tla.jit
def probe_pnot(arg0):
# SIG: {"arg0": "*fp32"}
    vc0 = 0
    vcst = 2.0
    with tla.scope.simd():
        valloc = tla.alloc_buffer([64], tl.float32, space="ub")
        vres = tla.simd.vlds(valloc, [vc0])
        v0 = None  # was ave.hir.pge <ALL>
        v1 = tla.simd.vdup(vcst, tl.float32, mask=v0)
        v2 = None  # was ave.hir.pge <ALL>
        v3 = tla.simd.vcmp(vres, v1, mask=v2, op=tla.simd.CMP.LT)
        v4 = None  # was ave.hir.pge <ALL>
        v5 = tla.simd.pnot(v3)
        v6 = tla.simd.vsel(v5, vres, mask=vres)
        v7 = None  # was ave.hir.pge <ALL>
        tla.simd.vsts(valloc, [vc0], v6, mask=v7)

