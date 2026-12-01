"""Auto-generated from ttadapter MLIR (ttadapter_to_tla.py)."""
import triton
import triton.language as tl
import triton.language.extra.tla as tla


@tla.jit
def probe_vreduce_min(arg0):
# SIG: {"arg0": "*fp32"}
    vc0 = 0
    with tla.scope.simd():
        valloc = tla.alloc_buffer([64], tl.float32, space="ub")
        vres = tla.simd.vlds(valloc, [vc0])
        v0 = None  # was ave.hir.pge <ALL>
        v1 = tla.simd.vmin(vres, vres, mask=v0)
        v2 = None  # was ave.hir.pge <ALL>
        v3 = tla.simd.vreduce(v1, "min", mask=v2)
        v4 = None  # was ave.hir.pge <ALL>
        v5 = tla.simd.vdupv(v3, mask=v4, pos=true)
        v6 = None  # was ave.hir.pge <ALL>
        tla.simd.vsts(valloc, [vc0], v5, mask=v6)

