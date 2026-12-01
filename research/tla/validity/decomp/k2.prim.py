"""Auto-generated from ttadapter MLIR (ttadapter_to_tla.py)."""
import triton
import triton.language as tl
import triton.language.extra.tla as tla


@tla.jit
def k2_scale(arg0, arg1, arg2, arg3):
# SIG: {"0": "*f32", "1": "*f32", "2": "*f32", "3": "*f32"}
    vc0 = 0
    vcst = 2.0
    with tla.scope.simd():
        vreinterpret_cast = tla.view(arg0, shape=[256], strides=[1], offsets=[vc0])
        vreinterpret_cast_0 = tla.view(arg1, shape=[256], strides=[1], offsets=[vc0])
        valloc = tla.alloc_buffer([256], tl.float32, space="ub")
        tla.copy(vreinterpret_cast, valloc)  # was hivm.hir.load
        tla.sync.set_flag(tla.sync.PIPE.PIPE_MTE2, tla.sync.PIPE.PIPE_V, 0)
        tla.sync.wait_flag(tla.sync.PIPE.PIPE_MTE2, tla.sync.PIPE.PIPE_V, 0)
        vres = tla.simd.vlds(valloc, [vc0])
        v0 = None  # was ave.hir.pge <ALL>
        v1 = tla.simd.vdup(vcst, tl.float32, mask=v0)
        v2 = None  # was ave.hir.pge <ALL>
        v3 = tla.simd.vmul(vres, v1, mask=v2)
        tla.sync.set_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE3, 0)
        tla.sync.wait_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE3, 0)
        v4 = None  # was ave.hir.pge <ALL>
        tla.simd.vsts(valloc, [vc0], v3, mask=v4)
        tla.copy(valloc, vreinterpret_cast_0)  # was hivm.hir.store

