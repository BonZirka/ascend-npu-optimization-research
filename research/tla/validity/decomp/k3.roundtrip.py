"""Auto-lifted TLA kernel (lift_ave_to_tla.py, structural mode).
Source: the bishengir state after AVE lowering.
The AIC/AIV schedulers merged into one @tla.jit kernel with
tla.scope.cube()/tla.scope.simd() blocks; the outlined SIMD VF
functions are inlined at their call sites as scope regions.
LIFT-GAP comments mark what the lifter could not translate."""
import triton
import triton.language as tl
import triton.language.extra.tla as tla


@tla.jit
def kernel(arg0, arg1, arg2, arg3, arg4, arg5, arg6, arg7, arg8, arg9, arg10, arg11):
    # ===== SIMD side (lifted from @k3_mmad) =====
    with tla.scope.simd():
            vc0 = 0
            vc32 = 32
            vc16 = 16
            vtrue = True
            with tla.scope.cube():  # scope.region (core type patched on close)
                vreinterpret_cast = tla.view(arg2, shape=[16, 32], strides=[32, 1], offsets=[0, vc0])
                vreinterpret_cast_0 = tla.view(arg3, shape=[32, 16], strides=[16, 1], offsets=[0, vc0])
                valloc = tla.alloc_buffer([16, 32], tl.float16, space="ub")  # was memref.alloc
                valloc_1 = tla.alloc_buffer([32, 16], tl.float16, space="ub")  # was memref.alloc
                tla.copy(vreinterpret_cast, valloc)  # was hivm.hir.nd2nz (nd2nz)
                tla.copy(vreinterpret_cast_0, valloc_1)  # was hivm.hir.nd2nz (nd2nz)
                valloc_2 = tla.alloc_buffer([16, 16], tl.float32, space="ub")  # was memref.alloc
                tla.cube.mmad(valloc, valloc_1, valloc_2, clear_accum=vtrue)  # was hivm.hir.mmadL1 (cube matmul)
            pass  # early return elided (triton constraint)

