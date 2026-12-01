"""Auto-generated from ttadapter MLIR (ttadapter_to_tla.py)."""
import triton
import triton.language as tl
import triton.language.extra.tla as tla


@tla.jit
def k1_vadd(arg0, arg1, arg2, arg3):
# SIG: {"0": "*f32", "1": "*f32", "2": "*f32", "3": "*f32"}
    vc0 = 0
    with tla.scope.simd():
        vreinterpret_cast = tla.view(arg0, shape=[64], strides=[1], offsets=[vc0])
        vreinterpret_cast_0 = tla.view(arg1, shape=[64], strides=[1], offsets=[vc0])
        vreinterpret_cast_1 = tla.view(arg2, shape=[64], strides=[1], offsets=[vc0])
        valloc = tla.alloc_buffer([64], tl.float32, space="ub")
        valloc_2 = tla.alloc_buffer([64], tl.float32, space="ub")
        valloc_3 = tla.alloc_buffer([64], tl.float32, space="ub")
        tla.copy(vreinterpret_cast, valloc)  # was hivm.hir.load
        tla.copy(vreinterpret_cast_0, valloc_2)  # was hivm.hir.load
        tla.sync.set_flag(tla.sync.PIPE.PIPE_MTE2, tla.sync.PIPE.PIPE_V, 0)
        tla.sync.wait_flag(tla.sync.PIPE.PIPE_MTE2, tla.sync.PIPE.PIPE_V, 0)
        vres = tla.simd.vlds(valloc, [vc0])
        vres_4 = tla.simd.vlds(valloc_2, [vc0])
        v0 = None  # was ave.hir.pge <ALL>
        v1 = tla.simd.vadd(vres, vres_4, mask=v0)
        tla.sync.set_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE3, 0)
        tla.sync.wait_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE3, 0)
        v2 = None  # was ave.hir.pge <ALL>
        tla.simd.vsts(valloc_3, [vc0], v1, mask=v2)
        tla.copy(valloc_3, vreinterpret_cast_1)  # was hivm.hir.store

