"""Auto-generated from ttadapter MLIR (ttadapter_to_tla.py)."""
import triton
import triton.language as tl
import triton.language.extra.tla as tla


@tla.jit
def probe_vtruncf(arg0):
# SIG: {"arg0": "*fp32"}
    vc0 = 0
    with tla.scope.simd():
        valloc = tla.alloc_buffer([64], tl.float32, space="ub")
        vres = tla.simd.vlds(valloc, [vc0])
        v0 = None  # was ave.hir.pge <ALL>
        v1 = tla.simd.vtruncf(vres, tl.float16, mask=v0, part="part_even")
        v2 = None  # was ave.hir.pge <ALL>
        tla.simd.vsts(valloc, [vc0], v1, mask=v2)

