module attributes {hacc.mode = "tla", hacc.target = #hacc.target<"Ascend950PR_9579">, hivm.module_core_type = #hivm.module_core_type<AIV>} {
  func.func @probe_pnot(%arg0: memref<?xi8>, %arg1: memref<?xi8>, %arg2: memref<?xf32>, %arg3: i32, %arg4: i32, %arg5: i32, %arg6: i32, %arg7: i32, %arg8: i32) attributes {SyncBlockLockArgIdx = 0 : i64, WorkspaceArgIdx = 1 : i64, global_kernel = "local", hivm.func_core_type = #hivm.func_core_type<AIV>, mix_mode = "aiv", parallel_mode = "simd"} {
    %c0 = arith.constant 0 : index
    %cst = arith.constant 2.000000e+00 : f32
    scope.scope : () -> () {
      %alloc = memref.alloc() : memref<64xf32, #hivm.address_space<ub>>
      %res = ave.hir.vload <NORM> %alloc[%c0] : memref<64xf32, #hivm.address_space<ub>> into vector<64xf32>
      %0 = ave.hir.pge <ALL> : vector<64xi1>
      %1 = ave.hir.broadcast %cst, %0 : f32, vector<64xi1> -> vector<64xf32>
      %2 = ave.hir.pge <ALL> : vector<64xi1>
      %3 = ave.hir.vcmp <LT> %res, %1, %2 : vector<64xf32>, vector<64xi1> -> vector<64xi1>
      %4 = ave.hir.pge <ALL> : vector<64xi1>
      %5 = ave.hir.preg.not <b8> %3, %4 : vector<64xi1>
      %6 = ave.hir.vsel %5, %res, %res : vector<64xi1>, vector<64xf32>
      %7 = ave.hir.pge <ALL> : vector<64xi1>
      ave.hir.masked_store <NORM_B32> %alloc[%c0], %7, %6 : memref<64xf32, #hivm.address_space<ub>>, vector<64xi1>, vector<64xf32>
      scope.return
    } {hivm.func_core_type = #hivm.func_core_type<AIV>, hivm.tcore_type = #hivm.tcore_type<VECTOR>, hivm.vector_function, hivm.vf_mode = #hivm.vf_mode<SIMD>, no_inline, outline, vector_mode = "vec"}
    return
  }
}
