"""Hand-written ground-truth TLA kernels for validity checking.

Each kernel is compiled offline (no device run) and its generated IR is
dumped for comparison against the driver-pipeline IR patterns in
state-130.mlir.
"""

import triton
import triton.language as tl
import triton.language.extra.tla as tla


@tla.jit
def k1_vadd(arg0, arg1, arg2, arg3):
    """GM -> UB (DMA), vadd in vector registers, UB -> GM (DMA)."""
    with tla.scope.simd():
        x = tla.view(arg0, shape=[64], strides=[1], offsets=[0],
                     space="gm")
        y = tla.view(arg1, shape=[64], strides=[1], offsets=[0],
                     space="gm")
        o = tla.view(arg2, shape=[64], strides=[1], offsets=[0],
                     space="gm")
        xb = tla.alloc_buffer([64], tl.float32, space="ub")
        yb = tla.alloc_buffer([64], tl.float32, space="ub")
        ob = tla.alloc_buffer([64], tl.float32, space="ub")
        tla.copy(x, xb)
        tla.copy(y, yb)
        tla.sync.set_flag(tla.sync.PIPE.MTE2, tla.sync.PIPE.V, 0)
        tla.sync.wait_flag(tla.sync.PIPE.MTE2, tla.sync.PIPE.V, 0)
        xv = tla.simd.vlds(xb, [0])
        yv = tla.simd.vlds(yb, [0])
        zv = tla.simd.vadd(xv, yv)
        tla.sync.set_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE3, 0)
        tla.sync.wait_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE3, 0)
        tla.simd.vsts(ob, [0], zv)
        tla.copy(ob, o)


@tla.jit
def k2_scale(arg0, arg1, arg2, arg3):
    """Scalar broadcast + vmul; the scalar flag bookkeeping pattern."""
    with tla.scope.simd():
        x = tla.view(arg0, shape=[256], strides=[1], offsets=[0],
                     space="gm")
        o = tla.view(arg1, shape=[256], strides=[1], offsets=[0],
                     space="gm")
        b = tla.alloc_buffer([256], tl.float32, space="ub")
        tla.copy(x, b)
        tla.sync.set_flag(tla.sync.PIPE.MTE2, tla.sync.PIPE.V, 0)
        tla.sync.wait_flag(tla.sync.PIPE.MTE2, tla.sync.PIPE.V, 0)
        v = tla.simd.vlds(b, [0])
        c = tla.simd.vdup(2.0, tl.float32)
        r = tla.simd.vmul(v, c)
        tla.sync.set_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE3, 0)
        tla.sync.wait_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE3, 0)
        tla.simd.vsts(b, [0], r)
        tla.copy(b, o)


@tla.jit
def k3_mmad(arg0, arg1, arg2, arg3):
    """L1 staging + cube mmad into L0C (mini GEMM shape 16x32 @ 32x16)."""
    with tla.scope.cube():
        a_gm = tla.view(arg0, shape=[16, 32], strides=[32, 1],
                        offsets=[0, 0], space="gm")
        b_gm = tla.view(arg1, shape=[32, 16], strides=[16, 1],
                        offsets=[0, 0], space="gm")
        a = tla.alloc_buffer([16, 32], tl.float16, space="l1")
        b = tla.alloc_buffer([32, 16], tl.float16, space="l1")
        tla.copy(a_gm, a)
        tla.copy(b_gm, b)
        acc = tla.alloc_buffer([16, 16], tl.float32, space="l0c")
        tla.cube.mmad(a, b, acc, clear_accum=True)
