module attributes {hacc.mode = "tla", hacc.target = #hacc.target<"Ascend950PR_9579">, hivm.module_core_type = #hivm.module_core_type<AIC>} {
  func.func @k3_mmad(%arg0: memref<?xi8>, %arg1: memref<?xi8>, %arg2: memref<?xf16>, %arg3: memref<?xf16>, %arg4: memref<?xf32>, %arg5: i32, %arg6: i32, %arg7: i32, %arg8: i32, %arg9: i32, %arg10: i32, %arg11: i32) attributes {SyncBlockLockArgIdx = 0 : i64, WorkspaceArgIdx = 1 : i64, global_kernel = "local", hivm.func_core_type = #hivm.func_core_type<AIC>, mix_mode = "mix", parallel_mode = "simd"} {
    %c0 = arith.constant 0 : index
    %c32 = arith.constant 32 : index
    %c16 = arith.constant 16 : index
    %true = arith.constant true
    scope.scope : () -> () {
      %reinterpret_cast = memref.reinterpret_cast %arg2 to offset: [%c0], sizes: [16, 32], strides: [32, 1] : memref<?xf16> to memref<16x32xf16, strided<[32, 1], offset: ?>>
      %reinterpret_cast_0 = memref.reinterpret_cast %arg3 to offset: [%c0], sizes: [32, 16], strides: [16, 1] : memref<?xf16> to memref<32x16xf16, strided<[16, 1], offset: ?>>
      %alloc = memref.alloc() : memref<16x32xf16, #hivm.address_space<cbuf>>
      %alloc_1 = memref.alloc() : memref<32x16xf16, #hivm.address_space<cbuf>>
      hivm.hir.nd2nz {dst_continuous} ins(%reinterpret_cast : memref<16x32xf16, strided<[32, 1], offset: ?>>) outs(%alloc : memref<16x32xf16, #hivm.address_space<cbuf>>)
      hivm.hir.nd2nz {dst_continuous} ins(%reinterpret_cast_0 : memref<32x16xf16, strided<[16, 1], offset: ?>>) outs(%alloc_1 : memref<32x16xf16, #hivm.address_space<cbuf>>)
      %alloc_2 = memref.alloc() : memref<16x16xf32, #hivm.address_space<cc>>
      hivm.hir.mmadL1 ins(%alloc, %alloc_1, %true, %c16, %c32, %c16 : memref<16x32xf16, #hivm.address_space<cbuf>>, memref<32x16xf16, #hivm.address_space<cbuf>>, i1, index, index, index) outs(%alloc_2 : memref<16x16xf32, #hivm.address_space<cc>>)
      scope.return
    } {hivm.tcore_type = #hivm.tcore_type<CUBE>}
    return
  }
}
