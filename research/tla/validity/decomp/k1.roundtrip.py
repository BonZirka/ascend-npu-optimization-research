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
    # ===== SIMD side (lifted from @k1_vadd) =====
    with tla.scope.simd():
            vc0 = 0
            with tla.scope.simd():  # scope.region (core type patched on close)
                vreinterpret_cast = tla.view(arg2, shape=[64], strides=[1], offsets=[vc0])
                vreinterpret_cast_0 = tla.view(arg3, shape=[64], strides=[1], offsets=[vc0])
                vreinterpret_cast_1 = tla.view(arg4, shape=[64], strides=[1], offsets=[vc0])
                valloc = tla.alloc_buffer([64], tl.float32, space="ub")  # was memref.alloc
                valloc_2 = tla.alloc_buffer([64], tl.float32, space="ub")  # was memref.alloc
                valloc_3 = tla.alloc_buffer([64], tl.float32, space="ub")  # was memref.alloc
                tla.copy(vreinterpret_cast, valloc)  # pad-note; was hivm.hir.load (DMA)
                tla.copy(vreinterpret_cast_0, valloc_2)  # pad-note; was hivm.hir.load (DMA)
                tla.sync.set_flag(tla.sync.PIPE.PIPE_MTE2, tla.sync.PIPE.PIPE_V, 0)  # was hivm.hir.set_flag
                tla.sync.wait_flag(tla.sync.PIPE.PIPE_MTE2, tla.sync.PIPE.PIPE_V, 0)  # was hivm.hir.wait_flag
                vres = tla.simd.vlds(valloc, [vc0])
                vres_4 = tla.simd.vlds(valloc_2, [vc0])
                v0 = None  # was ave.hir.pge <ALL> over 64 lanes
                v1 = tla.simd.vadd(vres, vres_4, mask=v0)
                tla.sync.set_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE3, 0)  # was hivm.hir.set_flag
                tla.sync.wait_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE3, 0)  # was hivm.hir.wait_flag
                v2 = None  # was ave.hir.pge <ALL> over 64 lanes
                tla.simd.vsts(valloc_3, [vc0], v1, mask=v2)
                tla.copy(valloc_3, vreinterpret_cast_1)  # pad-note; was hivm.hir.store (DMA)
            pass  # early return elided (triton constraint)

