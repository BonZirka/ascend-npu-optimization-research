#map = affine_map<(d0) -> (d0)>
#map1 = affine_map<(d0, d1, d2) -> (d0, d2)>
#map2 = affine_map<(d0, d1, d2) -> (d2, d1)>
#map3 = affine_map<(d0, d1, d2) -> (d0, d1)>
module attributes {hacc.target = #hacc.target<"Ascend950PR_9579">, ssbuffer.insertionOptimization} {
  func.func private @triton_indirect_store(memref<?xf32>, tensor<16xi64>, tensor<16xf32>, tensor<16xi1>)
  func.func @n6_pd1972_combination_kernel(%arg0: memref<?xi8>, %arg1: memref<?xi8>, %arg2: memref<?xf16> {tt.tensor_kind = 0 : i32}, %arg3: memref<?xf32> {tt.tensor_kind = 0 : i32}, %arg4: memref<?xf16> {tt.tensor_kind = 0 : i32}, %arg5: memref<?xf32> {tt.tensor_kind = 0 : i32}, %arg6: memref<?xf32> {tt.tensor_kind = 1 : i32}, %arg7: i32, %arg8: i32, %arg9: i32, %arg10: i32, %arg11: i32, %arg12: i32, %arg13: i32, %arg14: i32) attributes {SyncBlockLockArgIdx = 0 : i64, WorkspaceArgIdx = 1 : i64, global_kernel = "local", mix_mode = "mix", parallel_mode = "mix_simd_simt"} {
    %c2_i32 = arith.constant 2 : i32
    %c4_i32 = arith.constant 4 : i32
    %c1_i32 = arith.constant 1 : i32
    %c0_i32 = arith.constant 0 : i32
    %c3_i32 = arith.constant 3 : i32
    %cst = arith.constant 0.000000e+00 : f32
    %cst_0 = arith.constant 0.000000e+00 : f16
    %c32 = arith.constant 32 : index
    %c0 = arith.constant 0 : index
    %c64 = arith.constant 64 : index
    %c16 = arith.constant 16 : index
    %c16_i32 = arith.constant 16 : i32
    %c32_i32 = arith.constant 32 : i32
    %0 = tensor.empty() : tensor<16x16xf32>
    %1 = linalg.fill ins(%cst : f32) outs(%0 : tensor<16x16xf32>) -> tensor<16x16xf32>
    %2 = tensor.empty() : tensor<16xi32>
    %3 = linalg.fill ins(%c16_i32 : i32) outs(%2 : tensor<16xi32>) -> tensor<16xi32>
    %4 = tensor.empty() : tensor<16xf32>
    %5 = linalg.fill ins(%cst : f32) outs(%4 : tensor<16xf32>) -> tensor<16xf32>
    %6 = linalg.fill ins(%c3_i32 : i32) outs(%2 : tensor<16xi32>) -> tensor<16xi32>
    %7 = arith.cmpi slt, %arg12, %arg8 : i32
    scf.if %7 {
      %8 = arith.muli %arg12, %c16_i32 : i32
      %9 = linalg.generic {indexing_maps = [#map], iterator_types = ["parallel"]} outs(%2 : tensor<16xi32>) attrs =  {tt.from_make_range, tt.make_range_offset = 0 : index, tt.make_range_size = 16 : index} {
      ^bb0(%out: i32):
        %27 = linalg.index 0 : index
        %28 = arith.index_cast %27 : index to i32
        linalg.yield %28 : i32
      } -> tensor<16xi32>
      %10 = linalg.fill ins(%8 : i32) outs(%2 : tensor<16xi32>) -> tensor<16xi32>
      %11 = arith.addi %10, %9 : tensor<16xi32>
      %reinterpret_cast = memref.reinterpret_cast %arg3 to offset: [0], sizes: [1], strides: [1] : memref<?xf32> to memref<1xf32, strided<[1]>>
      %12 = memref.load %reinterpret_cast[%c0] : memref<1xf32, strided<[1]>>
      %13 = tensor.empty() : tensor<16x32xf32>
      %14 = linalg.fill ins(%12 : f32) outs(%13 : tensor<16x32xf32>) -> tensor<16x32xf32>
      %15 = scf.for %arg15 = %c0_i32 to %c4_i32 step %c1_i32 iter_args(%arg16 = %5) -> (tensor<16xf32>)  : i32 {
        %27 = arith.muli %arg15, %c16_i32 : i32
        %28 = scf.for %arg17 = %c0_i32 to %c2_i32 step %c1_i32 iter_args(%arg18 = %1) -> (tensor<16x16xf32>)  : i32 {
          %35 = arith.muli %arg17, %c32_i32 : i32
          %36 = arith.index_cast %8 : i32 to index
          %37 = arith.muli %36, %c64 : index
          %38 = arith.index_cast %35 : i32 to index
          %39 = arith.addi %37, %38 : index
          %reinterpret_cast_3 = memref.reinterpret_cast %arg2 to offset: [%39], sizes: [16, 32], strides: [64, 1] : memref<?xf16> to memref<16x32xf16, strided<[64, 1], offset: ?>>
          %alloc_4 = memref.alloc() : memref<16x32xf16>
          %40 = arith.addi %36, %c16 : index
          %41 = arith.maxsi %36, %c16 : index
          %42 = arith.minsi %40, %41 : index
          %43 = arith.subi %42, %36 : index
          %44 = arith.addi %38, %c32 : index
          %45 = arith.maxsi %38, %c64 : index
          %46 = arith.minsi %44, %45 : index
          %47 = arith.subi %46, %38 : index
          %48 = arith.minsi %43, %c16 : index
          %49 = arith.maxsi %48, %c0 : index
          %50 = arith.minsi %47, %c32 : index
          %51 = arith.maxsi %50, %c0 : index
          %52 = arith.cmpi slt, %49, %c16 : index
          %53 = arith.cmpi slt, %51, %c32 : index
          %54 = arith.ori %52, %53 : i1
          scf.if %54 {
            linalg.fill ins(%cst_0 : f16) outs(%alloc_4 : memref<16x32xf16>)
          } {hivm.unlikely_condition}
          %subview_5 = memref.subview %reinterpret_cast_3[0, 0] [%49, %51] [1, 1] : memref<16x32xf16, strided<[64, 1], offset: ?>> to memref<?x?xf16, strided<[64, 1], offset: ?>>
          %subview_6 = memref.subview %alloc_4[0, 0] [%49, %51] [1, 1] : memref<16x32xf16> to memref<?x?xf16, strided<[32, 1]>>
          memref.copy %subview_5, %subview_6 : memref<?x?xf16, strided<[64, 1], offset: ?>> to memref<?x?xf16, strided<[32, 1]>>
          %55 = bufferization.to_tensor %alloc_4 restrict writable : memref<16x32xf16>
          %56 = arith.extf %55 : tensor<16x32xf16> to tensor<16x32xf32>
          %57 = arith.mulf %56, %14 : tensor<16x32xf32>
          %58 = arith.muli %38, %c64 : index
          %59 = arith.index_cast %27 : i32 to index
          %60 = arith.addi %58, %59 : index
          %reinterpret_cast_7 = memref.reinterpret_cast %arg4 to offset: [%60], sizes: [32, 16], strides: [64, 1] : memref<?xf16> to memref<32x16xf16, strided<[64, 1], offset: ?>>
          %alloc_8 = memref.alloc() : memref<32x16xf16>
          %61 = arith.addi %59, %c16 : index
          %62 = arith.maxsi %59, %c64 : index
          %63 = arith.minsi %61, %62 : index
          %64 = arith.subi %63, %59 : index
          %65 = arith.minsi %64, %c16 : index
          %66 = arith.maxsi %65, %c0 : index
          %67 = arith.cmpi slt, %66, %c16 : index
          %68 = arith.ori %53, %67 : i1
          scf.if %68 {
            linalg.fill ins(%cst_0 : f16) outs(%alloc_8 : memref<32x16xf16>)
          } {hivm.unlikely_condition}
          %subview_9 = memref.subview %reinterpret_cast_7[0, 0] [%51, %66] [1, 1] : memref<32x16xf16, strided<[64, 1], offset: ?>> to memref<?x?xf16, strided<[64, 1], offset: ?>>
          %subview_10 = memref.subview %alloc_8[0, 0] [%51, %66] [1, 1] : memref<32x16xf16> to memref<?x?xf16, strided<[16, 1]>>
          memref.copy %subview_9, %subview_10 : memref<?x?xf16, strided<[64, 1], offset: ?>> to memref<?x?xf16, strided<[16, 1]>>
          %69 = bufferization.to_tensor %alloc_8 restrict writable : memref<32x16xf16>
          %70 = arith.extf %69 : tensor<32x16xf16> to tensor<32x16xf32>
          %71 = linalg.matmul {indexing_maps = [#map1, #map2, #map3], input_precision = "ieee"} ins(%57, %70 : tensor<16x32xf32>, tensor<32x16xf32>) outs(%arg18 : tensor<16x16xf32>) -> tensor<16x16xf32>
          scf.yield %71 : tensor<16x16xf32>
        }
        %29 = arith.index_cast %27 : i32 to index
        %30 = arith.addi %29, %c16 : index
        %31 = arith.maxsi %29, %c64 : index
        %32 = arith.minsi %30, %31 : index
        %33 = arith.subi %32, %29 : index
        %extracted_slice = tensor.extract_slice %28[0, 0] [16, %33] [1, 1] : tensor<16x16xf32> to tensor<16x?xf32>
        %inserted_slice = tensor.insert_slice %extracted_slice into %1[0, 0] [16, %33] [1, 1] : tensor<16x?xf32> into tensor<16x16xf32>
        %reduced = linalg.reduce ins(%inserted_slice : tensor<16x16xf32>) outs(%5 : tensor<16xf32>) dimensions = [1] 
          (%in: f32, %init: f32) {
            %35 = arith.addf %in, %init : f32
            linalg.yield %35 : f32
          }
        %34 = arith.addf %arg16, %reduced : tensor<16xf32>
        scf.yield %34 : tensor<16xf32>
      }
      %16 = arith.cmpi slt, %11, %3 : tensor<16xi32>
      %17 = arith.index_cast %8 : i32 to index
      %reinterpret_cast_1 = memref.reinterpret_cast %arg5 to offset: [%17], sizes: [16], strides: [1] : memref<?xf32> to memref<16xf32, strided<[1], offset: ?>>
      %alloc = memref.alloc() : memref<16xf32>
      %18 = arith.addi %17, %c16 : index
      %19 = arith.maxsi %17, %c16 : index
      %20 = arith.minsi %18, %19 : index
      %21 = arith.subi %20, %17 : index
      %22 = arith.cmpi slt, %21, %c16 : index
      scf.if %22 {
        linalg.fill ins(%cst : f32) outs(%alloc : memref<16xf32>)
      } {hivm.unlikely_condition}
      %subview = memref.subview %reinterpret_cast_1[0] [%21] [1] : memref<16xf32, strided<[1], offset: ?>> to memref<?xf32, strided<[1], offset: ?>>
      %subview_2 = memref.subview %alloc[0] [%21] [1] : memref<16xf32> to memref<?xf32, strided<[1]>>
      memref.copy %subview, %subview_2 : memref<?xf32, strided<[1], offset: ?>> to memref<?xf32, strided<[1]>>
      %23 = bufferization.to_tensor %alloc restrict writable : memref<16xf32>
      %24 = arith.addf %15, %23 : tensor<16xf32>
      %25 = arith.muli %11, %6 : tensor<16xi32>
      %26 = arith.extsi %25 : tensor<16xi32> to tensor<16xi64>
      func.call @triton_indirect_store(%arg6, %26, %24, %16) : (memref<?xf32>, tensor<16xi64>, tensor<16xf32>, tensor<16xi1>) -> ()
    }
    return
  }
}
