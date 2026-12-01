"""Auto-generated from ttadapter MLIR (ttadapter_to_tla.py)."""
import triton
import triton.language as tl
import triton.language.extra.tla as tla


@tla.jit
def k3_mmad(arg0, arg1, arg2, arg3):
# SIG: {"0": "*f16", "1": "*f16", "2": "*f32", "3": "i32"}
    vc0 = 0
    vc32 = 32
    vc16 = 16
    vtrue = True
    with tla.scope.cube():
        vreinterpret_cast = tla.view(arg0, shape=[16, 32], strides=[32, 1], offsets=[0, vc0])
        vreinterpret_cast_0 = tla.view(arg1, shape=[32, 16], strides=[16, 1], offsets=[0, vc0])
        valloc = tla.alloc_buffer([16, 32], tl.float16, space="l1")
        valloc_1 = tla.alloc_buffer([32, 16], tl.float16, space="l1")
        tla.copy(vreinterpret_cast, valloc)  # was hivm.hir.nd2nz
        tla.copy(vreinterpret_cast_0, valloc_1)  # was hivm.hir.nd2nz
        valloc_2 = tla.alloc_buffer([16, 16], tl.float32, space="l0c")
        tla.cube.mmad(valloc, valloc_1, valloc_2, clear_accum=vtrue)
