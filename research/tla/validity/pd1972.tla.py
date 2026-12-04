"""Auto-translated from the triton-ascend ttadapter (triton2tla.py)."""
import triton
import triton.language as tl
import triton.language.extra.tla as tla


@tla.jit
def n6_pd1972_combination_kernel(arg0, arg1, arg2, arg3, arg4, arg5: tl.constexpr, arg6: tl.constexpr):
# SIG: {"arg0": "*fp16", "arg1": "*fp32", "arg2": "*fp16", "arg3": "*fp32", "arg4": "*fp32", "arg5": "i32", "arg6": "i32"}
    vc2_i32 = 2
    vc4_i32 = 4
    vc1_i32 = 1
    vc0_i32 = 0
    vc3_i32 = 3
    vcst = 0.0
    vcst_0 = 0.0
    vc32 = 32
    vc0 = 0
    vc64 = 64
    vc16 = 16
    vc16_i32 = 16
    vc32_i32 = 32
    with tla.scope.cube():
        v1 = tla.alloc_buffer([16, 16], tl.float32, space="l0c")  # acc init (was linalg.fill)
    with tla.scope.cube():
        v3 = tla.alloc_buffer([16], tl.float32, space="l0c")  # acc init (was linalg.fill)
    with tla.scope.cube():
        v5 = tla.alloc_buffer([16], tl.float32, space="l0c")  # acc init (was linalg.fill)
    with tla.scope.cube():
        v6 = tla.alloc_buffer([16], tl.float32, space="l0c")  # acc init (was linalg.fill)
        v7 = tl.program_id(0)   # was %arg12 (the hoisted grid arg)
        # SKIP: scf.if %7 {
        v8 = tl.program_id(0)   # was %arg12 (the hoisted grid arg)
        # SKIP: %9 = linalg.generic {indexing_maps = [#map], iterator_types = ["parall
        # SKIP: ^bb0(%out: i32):
        # SKIP: %27 = linalg.index 0 : index
        v28 = v27
        # SKIP: linalg.yield %28 : i32
    with tla.scope.cube():
        v10 = tla.alloc_buffer([16], tl.float32, space="l0c")  # acc init (was linalg.fill)
        v11 = (v10 + v9)
        vreinterpret_cast_gm = tla.view(arg1, shape=[1], strides=[1], offsets=[0], space="gm")
        # SKIP: %12 = memref.load %reinterpret_cast[%c0] : memref<1xf32, strided<[1]>>
    with tla.scope.cube():
        v14 = tla.alloc_buffer([16, 32], tl.float32, space="l0c")  # acc init (was linalg.fill)
        varg16 = v5  # iter_args binding
        for varg15 in range(vc0_i32, vc4_i32 + 1, vc1_i32):
            v27 = (varg15 * vc16_i32)
        varg18 = v1  # iter_args binding
        for varg17 in range(vc0_i32, vc2_i32 + 1, vc1_i32):
            v35 = (varg17 * vc32_i32)
            v36 = v8
            v37 = (v36 * vc64)
            v38 = v35
            v39 = (v37 + v38)
            vreinterpret_cast_3_gm = tla.view(arg0, shape=[16, 32], strides=[64, 1], offsets=[v36, v38], space="gm")
            valloc_4 = tla.alloc_buffer([16, 32], tl.float16, space="l1")
            v40 = (v36 + vc16)
            # SKIP: %41 = arith.maxsi %36, %c16 : index
            # SKIP: %42 = arith.minsi %40, %41 : index
            v43 = (v42 - v36)
            v44 = (v38 + vc32)
            # SKIP: %45 = arith.maxsi %38, %c64 : index
            # SKIP: %46 = arith.minsi %44, %45 : index
            v47 = (v46 - v38)
            # SKIP: %48 = arith.minsi %43, %c16 : index
            # SKIP: %49 = arith.maxsi %48, %c0 : index
            # SKIP: %50 = arith.minsi %47, %c32 : index
            # SKIP: %51 = arith.maxsi %50, %c0 : index
            # SKIP: %52 = arith.cmpi slt, %49, %c16 : index
            # SKIP: %53 = arith.cmpi slt, %51, %c32 : index
            # SKIP: %54 = arith.ori %52, %53 : i1
            # SKIP: scf.if %54 {
            # SKIP: linalg.fill ins(%cst_0 : f16) outs(%alloc_4 : memref<16x32xf16>)
            # SKIP: %subview_5 = memref.subview %reinterpret_cast_3[0, 0] [%49, %51] [1, 1
            # SKIP: %subview_6 = memref.subview %alloc_4[0, 0] [%49, %51] [1, 1] : memref<
            v55 = valloc_4
            # SKIP: %56 = arith.extf %55 : tensor<16x32xf16> to tensor<16x32xf32>
            # SKIP: %57 = arith.mulf %56, %14 : tensor<16x32xf32>
            v58 = (v38 * vc64)
            v59 = v27
            v60 = (v58 + v59)
            vreinterpret_cast_7_gm = tla.view(arg2, shape=[32, 16], strides=[64, 1], offsets=[v38, v59], space="gm")
            valloc_8 = tla.alloc_buffer([32, 16], tl.float16, space="l1")
            v61 = (v59 + vc16)
            # SKIP: %62 = arith.maxsi %59, %c64 : index
            # SKIP: %63 = arith.minsi %61, %62 : index
            v64 = (v63 - v59)
            # SKIP: %65 = arith.minsi %64, %c16 : index
            # SKIP: %66 = arith.maxsi %65, %c0 : index
            # SKIP: %67 = arith.cmpi slt, %66, %c16 : index
            # SKIP: %68 = arith.ori %53, %67 : i1
            # SKIP: scf.if %68 {
            # SKIP: linalg.fill ins(%cst_0 : f16) outs(%alloc_8 : memref<32x16xf16>)
            # SKIP: %subview_9 = memref.subview %reinterpret_cast_7[0, 0] [%51, %66] [1, 1
            # SKIP: %subview_10 = memref.subview %alloc_8[0, 0] [%51, %66] [1, 1] : memref
            v69 = valloc_8
            # SKIP: %70 = arith.extf %69 : tensor<32x16xf16> to tensor<32x16xf32>
            tla.cube.mmad(v57, v70, varg18, clear_accum=False)  # was linalg.matmul
        v28 = v71  # the loop result
        v29 = v27
        v30 = (v29 + vc16)
        # SKIP: %31 = arith.maxsi %29, %c64 : index
        # SKIP: %32 = arith.minsi %30, %31 : index
        v33 = (v32 - v29)
        # SKIP: %extracted_slice = tensor.extract_slice %28[0, 0] [16, %33] [1, 1] : t
        # SKIP: %inserted_slice = tensor.insert_slice %extracted_slice into %1[0, 0] [
        # SKIP: %reduced = linalg.reduce ins(%inserted_slice : tensor<16x16xf32>) outs
        # SKIP: (%in: f32, %init: f32) {
        v35 = vin  # the addf folded into the mmad
        # SKIP: linalg.yield %35 : f32
        v34 = varg16  # the addf folded into the mmad
        v28 = v34  # the loop result
        # SKIP: %16 = arith.cmpi slt, %11, %3 : tensor<16xi32>
        v17 = v8
        vreinterpret_cast_1_gm = tla.view(arg3, shape=[16], strides=[1], offsets=[v17], space="gm")
        valloc = tla.alloc_buffer([16], tl.float32, space="l1")
        v18 = (v17 + vc16)
        # SKIP: %19 = arith.maxsi %17, %c16 : index
        # SKIP: %20 = arith.minsi %18, %19 : index
        v21 = (v20 - v17)
        # SKIP: %22 = arith.cmpi slt, %21, %c16 : index
        # SKIP: scf.if %22 {
        # SKIP: linalg.fill ins(%cst : f32) outs(%alloc : memref<16xf32>)
        # SKIP: %subview = memref.subview %reinterpret_cast_1[0] [%21] [1] : memref<16
        # SKIP: %subview_2 = memref.subview %alloc[0] [%21] [1] : memref<16xf32> to me
        v23 = valloc
        v24 = v15  # the addf folded into the mmad
        v25 = (v11 * v6)
        # SKIP: %26 = arith.extsi %25 : tensor<16xi32> to tensor<16xi64>
        # SKIP: func.call @triton_indirect_store(%arg6, %26, %24, %16) : (memref<?xf32
        # SKIP: return

