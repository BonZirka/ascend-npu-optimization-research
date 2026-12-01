"""Auto-generated from ttadapter MLIR (ttadapter_to_tla.py)."""
import triton
import triton.language as tl
import triton.language.extra.tla as tla


@tla.jit
def probe_vaxpy(arg0):
# SIG: {"arg0": "*fp32"}
    vc0 = 0
    vcst = 2.0
    with tla.scope.simd():
        valloc = tla.alloc_buffer([64], tl.float32, space="ub")
        vres = tla.simd.vlds(valloc, [vc0])
        v0 = None  # was ave.hir.pge <ALL>
        v1 = None  # was ave.hir.pge <ALL>
        v2 = tla.simd.vmuls(vres, vcst, mask=v1)
        v3 = tla.simd.vadd(vres, v2, mask=v0)
        v4 = None  # was ave.hir.pge <ALL>
        tla.simd.vsts(valloc, [vc0], v3, mask=v4)

