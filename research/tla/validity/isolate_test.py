import triton
import triton.language as tl
import triton.language.extra.tla as tla


@tla.jit
def t1(arg0, arg1, arg2, M, N, K):
    with tla.scope.cube():
        acc = tla.alloc_buffer([16, 32], tl.float32, space="l0c")
        pid = tl.program_id(0)
        off = pid * 16
        v = tla.view(arg0, shape=[16, 32], strides=[K, 1],
                     offsets=[off, 0], space="gm")
        l1 = tla.alloc_buffer([16, 32], tl.float16, space="l1")
        tla.load_gm_to_l1(v, l1)


@tla.jit
def t2(arg0, arg1, arg2, M, N, K):
    with tla.scope.cube():
        acc = tla.alloc_buffer([16, 32], tl.float32, space="l0c")
        pid = tl.program_id(0)
        off = pid * 16
        v = tla.view(arg0, shape=[16, 32], strides=[K, 1],
                     offsets=[off, 0], space="gm")
        l1 = tla.alloc_buffer([16, 32], tl.float16, space="l1")
        tla.load_gm_to_l1(v, l1)
        for k in range(0, K, 32):
            v2 = tla.view(arg0, shape=[16, 32], strides=[K, 1],
                          offsets=[off, k], space="gm")
            l1b = tla.alloc_buffer([16, 32], tl.float16, space="l1")
            tla.load_gm_to_l1(v2, l1b)


@tla.jit
def t3(arg0, arg1, arg2, M, N, K):
    with tla.scope.cube():
        acc = tla.alloc_buffer([16, 32], tl.float32, space="l0c")
        v = tla.view(arg0, shape=[16, 32], strides=[K, 1],
                     offsets=[0, 0], space="gm")
        l1 = tla.alloc_buffer([16, 32], tl.float16, space="l1")
        tla.load_gm_to_l1(v, l1)


@tla.jit
def t4(arg0, arg1, arg2, M, N, K):
    with tla.scope.cube():
        acc = tla.alloc_buffer([16, 32], tl.float32, space="l0c")
        pid = tl.program_id(0)
        v = tla.view(arg0, shape=[16, 32], strides=[K, 1],
                     offsets=[pid, 0], space="gm")
        l1 = tla.alloc_buffer([16, 32], tl.float16, space="l1")
        tla.load_gm_to_l1(v, l1)


@tla.jit
def t5(arg0, arg1, arg2, M: tl.constexpr, N: tl.constexpr, K: tl.constexpr):
    with tla.scope.cube():
        acc = tla.alloc_buffer([16, 32], tl.float32, space="l0c")
        v = tla.view(arg0, shape=[16, 32], strides=[K, 1],
                     offsets=[0, 0], space="gm")
        l1 = tla.alloc_buffer([16, 32], tl.float16, space="l1")
        tla.load_gm_to_l1(v, l1)


@tla.jit
def t6(arg0, arg1, arg2, M: tl.constexpr, N: tl.constexpr, K: tl.constexpr):
    with tla.scope.cube():
        acc = tla.alloc_buffer([16, 32], tl.float32, space="l0c")
        pid = tl.program_id(0)
        v = tla.view(arg0, shape=[16, 32], strides=[K, 1],
                     offsets=[pid * 16, 0], space="gm")
        l1 = tla.alloc_buffer([16, 32], tl.float16, space="l1")
        tla.load_gm_to_l1(v, l1)


@tla.jit
def t7(arg0, arg1, arg2, M: tl.constexpr, N: tl.constexpr, K: tl.constexpr):
    with tla.scope.cube():
        acc = tla.alloc_buffer([16, 32], tl.float32, space="l0c")
        pid = tl.program_id(0)
        for k in range(0, K, 32):
            v = tla.view(arg0, shape=[16, 32], strides=[K, 1],
                         offsets=[pid * 16, k], space="gm")
            l1 = tla.alloc_buffer([16, 32], tl.float16, space="l1")
            tla.load_gm_to_l1(v, l1)


@tla.jit
def t8(arg0, arg1, arg2, M: tl.constexpr, N: tl.constexpr, K: tl.constexpr):
    with tla.scope.cube():
        acc = tla.alloc_buffer([16, 32], tl.float32, space="l0c")
        pid = tl.program_id(0)
        v = tla.view(arg0, shape=[16, 32], strides=[K, 1],
                     offsets=[pid * 16, 0], space="gm")
        l1 = tla.alloc_buffer([16, 32], tl.float16, space="l1")
        tla.load_gm_to_l1(v, l1)
        vg = tla.view(arg1, shape=[32, 32], strides=[N, 1],
                      offsets=[0, 0], space="gm")
        l1b = tla.alloc_buffer([32, 32], tl.float16, space="l1")
        tla.load_gm_to_l1(vg, l1b)
        tla.cube.mmad(l1, l1b, acc, clear_accum=False)


@tla.jit
def t9(arg0, arg1, arg2, M: tl.constexpr, N: tl.constexpr, K: tl.constexpr):
    with tla.scope.cube():
        acc = tla.alloc_buffer([16, 32], tl.float32, space="l0c")
        pid = tl.program_id(0)
        v = tla.view(arg0, shape=[16, 32], strides=[K, 1],
                     offsets=[pid * 16, 0], space="gm")
        l1 = tla.alloc_buffer([16, 32], tl.float16, space="l1")
        tla.load_gm_to_l1(v, l1)
        cg = tla.view(arg2, shape=[16, 32], strides=[N, 1],
                      offsets=[pid * 16, 0], space="gm")
        tla.store_l0c_to_gm(acc, cg)


from triton.language.extra.tla.jit import TLASTSource
@tla.jit
def t10(arg0, arg1, arg2, M: tl.constexpr, N: tl.constexpr, K: tl.constexpr):
    vc16_i32 = 16
    vc32_i32 = 32
    vc0_i32 = 0
    vcst = 0.0
    with tla.scope.cube():
        v1 = tla.alloc_buffer([16, 32], tl.float32, space="l0c")  # acc init (was linalg.fill)
        v2 = tl.program_id(0)   # was %arg11 (the hoisted grid arg)
        v3 = tl.program_id(1)   # was %arg12 (the hoisted grid arg)
        v4 = v2
        v5 = arg5
        v6 = (v4 * v5)
        varg15 = v1  # iter_args binding
        for varg14 in range(vc0_i32, arg5 + 1, vc32_i32):
            v12 = varg14
            v13 = (v6 + v12)
            vreinterpret_cast_0_gm = tla.view(arg0, shape=[16, 32], strides=[v5, 1], offsets=[v4, v12], space="gm")
            valloc = tla.alloc_buffer([16, 32], tl.float16, space="l1")
            v14 = valloc
            v15 = arg4
            v16 = (v12 * v15)
            v17 = v3
            v18 = (v16 + v17)
            vreinterpret_cast_1_gm = tla.view(arg1, shape=[32, 32], strides=[v15, 1], offsets=[v12, v17], space="gm")
            valloc_2 = tla.alloc_buffer([32, 32], tl.float16, space="l1")
            v19 = valloc_2
            tla.cube.mmad(v14, v19, varg15, clear_accum=False)  # was linalg.matmul
            v21 = varg15  # the addf folded into the mmad
        v7 = v21  # the loop result
        v8 = arg4
        v9 = (v4 * v8)
        v10 = v3
        v11 = (v9 + v10)
        vreinterpret_cast_gm = tla.view(arg2, shape=[16, 32], strides=[v8, 1], offsets=[v4, v10], space="gm")
        tla.store_l0c_to_gm(v7, vreinterpret_cast_gm)  # was the C-store
        # SKIP: return




