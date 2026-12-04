#map = affine_map<(d0, d1, d2) -> (d0, d2)>
#map1 = affine_map<(d0, d1, d2) -> (d2, d1)>
#map2 = affine_map<(d0, d1, d2) -> (d0, d1)>
module attributes {hacc.target = #hacc.target<"Ascend950PR_9579">, ssbuffer.insertionOptimization} {
  func.func @gemm_kernel(%arg0: memref<?xi8>, %arg1: memref<?xi8>, %arg2: memref<?xf16> {tt.tensor_kind = 0 : i32}, %arg3: memref<?xf16> {tt.tensor_kind = 0 : i32}, %arg4: memref<?xf32> {tt.tensor_kind = 1 : i32}, %arg5: i32, %arg6: i32, %arg7: i32, %arg8: i32, %arg9: i32, %arg10: i32, %arg11: i32, %arg12: i32, %arg13: i32) attributes {SyncBlockLockArgIdx = 0 : i64, WorkspaceArgIdx = 1 : i64, global_kernel = "local", mix_mode = "mix", parallel_mode = "simd"} {
    %c16_i32 = arith.constant 16 : i32
    %c32_i32 = arith.constant 32 : i32
    %c0_i32 = arith.constant 0 : i32
    %cst = arith.constant 0.000000e+00 : f32
    %0 = tensor.empty() : tensor<16x32xf32>
    %1 = linalg.fill ins(%cst : f32) outs(%0 : tensor<16x32xf32>) -> tensor<16x32xf32>
    %2 = arith.muli %arg11, %c16_i32 : i32
    %3 = arith.muli %arg12, %c32_i32 : i32
    %4 = arith.index_cast %2 : i32 to index
    %5 = arith.index_cast %arg7 : i32 to index
    %6 = arith.muli %4, %5 : index
    %7 = scf.for %arg14 = %c0_i32 to %arg7 step %c32_i32 iter_args(%arg15 = %1) -> (tensor<16x32xf32>)  : i32 {
      %12 = arith.index_cast %arg14 : i32 to index
      %13 = arith.addi %6, %12 : index
      %reinterpret_cast_0 = memref.reinterpret_cast %arg2 to offset: [%13], sizes: [16, 32], strides: [%5, 1] : memref<?xf16> to memref<16x32xf16, strided<[?, 1], offset: ?>>
      %alloc = memref.alloc() : memref<16x32xf16>
      memref.copy %reinterpret_cast_0, %alloc : memref<16x32xf16, strided<[?, 1], offset: ?>> to memref<16x32xf16>
      %14 = bufferization.to_tensor %alloc restrict writable : memref<16x32xf16>
      %15 = arith.index_cast %arg6 : i32 to index
      %16 = arith.muli %12, %15 : index
      %17 = arith.index_cast %3 : i32 to index
      %18 = arith.addi %16, %17 : index
      %reinterpret_cast_1 = memref.reinterpret_cast %arg3 to offset: [%18], sizes: [32, 32], strides: [%15, 1] : memref<?xf16> to memref<32x32xf16, strided<[?, 1], offset: ?>>
      %alloc_2 = memref.alloc() : memref<32x32xf16>
      memref.copy %reinterpret_cast_1, %alloc_2 : memref<32x32xf16, strided<[?, 1], offset: ?>> to memref<32x32xf16>
      %19 = bufferization.to_tensor %alloc_2 restrict writable : memref<32x32xf16>
      %20 = linalg.matmul {indexing_maps = [#map, #map1, #map2], input_precision = "ieee"} ins(%14, %19 : tensor<16x32xf16>, tensor<32x32xf16>) outs(%arg15 : tensor<16x32xf32>) -> tensor<16x32xf32>
      %21 = arith.addf %arg15, %20 : tensor<16x32xf32>
      scf.yield %21 : tensor<16x32xf32>
    }
    %8 = arith.index_cast %arg6 : i32 to index
    %9 = arith.muli %4, %8 : index
    %10 = arith.index_cast %3 : i32 to index
    %11 = arith.addi %9, %10 : index
    %reinterpret_cast = memref.reinterpret_cast %arg4 to offset: [%11], sizes: [16, 32], strides: [%8, 1] : memref<?xf32> to memref<16x32xf32, strided<[?, 1], offset: ?>>
    bufferization.materialize_in_destination %7 in writable %reinterpret_cast : (tensor<16x32xf32>, memref<16x32xf32, strided<[?, 1], offset: ?>>) -> ()
    return
  }
}
