module attributes {hacc.mode = "tla", hacc.target = #hacc.target<"Ascend950PR_9579">, hivm.module_core_type = #hivm.module_core_type<AIV>} {
  func.func @probe_tail_mask(%arg0: memref<?xi8>, %arg1: memref<?xi8>, %arg2: memref<?xf32>, %arg3: i32, %arg4: i32, %arg5: i32, %arg6: i32, %arg7: i32, %arg8: i32) attributes {SyncBlockLockArgIdx = 0 : i64, WorkspaceArgIdx = 1 : i64, global_kernel = "local", hivm.func_core_type = #hivm.func_core_type<AIV>, mix_mode = "aiv", parallel_mode = "simd"} {
    %c0 = arith.constant 0 : index
    %c2_i32 = arith.constant 2 : i32
    %c0_i32 = arith.constant 0 : i32
    scope.scope : () -> () {
      %alloc = memref.alloc() : memref<64xf32, #hivm.address_space<ub>>
      %0 = ave.hir.vci %c0_i32, <INCREASE> : i32, vector<64xi32>
      %1 = ave.hir.pge <ALL> : vector<64xi1>
      %2 = ave.hir.broadcast %c2_i32, %1 : i32, vector<64xi1> -> vector<64xi32>
      %3 = ave.hir.pge <ALL> : vector<64xi1>
      %4 = ave.hir.vcmp <ULT> %0, %2, %3 : vector<64xi32>, vector<64xi1> -> vector<64xi1>
      %5 = ave.hir.pge <ALL> : vector<64xi1>
      ave.hir.masked_store <NORM_B32> %alloc[%c0], %5, %4 : memref<64xf32, #hivm.address_space<ub>>, vector<64xi1>, vector<64xi1>
      scope.return
    } {hivm.func_core_type = #hivm.func_core_type<AIV>, hivm.tcore_type = #hivm.tcore_type<VECTOR>, hivm.vector_function, hivm.vf_mode = #hivm.vf_mode<SIMD>, no_inline, outline, vector_mode = "vec"}
    return
  }
}
