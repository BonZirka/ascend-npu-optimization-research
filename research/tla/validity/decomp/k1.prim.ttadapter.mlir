module attributes {hacc.mode = "tla", hacc.target = #hacc.target<"Ascend950PR_9579">, hivm.module_core_type = #hivm.module_core_type<AIV>} {
  func.func @k1_vadd(%arg0: memref<?xi8>, %arg1: memref<?xi8>, %arg2: memref<?xf32>, %arg3: memref<?xf32>, %arg4: memref<?xf32>, %arg5: memref<?xf32>, %arg6: i32, %arg7: i32, %arg8: i32, %arg9: i32, %arg10: i32, %arg11: i32) attributes {SyncBlockLockArgIdx = 0 : i64, WorkspaceArgIdx = 1 : i64, global_kernel = "local", hivm.func_core_type = #hivm.func_core_type<AIV>, mix_mode = "aiv", parallel_mode = "simd"} {
    %c0 = arith.constant 0 : index
    scope.scope : () -> () {
      %reinterpret_cast = memref.reinterpret_cast %arg2 to offset: [%c0], sizes: [64], strides: [1] : memref<?xf32> to memref<64xf32, strided<[1], offset: ?>>
      %reinterpret_cast_0 = memref.reinterpret_cast %arg3 to offset: [%c0], sizes: [64], strides: [1] : memref<?xf32> to memref<64xf32, strided<[1], offset: ?>>
      %reinterpret_cast_1 = memref.reinterpret_cast %arg4 to offset: [%c0], sizes: [64], strides: [1] : memref<?xf32> to memref<64xf32, strided<[1], offset: ?>>
      %alloc = memref.alloc() : memref<64xf32, #hivm.address_space<ub>>
      %alloc_2 = memref.alloc() : memref<64xf32, #hivm.address_space<ub>>
      %alloc_3 = memref.alloc() : memref<64xf32, #hivm.address_space<ub>>
      hivm.hir.load ins(%reinterpret_cast : memref<64xf32, strided<[1], offset: ?>>) outs(%alloc : memref<64xf32, #hivm.address_space<ub>>)
      hivm.hir.load ins(%reinterpret_cast_0 : memref<64xf32, strided<[1], offset: ?>>) outs(%alloc_2 : memref<64xf32, #hivm.address_space<ub>>)
      hivm.hir.set_flag[<PIPE_MTE2>, <PIPE_V>, <EVENT_ID0>]
      hivm.hir.wait_flag[<PIPE_MTE2>, <PIPE_V>, <EVENT_ID0>]
      %res = ave.hir.vload <NORM> %alloc[%c0] : memref<64xf32, #hivm.address_space<ub>> into vector<64xf32>
      %res_4 = ave.hir.vload <NORM> %alloc_2[%c0] : memref<64xf32, #hivm.address_space<ub>> into vector<64xf32>
      %0 = ave.hir.pge <ALL> : vector<64xi1>
      %1 = ave.hir.vadd %res, %res_4, %0 : vector<64xf32>, vector<64xi1>
      hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE3>, <EVENT_ID0>]
      hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE3>, <EVENT_ID0>]
      %2 = ave.hir.pge <ALL> : vector<64xi1>
      ave.hir.masked_store <NORM_B32> %alloc_3[%c0], %2, %1 : memref<64xf32, #hivm.address_space<ub>>, vector<64xi1>, vector<64xf32>
      hivm.hir.store ins(%alloc_3 : memref<64xf32, #hivm.address_space<ub>>) outs(%reinterpret_cast_1 : memref<64xf32, strided<[1], offset: ?>>)
      scope.return
    } {hivm.func_core_type = #hivm.func_core_type<AIV>, hivm.tcore_type = #hivm.tcore_type<VECTOR>, hivm.vector_function, hivm.vf_mode = #hivm.vf_mode<SIMD>, no_inline, outline, vector_mode = "vec"}
    return
  }
}
