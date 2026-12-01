"""Auto-generated from ttadapter MLIR (ttadapter_to_tla.py)."""
import triton
import triton.language as tl
import triton.language.extra.tla as tla


@tla.jit
def probe_vmula(arg0):
# SIG: {"arg0": "*fp32"}
    vc0 = 0
    with tla.scope.simd():
        valloc = tla.alloc_buffer([64], tl.float32, space="ub")
        vres = tla.simd.vlds(valloc, [vc0])
        v0 = None  # was ave.hir.pge <ALL>
        # SKIP: %1 = ave.hir.vmula %res, %res, %res, %0 : vector<64xf32>, vector<64xi1>
        v2 = None  # was ave.hir.pge <ALL>
        tla.simd.vsts(valloc, [vc0], v1, mask=v2)

