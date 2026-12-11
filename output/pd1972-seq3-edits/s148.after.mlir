#map = affine_map<()[s0] -> (s0 - ((s0 + 1) floordiv 2) * 2 + 2)>
#map1 = affine_map<()[s0, s1] -> (s0 + s1 * 128)>
#map2 = affine_map<()[s0] -> (s0 + 12288)>
#map3 = affine_map<(d0)[s0] -> (d0 + s0)>
#map4 = affine_map<(d0, d1)[s0] -> (d0 * 136 + d1 + s0)>
#map5 = affine_map<()[s0] -> (s0 * 8)>
#map6 = affine_map<()[s0] -> (s0 * 3)>
#map7 = affine_map<()[s0] -> (s0 + 16)>
#map8 = affine_map<()[s0] -> (s0 + 1)>
#map9 = affine_map<()[s0] -> (s0 * 128)>
#map10 = affine_map<()[s0, s1] -> (s0 - s1)>
#map11 = affine_map<()[s0] -> (s0 * 128 + 32)>
#map12 = affine_map<()[s0, s1, s2] -> (-s0 + s1 - s2)>
module attributes {dlti.target_system_spec = #dlti.target_system_spec<"NPU" : #hacc.target_device_spec<#dlti.dl_entry<"AI_CORE_COUNT", 28 : i32>, #dlti.dl_entry<"CUBE_CORE_COUNT", 28 : i32>, #dlti.dl_entry<"VECTOR_CORE_COUNT", 56 : i32>, #dlti.dl_entry<"UB_SIZE", 2031616 : i32>, #dlti.dl_entry<"L1_SIZE", 4194304 : i32>, #dlti.dl_entry<"L0A_SIZE", 524288 : i32>, #dlti.dl_entry<"L0B_SIZE", 524288 : i32>, #dlti.dl_entry<"L0C_SIZE", 2097152 : i32>, #dlti.dl_entry<"UB_ALIGN_SIZE", 256 : i32>, #dlti.dl_entry<"L1_ALIGN_SIZE", 256 : i32>, #dlti.dl_entry<"L0C_ALIGN_SIZE", 4096 : i32>, #dlti.dl_entry<"MINIMAL_D_CACHE_SIZE", 262144 : i32>, #dlti.dl_entry<"MAXIMUM_D_CACHE_SIZE", 983040 : i32>, #dlti.dl_entry<"ARCH", "dav-c310">>>, hacc.target = #hacc.target<"Ascend950PR_950z">, hivm.module_core_type = #hivm.module_core_type<MIX>, ssbuffer.insertionOptimization} {
  func.func @n6_pd1972_combination_kernel_mix_aic(%arg0: memref<?xi8, #hivm.address_space<gm>> {hacc.arg_type = #hacc.arg_type<sync_block_lock>}, %arg1: memref<?xi8, #hivm.address_space<gm>> {hacc.arg_type = #hacc.arg_type<workspace>}, %arg2: memref<?xf32, #hivm.address_space<gm>> {tt.tensor_kind = 0 : i32}, %arg3: memref<?xf32, #hivm.address_space<gm>> {tt.tensor_kind = 0 : i32}, %arg4: memref<?xf32, #hivm.address_space<gm>> {tt.tensor_kind = 0 : i32}, %arg5: memref<?xf32, #hivm.address_space<gm>> {tt.tensor_kind = 0 : i32}, %arg6: memref<?xf32, #hivm.address_space<gm>> {tt.tensor_kind = 1 : i32}, %arg7: i32, %arg8: i32, %arg9: i32, %arg10: i32, %arg11: i32) attributes {DirectlyUsedGMArgIdxList = [6], SyncBlockLockArgIdx = 0 : i64, WorkspaceArgIdx = 1 : i64, func_dyn_memref_args = dense<[true, true, true, true, true, true, true, false, false, false, false, false]> : vector<12xi1>, hacc.entry, hacc.function_kind = #hacc.function_kind<DEVICE>, hivm.func_core_type = #hivm.func_core_type<AIC>, hivm.part_of_mix, hivm.vf_mode = #hivm.vf_mode<MIX>, mix_mode = "mix", parallel_mode = "mix_simd_simt"} {
    %c1024_i64 = arith.constant 1024 : i64
    %true = arith.constant true
    %c2_i32 = arith.constant 2 : i32
    %c-1_i64 = arith.constant -1 : i64
    %c1_i64 = arith.constant 1 : i64
    %c16_i32 = arith.constant 16 : i32
    %c16 = arith.constant 16 : index
    %c32 = arith.constant 32 : index
    %c32_i32 = arith.constant 32 : i32
    %c0_i32 = arith.constant 0 : i32
    %c8_i32 = arith.constant 8 : i32
    %c4_i32 = arith.constant 4 : i32
    %c1_i32 = arith.constant 1 : i32
    %c28_i32 = arith.constant 28 : i32
    %c4096_i64 = arith.constant 4096 : i64
    %c2048_i64 = arith.constant 2048 : i64
    %c6144_i64 = arith.constant 6144 : i64
    %c3232_i64 = arith.constant 3232 : i64
    %c2_i64 = arith.constant 2 : i64
    %c0 = arith.constant 0 : index
    %c0_i64 = arith.constant 0 : i64
    %alloca = memref.alloca() : memref<1xi64>
    memref.store %c0_i64, %alloca[%c0] : memref<1xi64>
    %0 = hivm.hir.pointer_cast(%c0_i64) : memref<1x1x16x16xf32, #hivm.address_space<cc>>
    %1 = hivm.hir.pointer_cast(%c1024_i64) : memref<1x1x16x16xf32, #hivm.address_space<cc>>
    %alloca_0 = memref.alloca() : memref<1xi64>
    memref.store %c0_i64, %alloca_0[%c0] : memref<1xi64>
    %2 = arith.muli %arg9, %arg10 : i32
    %3 = arith.muli %2, %arg11 : i32
    %4 = hivm.hir.get_block_idx -> i64
    %5 = arith.trunci %4 : i64 to i32
    hivm.hir.sync_block_set[<CUBE>, <PIPE_MTE1>, <PIPE_MTE3>] flag = 1
    hivm.hir.sync_block_set[<CUBE>, <PIPE_MTE1>, <PIPE_MTE3>] flag = 2
    hivm.hir.set_flag[<PIPE_M>, <PIPE_MTE1>, <EVENT_ID0>]
    hivm.hir.set_flag[<PIPE_M>, <PIPE_MTE1>, <EVENT_ID1>]
    scf.for %arg12 = %5 to %3 step %c28_i32  : i32 {
      hivm.hir.set_ctrl false at ctrl[60]
      hivm.hir.set_ctrl true at ctrl[48]
      %6 = arith.remsi %arg12, %arg9 : i32
      %7 = arith.cmpi slt, %6, %arg8 : i32
      scf.if %7 {
        hivm.hir.set_flag[<PIPE_MTE1>, <PIPE_MTE2>, <EVENT_ID1>]
        hivm.hir.set_flag[<PIPE_MTE1>, <PIPE_MTE2>, <EVENT_ID2>]
        hivm.hir.set_flag[<PIPE_FIX>, <PIPE_M>, <EVENT_ID0>]
        hivm.hir.set_flag[<PIPE_FIX>, <PIPE_M>, <EVENT_ID1>]
        scf.for %arg13 = %c0_i32 to %c8_i32 step %c1_i32  : i32 {
          hivm.hir.set_ctrl false at ctrl[60]
          hivm.hir.set_ctrl true at ctrl[48]
          %8 = memref.load %alloca[%c0] : memref<1xi64>
          %9 = arith.remui %8, %c2_i64 : i64
          %10 = arith.index_cast %9 : i64 to index
          %11 = arith.cmpi eq, %9, %c1_i64 : i64
          %12 = arith.select %11, %1, %0 : memref<1x1x16x16xf32, #hivm.address_space<cc>>
          %13 = arith.index_cast %10 : index to i1
          %14 = arith.xori %13, %true : i1
          %15 = arith.extui %14 : i1 to i64
          %16 = arith.muli %arg13, %c16_i32 : i32
          %alloca_1 = memref.alloca() {normalize_matmul_counter = 0 : i32} : memref<i32>
          memref.store %c0_i32, %alloca_1[] : memref<i32>
          hivm.hir.wait_flag[<PIPE_FIX>, <PIPE_M>, %15]
          %17 = memref.load %alloca_0[%c0] : memref<1xi64>
          %18 = arith.addi %17, %c1_i64 : i64
          memref.store %18, %alloca_0[%c0] : memref<1xi64>
          %19 = arith.remui %18, %c2_i64 : i64
          %20 = arith.index_cast %19 : i64 to index
          %21 = arith.index_cast %20 : index to i1
          %22 = arith.select %21, %c1_i64, %c2_i64 : i64
          %23 = affine.apply #map()[%20]
          %24 = arith.index_cast %23 : index to i64
          %25 = arith.cmpi eq, %19, %c1_i64 : i64
          %26 = arith.select %25, %c6144_i64, %c2048_i64 : i64
          %27 = hivm.hir.pointer_cast(%26) : memref<2x2x16x8xf32, #hivm.address_space<cbuf>>
          %28 = arith.select %25, %c0_i64, %c4096_i64 : i64
          %29 = hivm.hir.pointer_cast(%28) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          %30 = arith.index_cast %16 : i32 to index
          %reinterpret_cast = memref.reinterpret_cast %arg4 to offset: [%30], sizes: [32, 16], strides: [128, 1] : memref<?xf32, #hivm.address_space<gm>> to memref<32x16xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
          hivm.hir.wait_flag[<PIPE_MTE1>, <PIPE_MTE2>, %22]
          hivm.hir.nd2nz {dst_continuous} ins(%reinterpret_cast : memref<32x16xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>) outs(%27 : memref<2x2x16x8xf32, #hivm.address_space<cbuf>>)
          hivm.hir.set_flag[<PIPE_MTE2>, <PIPE_MTE1>, <EVENT_ID0>]
          hivm.hir.sync_block_wait[<CUBE>, <PIPE_MTE3>, <PIPE_MTE1>] flag = 1
          hivm.hir.mmadL1 {already_set_real_mkn, fixpipe_for_result_already_inserted = true, hivm.remain_in_l0c, normalized_in_L0C} ins(%29, %27, %true, %c16, %c32, %c16 : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>, memref<2x2x16x8xf32, #hivm.address_space<cbuf>>, i1, index, index, index) outs(%12 : memref<1x1x16x16xf32, #hivm.address_space<cc>>) sync_related_args(%c-1_i64, %c0_i64, %c-1_i64, %22, %c-1_i64, %c-1_i64, %c-1_i64 : i64, i64, i64, i64, i64, i64, i64)
          hivm.hir.sync_block_set[<CUBE>, <PIPE_MTE1>, <PIPE_MTE3>] flag = %24
          memref.store %c1_i32, %alloca_1[] : memref<i32>
          %31 = arith.addi %17, %c2_i64 : i64
          memref.store %31, %alloca_0[%c0] : memref<1xi64>
          scf.for %arg14 = %c2_i32 to %c4_i32 step %c1_i32  : i32 {
            %51 = arith.subi %arg14, %c1_i32 : i32
            %52 = memref.load %alloca_0[%c0] : memref<1xi64>
            %53 = arith.remui %52, %c2_i64 : i64
            %54 = arith.index_cast %53 : i64 to index
            %55 = arith.index_cast %54 : index to i1
            %56 = arith.select %55, %c1_i64, %c2_i64 : i64
            %57 = affine.apply #map()[%54]
            %58 = arith.index_cast %57 : index to i64
            %59 = arith.cmpi eq, %53, %c1_i64 : i64
            %60 = arith.select %59, %c6144_i64, %c2048_i64 : i64
            %61 = hivm.hir.pointer_cast(%60) : memref<2x2x16x8xf32, #hivm.address_space<cbuf>>
            %62 = arith.select %59, %c0_i64, %c4096_i64 : i64
            %63 = hivm.hir.pointer_cast(%62) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
            %64 = arith.muli %51, %c32_i32 : i32
            %65 = arith.index_cast %64 : i32 to index
            %66 = affine.apply #map1()[%30, %65]
            %reinterpret_cast_3 = memref.reinterpret_cast %arg4 to offset: [%66], sizes: [32, 16], strides: [128, 1] : memref<?xf32, #hivm.address_space<gm>> to memref<32x16xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
            hivm.hir.wait_flag[<PIPE_MTE1>, <PIPE_MTE2>, %56]
            hivm.hir.nd2nz {dst_continuous} ins(%reinterpret_cast_3 : memref<32x16xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>) outs(%61 : memref<2x2x16x8xf32, #hivm.address_space<cbuf>>)
            hivm.hir.set_flag[<PIPE_MTE2>, <PIPE_MTE1>, <EVENT_ID0>]
            %67 = memref.load %alloca_1[] : memref<i32>
            %68 = arith.cmpi eq, %67, %c0_i32 : i32
            hivm.hir.sync_block_wait[<CUBE>, <PIPE_MTE3>, <PIPE_MTE1>] flag = 1
            hivm.hir.mmadL1 {already_set_real_mkn, fixpipe_for_result_already_inserted = true, hivm.remain_in_l0c, normalized_in_L0C} ins(%63, %61, %68, %c16, %c32, %c16 : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>, memref<2x2x16x8xf32, #hivm.address_space<cbuf>>, i1, index, index, index) outs(%12 : memref<1x1x16x16xf32, #hivm.address_space<cc>>) sync_related_args(%c-1_i64, %c0_i64, %c-1_i64, %56, %c-1_i64, %c-1_i64, %c-1_i64 : i64, i64, i64, i64, i64, i64, i64)
            hivm.hir.sync_block_set[<CUBE>, <PIPE_MTE1>, <PIPE_MTE3>] flag = %58
            %69 = arith.addi %67, %c1_i32 : i32
            memref.store %69, %alloca_1[] : memref<i32>
            %70 = arith.addi %52, %c1_i64 : i64
            memref.store %70, %alloca_0[%c0] : memref<1xi64>
          }
          %32 = memref.load %alloca_0[%c0] : memref<1xi64>
          %33 = arith.remui %32, %c2_i64 : i64
          %34 = arith.index_cast %33 : i64 to index
          %35 = arith.index_cast %34 : index to i1
          %36 = arith.select %35, %c1_i64, %c2_i64 : i64
          %37 = affine.apply #map()[%34]
          %38 = arith.index_cast %37 : index to i64
          %39 = arith.cmpi eq, %33, %c1_i64 : i64
          %40 = arith.select %39, %c6144_i64, %c2048_i64 : i64
          %41 = hivm.hir.pointer_cast(%40) : memref<2x2x16x8xf32, #hivm.address_space<cbuf>>
          %42 = arith.select %39, %c0_i64, %c4096_i64 : i64
          %43 = hivm.hir.pointer_cast(%42) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          %44 = affine.apply #map2()[%30]
          %reinterpret_cast_2 = memref.reinterpret_cast %arg4 to offset: [%44], sizes: [32, 16], strides: [128, 1] : memref<?xf32, #hivm.address_space<gm>> to memref<32x16xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
          hivm.hir.wait_flag[<PIPE_MTE1>, <PIPE_MTE2>, %36]
          hivm.hir.nd2nz {dst_continuous} ins(%reinterpret_cast_2 : memref<32x16xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>) outs(%41 : memref<2x2x16x8xf32, #hivm.address_space<cbuf>>)
          hivm.hir.set_flag[<PIPE_MTE2>, <PIPE_MTE1>, <EVENT_ID0>]
          %45 = memref.load %alloca_1[] : memref<i32>
          %46 = arith.cmpi eq, %45, %c0_i32 : i32
          hivm.hir.sync_block_wait[<CUBE>, <PIPE_MTE3>, <PIPE_MTE1>] flag = 1
          hivm.hir.mmadL1 {already_set_real_mkn, fixpipe_for_result_already_inserted = true, hivm.remain_in_l0c, normalized_in_L0C} ins(%43, %41, %46, %c16, %c32, %c16 : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>, memref<2x2x16x8xf32, #hivm.address_space<cbuf>>, i1, index, index, index) outs(%12 : memref<1x1x16x16xf32, #hivm.address_space<cc>>) sync_related_args(%c-1_i64, %c0_i64, %c-1_i64, %36, %c-1_i64, %c-1_i64, %c-1_i64 : i64, i64, i64, i64, i64, i64, i64)
          hivm.hir.sync_block_set[<CUBE>, <PIPE_MTE1>, <PIPE_MTE3>] flag = %38
          %47 = arith.addi %45, %c1_i32 : i32
          memref.store %47, %alloca_1[] : memref<i32>
          %48 = arith.addi %32, %c2_i64 : i64
          memref.store %48, %alloca_0[%c0] : memref<1xi64>
          hivm.hir.set_flag[<PIPE_M>, <PIPE_FIX>, <EVENT_ID0>]
          %49 = hivm.hir.pointer_cast(%c3232_i64) : memref<8x16xf32, #hivm.address_space<ub>>
          hivm.hir.sync_block_wait[<CUBE>, <PIPE_V>, <PIPE_FIX>] flag = 0
          hivm.hir.wait_flag[<PIPE_M>, <PIPE_FIX>, <EVENT_ID0>]
          hivm.hir.pipe_barrier[<PIPE_FIX>]
          hivm.hir.fixpipe {dma_mode = #hivm.dma_mode<nz2nd>} ins(%12 : memref<1x1x16x16xf32, #hivm.address_space<cc>>) outs(%49 : memref<8x16xf32, #hivm.address_space<ub>>) dual_dst_mode = <ROW_SPLIT>
          hivm.hir.set_flag[<PIPE_FIX>, <PIPE_M>, %15]
          hivm.hir.sync_block_set[<CUBE>, <PIPE_FIX>, <PIPE_V>] flag = 0
          %50 = arith.addi %8, %c1_i64 : i64
          memref.store %50, %alloca[%c0] : memref<1xi64>
        }
        hivm.hir.wait_flag[<PIPE_FIX>, <PIPE_M>, <EVENT_ID0>]
        hivm.hir.wait_flag[<PIPE_FIX>, <PIPE_M>, <EVENT_ID1>]
        hivm.hir.wait_flag[<PIPE_MTE1>, <PIPE_MTE2>, <EVENT_ID1>]
        hivm.hir.wait_flag[<PIPE_MTE1>, <PIPE_MTE2>, <EVENT_ID2>]
      }
      hivm.hir.set_ctrl true at ctrl[60]
    } {autoblockify.subloop}
    hivm.hir.wait_flag[<PIPE_M>, <PIPE_MTE1>, <EVENT_ID0>]
    hivm.hir.wait_flag[<PIPE_M>, <PIPE_MTE1>, <EVENT_ID1>]
    hivm.hir.sync_block_wait[<CUBE>, <PIPE_V>, <PIPE_FIX>] flag = 0
    hivm.hir.pipe_barrier[<PIPE_ALL>]
    return
  }
  func.func @n6_pd1972_combination_kernel_mix_aiv_fused_0_outlined_vf_0(%arg0: memref<8x32xf32, #hivm.address_space<ub>>, %arg1: f32, %arg2: memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>>) attributes {hivm.func_core_type = #hivm.func_core_type<AIV>, hivm.vector_function, no_inline} {
    %c136 = arith.constant 136 : index
    %c1 = arith.constant 1 : index
    %c8 = arith.constant 8 : index
    %c0 = arith.constant 0 : index
    scf.for %arg3 = %c0 to %c8 step %c1 {
      %subview = memref.subview %arg2[0, %arg3, 0] [4, 1, 8] [1, 1, 1] : memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>> to memref<4x1x8xf32, strided<[136, 8, 1], offset: ?>, #hivm.address_space<ub>>
      %subview_0 = memref.subview %arg0[%arg3, 0] [1, 32] [1, 1] : memref<8x32xf32, #hivm.address_space<ub>> to memref<1x32xf32, strided<[32, 1], offset: ?>, #hivm.address_space<ub>>
      %subview_1 = memref.subview %subview_0[0, 0] [1, 32] [1, 1] : memref<1x32xf32, strided<[32, 1], offset: ?>, #hivm.address_space<ub>> to memref<32xf32, #map3, #hivm.address_space<ub>>
      %res = ave.hir.vload <NORM> %subview_1[%c0] {functionType = #ave.func_dist_type<norm>} : memref<32xf32, #map3, #hivm.address_space<ub>> into vector<64xf32>
      %0 = ave.hir.pge <ALL> {functionType = #ave.func_dist_type<pb32>} : vector<64xi1>
      %1 = ave.hir.vmuls %res, %arg1, %0 : vector<64xf32>, f32, vector<64xi1>
      %subview_2 = memref.subview %subview[0, 0, 0] [4, 1, 8] [1, 1, 1] : memref<4x1x8xf32, strided<[136, 8, 1], offset: ?>, #hivm.address_space<ub>> to memref<4x8xf32, #map4, #hivm.address_space<ub>>
      %2 = ave.hir.pge <H> {functionType = #ave.func_dist_type<pb32>} : vector<64xi1>
      ave.hir.store_with_stride %subview_2[%c0, %c0], %c136, %2, %1 {functionType = #ave.func_dist_type<norm>} : memref<4x8xf32, #map4, #hivm.address_space<ub>>, vector<64xi1>, vector<64xf32>
    }
    return
  }
  func.func @n6_pd1972_combination_kernel_mix_aiv_fused_1_outlined_vf_0(%arg0: memref<8x16xf32, #hivm.address_space<ub>>) attributes {hfusion.has_fill, hivm.func_core_type = #hivm.func_core_type<AIV>, hivm.vector_function, no_inline} {
    %c0 = arith.constant 0 : index
    %c8 = arith.constant 8 : index
    %c1 = arith.constant 1 : index
    %cst = arith.constant 0.000000e+00 : f32
    %0 = ave.hir.pge <ALL> {functionType = #ave.func_dist_type<pb32>} : vector<64xi1>
    %1 = ave.hir.broadcast %cst, %0 : f32, vector<64xi1> -> vector<64xf32>
    scf.for %arg1 = %c0 to %c8 step %c1 {
      %subview = memref.subview %arg0[%arg1, 0] [1, 16] [1, 1] : memref<8x16xf32, #hivm.address_space<ub>> to memref<1x16xf32, strided<[16, 1], offset: ?>, #hivm.address_space<ub>>
      %2 = ave.hir.pge <VL16> {functionType = #ave.func_dist_type<pb32>, mask_op_idx = 0 : i32} : vector<64xi1>
      %subview_0 = memref.subview %subview[0, 0] [1, 16] [1, 1] : memref<1x16xf32, strided<[16, 1], offset: ?>, #hivm.address_space<ub>> to memref<16xf32, #map3, #hivm.address_space<ub>>
      ave.hir.masked_store <NORM_B32> %subview_0[%c0], %2, %1 {functionType = #ave.func_dist_type<norm>} : memref<16xf32, #map3, #hivm.address_space<ub>>, vector<64xi1>, vector<64xf32>
    }
    return
  }
  func.func @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_0(%arg0: memref<8x32xf32, #hivm.address_space<ub>>) attributes {hfusion.has_fill, hivm.func_core_type = #hivm.func_core_type<AIV>, hivm.vector_function, no_inline} {
    %c0 = arith.constant 0 : index
    %c8 = arith.constant 8 : index
    %c1 = arith.constant 1 : index
    %cst = arith.constant 0.000000e+00 : f32
    %0 = ave.hir.pge <ALL> {functionType = #ave.func_dist_type<pb32>} : vector<64xi1>
    %1 = ave.hir.broadcast %cst, %0 : f32, vector<64xi1> -> vector<64xf32>
    scf.for %arg1 = %c0 to %c8 step %c1 {
      %subview = memref.subview %arg0[%arg1, 0] [1, 32] [1, 1] : memref<8x32xf32, #hivm.address_space<ub>> to memref<1x32xf32, strided<[32, 1], offset: ?>, #hivm.address_space<ub>>
      %2 = ave.hir.pge <H> {functionType = #ave.func_dist_type<pb32>, mask_op_idx = 0 : i32} : vector<64xi1>
      %subview_0 = memref.subview %subview[0, 0] [1, 32] [1, 1] : memref<1x32xf32, strided<[32, 1], offset: ?>, #hivm.address_space<ub>> to memref<32xf32, #map3, #hivm.address_space<ub>>
      ave.hir.masked_store <NORM_B32> %subview_0[%c0], %2, %1 {functionType = #ave.func_dist_type<norm>} : memref<32xf32, #map3, #hivm.address_space<ub>>, vector<64xi1>, vector<64xf32>
    }
    return
  }
  func.func @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_1(%arg0: memref<8x16xf32, #hivm.address_space<ub>>, %arg1: memref<8xf32, #hivm.address_space<ub>>) attributes {hivm.func_core_type = #hivm.func_core_type<AIV>, hivm.vector_function, no_inline} {
    %c0 = arith.constant 0 : index
    %c8 = arith.constant 8 : index
    %c1 = arith.constant 1 : index
    %cst = arith.constant 0.000000e+00 : f32
    %0 = ave.hir.pge <ALL> {functionType = #ave.func_dist_type<pb32>} : vector<64xi1>
    %1 = ave.hir.broadcast %cst, %0 : f32, vector<64xi1> -> vector<64xf32>
    scf.for %arg2 = %c0 to %c8 step %c1 {
      %subview = memref.subview %arg1[%arg2] [1] [1] : memref<8xf32, #hivm.address_space<ub>> to memref<1xf32, strided<[1], offset: ?>, #hivm.address_space<ub>>
      %subview_0 = memref.subview %arg0[%arg2, 0] [1, 16] [1, 1] : memref<8x16xf32, #hivm.address_space<ub>> to memref<1x16xf32, strided<[16, 1], offset: ?>, #hivm.address_space<ub>>
      %2 = ave.hir.pge <VL16> {functionType = #ave.func_dist_type<pb32>} : vector<64xi1>
      %subview_1 = memref.subview %subview_0[0, 0] [1, 16] [1, 1] : memref<1x16xf32, strided<[16, 1], offset: ?>, #hivm.address_space<ub>> to memref<16xf32, #map3, #hivm.address_space<ub>>
      %res = ave.hir.vload <NORM> %subview_1[%c0] {functionType = #ave.func_dist_type<norm>} : memref<16xf32, #map3, #hivm.address_space<ub>> into vector<64xf32>
      %3 = ave.hir.vsel %2, %res, %1 : vector<64xi1>, vector<64xf32>
      %subview_2 = memref.subview %subview[0] [1] [1] : memref<1xf32, strided<[1], offset: ?>, #hivm.address_space<ub>> to memref<f32, strided<[], offset: ?>, #hivm.address_space<ub>>
      %4 = ave.hir.pge <ALL> {functionType = #ave.func_dist_type<pb32>} : vector<64xi1>
      %5 = ave.hir.reduction <add>, %3, %4 : vector<64xf32>, vector<64xi1> -> vector<64xf32>
      %6 = builtin.unrealized_conversion_cast %5 : vector<64xf32> to vector<1xf32>
      %7 = ave.hir.pge <VL1> {functionType = #ave.func_dist_type<pb32>} : vector<1xi1>
      ave.hir.masked_store <ONEPT_B32> %subview_2[], %7, %6 {ave.unaligned_ub_access = #ave.unaligned_ub_access, functionType = #ave.func_dist_type<norm>, hivm.is_continuous} : memref<f32, strided<[], offset: ?>, #hivm.address_space<ub>>, vector<1xi1>, vector<1xf32>
    }
    return
  }
  func.func @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_2(%arg0: memref<8xf32, #hivm.address_space<ub>>, %arg1: memref<8xf32, #hivm.address_space<ub>>, %arg2: memref<8xf32, #hivm.address_space<ub>>) attributes {hivm.func_core_type = #hivm.func_core_type<AIV>, hivm.vector_function, no_inline} {
    %c0 = arith.constant 0 : index
    %0 = ave.hir.pge <VL8> {functionType = #ave.func_dist_type<pb32>, mask_op_idx = 0 : i32} : vector<64xi1>
    %res = ave.hir.vload <NORM> %arg0[%c0] {functionType = #ave.func_dist_type<norm>} : memref<8xf32, #hivm.address_space<ub>> into vector<64xf32>
    %res_0 = ave.hir.vload <NORM> %arg1[%c0] {functionType = #ave.func_dist_type<norm>} : memref<8xf32, #hivm.address_space<ub>> into vector<64xf32>
    %1 = ave.hir.vadd %res, %res_0, %0 : vector<64xf32>, vector<64xi1>
    ave.hir.masked_store <NORM_B32> %arg2[%c0], %0, %1 {functionType = #ave.func_dist_type<norm>} : memref<8xf32, #hivm.address_space<ub>>, vector<64xi1>, vector<64xf32>
    return
  }
  func.func @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_3(%arg0: memref<8xf32, #hivm.address_space<ub>>) attributes {hfusion.has_fill, hivm.func_core_type = #hivm.func_core_type<AIV>, hivm.vector_function, no_inline} {
    %c0 = arith.constant 0 : index
    %cst = arith.constant 0.000000e+00 : f32
    %0 = ave.hir.pge <ALL> {functionType = #ave.func_dist_type<pb32>} : vector<64xi1>
    %1 = ave.hir.broadcast %cst, %0 : f32, vector<64xi1> -> vector<64xf32>
    %2 = ave.hir.pge <VL8> {functionType = #ave.func_dist_type<pb32>, mask_op_idx = 0 : i32} : vector<64xi1>
    ave.hir.masked_store <NORM_B32> %arg0[%c0], %2, %1 {functionType = #ave.func_dist_type<norm>} : memref<8xf32, #hivm.address_space<ub>>, vector<64xi1>, vector<64xf32>
    return
  }
  func.func @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_4(%arg0: memref<8xf32, #hivm.address_space<ub>>, %arg1: memref<8xf32, #hivm.address_space<ub>>, %arg2: memref<8xf32, #hivm.address_space<ub>>) attributes {hivm.func_core_type = #hivm.func_core_type<AIV>, hivm.vector_function, no_inline} {
    %c0 = arith.constant 0 : index
    %0 = ave.hir.pge <VL8> {functionType = #ave.func_dist_type<pb32>, mask_op_idx = 0 : i32} : vector<64xi1>
    %res = ave.hir.vload <NORM> %arg0[%c0] {functionType = #ave.func_dist_type<norm>} : memref<8xf32, #hivm.address_space<ub>> into vector<64xf32>
    %res_0 = ave.hir.vload <NORM> %arg1[%c0] {functionType = #ave.func_dist_type<norm>} : memref<8xf32, #hivm.address_space<ub>> into vector<64xf32>
    %1 = ave.hir.vadd %res, %res_0, %0 : vector<64xf32>, vector<64xi1>
    ave.hir.masked_store <NORM_B32> %arg2[%c0], %0, %1 {functionType = #ave.func_dist_type<norm>} : memref<8xf32, #hivm.address_space<ub>>, vector<64xi1>, vector<64xf32>
    return
  }
  func.func @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_5(%arg0: memref<8xf32, #hivm.address_space<ub>>) attributes {hfusion.has_fill, hivm.func_core_type = #hivm.func_core_type<AIV>, hivm.vector_function, no_inline} {
    %c0 = arith.constant 0 : index
    %cst = arith.constant 0.000000e+00 : f32
    %0 = ave.hir.pge <ALL> {functionType = #ave.func_dist_type<pb32>} : vector<64xi1>
    %1 = ave.hir.broadcast %cst, %0 : f32, vector<64xi1> -> vector<64xf32>
    %2 = ave.hir.pge <VL8> {functionType = #ave.func_dist_type<pb32>, mask_op_idx = 0 : i32} : vector<64xi1>
    ave.hir.masked_store <NORM_B32> %arg0[%c0], %2, %1 {functionType = #ave.func_dist_type<norm>} : memref<8xf32, #hivm.address_space<ub>>, vector<64xi1>, vector<64xf32>
    return
  }
  func.func @n6_pd1972_combination_kernel_mix_aiv(%arg0: memref<?xi8, #hivm.address_space<gm>> {hacc.arg_type = #hacc.arg_type<sync_block_lock>}, %arg1: memref<?xi8, #hivm.address_space<gm>> {hacc.arg_type = #hacc.arg_type<workspace>}, %arg2: memref<?xf32, #hivm.address_space<gm>> {tt.tensor_kind = 0 : i32}, %arg3: memref<?xf32, #hivm.address_space<gm>> {tt.tensor_kind = 0 : i32}, %arg4: memref<?xf32, #hivm.address_space<gm>> {tt.tensor_kind = 0 : i32}, %arg5: memref<?xf32, #hivm.address_space<gm>> {tt.tensor_kind = 0 : i32}, %arg6: memref<?xf32, #hivm.address_space<gm>> {tt.tensor_kind = 1 : i32}, %arg7: i32, %arg8: i32, %arg9: i32, %arg10: i32, %arg11: i32) attributes {DirectlyUsedGMArgIdxList = [6], SyncBlockLockArgIdx = 0 : i64, WorkspaceArgIdx = 1 : i64, func_dyn_memref_args = dense<[true, true, true, true, true, true, true, false, false, false, false, false]> : vector<12xi1>, hacc.entry, hacc.function_kind = #hacc.function_kind<DEVICE>, hivm.func_core_type = #hivm.func_core_type<AIV>, hivm.part_of_mix, hivm.vf_mode = #hivm.vf_mode<MIX>, mix_mode = "mix", parallel_mode = "mix_simd_simt"} {
    %c5376_i64 = arith.constant 5376 : i64
    %c4320_i64 = arith.constant 4320 : i64
    %c2_i32 = arith.constant 2 : i32
    %c1_i64 = arith.constant 1 : i64
    %c4_i64 = arith.constant 4 : i64
    %c28_i32 = arith.constant 28 : i32
    %c1_i32 = arith.constant 1 : i32
    %c4_i32 = arith.constant 4 : i32
    %c8_i32 = arith.constant 8 : i32
    %c0_i32 = arith.constant 0 : i32
    %c16_i64 = arith.constant 16 : i64
    %c32_i32 = arith.constant 32 : i32
    %cst = arith.constant 0.000000e+00 : f32
    %c128 = arith.constant 128 : index
    %c32 = arith.constant 32 : index
    %c16 = arith.constant 16 : index
    %c3_i64 = arith.constant 3 : i64
    %c16_i32 = arith.constant 16 : i32
    %c8_i64 = arith.constant 8 : i64
    %c8 = arith.constant 8 : index
    %c4288_i64 = arith.constant 4288 : i64
    %c4096_i64 = arith.constant 4096 : i64
    %c32_i64 = arith.constant 32 : i64
    %c4352_i64 = arith.constant 4352 : i64
    %c1056_i64 = arith.constant 1056 : i64
    %c3232_i64 = arith.constant 3232 : i64
    %c3744_i64 = arith.constant 3744 : i64
    %c4256_i64 = arith.constant 4256 : i64
    %c2_i64 = arith.constant 2 : i64
    %c0 = arith.constant 0 : index
    %c0_i64 = arith.constant 0 : i64
    %alloca = memref.alloca() : memref<1xi64>
    memref.store %c0_i64, %alloca[%c0] : memref<1xi64>
    %0 = hivm.hir.pointer_cast(%c4320_i64) : memref<8xf32, #hivm.address_space<ub>>
    %1 = hivm.hir.pointer_cast(%c5376_i64) : memref<8xf32, #hivm.address_space<ub>>
    %alloca_0 = memref.alloca() : memref<1xi64>
    memref.store %c0_i64, %alloca_0[%c0] : memref<1xi64>
    %2 = arith.muli %arg9, %arg10 : i32
    %3 = arith.muli %2, %arg11 : i32
    %4 = hivm.hir.get_block_idx -> i64
    %5 = arith.trunci %4 : i64 to i32
    %6 = hivm.hir.get_sub_block_idx -> i64
    %7 = arith.index_cast %6 : i64 to index
    %8 = affine.apply #map5()[%7]
    %9 = hivm.hir.pointer_cast(%c0_i64) : memref<8xf32, #hivm.address_space<ub>>
    call @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_5(%9) {hivm.vector_function, no_inline} : (memref<8xf32, #hivm.address_space<ub>>) -> ()
    hivm.hir.sync_block_set[<VECTOR>, <PIPE_V>, <PIPE_FIX>] flag = 0
    hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID3>]
    hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID4>]
    %reinterpret_cast = memref.reinterpret_cast %arg3 to offset: [0], sizes: [1], strides: [1] : memref<?xf32, #hivm.address_space<gm>> to memref<1xf32, strided<[1]>, #hivm.address_space<gm>>
    %24 = memref.load %reinterpret_cast[%c0] : memref<1xf32, strided<[1]>, #hivm.address_space<gm>>
    scf.for %arg12 = %5 to %3 step %c28_i32  : i32 {
      %10 = memref.load %alloca[%c0] : memref<1xi64>
      %11 = arith.remui %10, %c2_i64 : i64
      %12 = arith.index_cast %11 : i64 to index
      %13 = arith.cmpi eq, %11, %c1_i64 : i64
      %14 = arith.select %13, %1, %0 : memref<8xf32, #hivm.address_space<ub>>
      %15 = arith.index_cast %12 : index to i1
      %16 = arith.select %15, %c3_i64, %c4_i64 : i64
      hivm.hir.set_ctrl false at ctrl[60]
      hivm.hir.set_ctrl true at ctrl[48]
      %17 = arith.remsi %arg12, %arg9 : i32
      %18 = arith.cmpi slt, %17, %arg8 : i32
      scf.if %18 {
        %20 = arith.muli %17, %c16_i32 : i32
        %21 = arith.index_cast %20 : i32 to index
        %22 = affine.apply #map6()[%21]
        %23 = affine.apply #map7()[%21]
        %25 = hivm.hir.pointer_cast(%c4288_i64) : memref<8xf32, #hivm.address_space<ub>>
        hivm.hir.copy ins(%9 : memref<8xf32, #hivm.address_space<ub>>) outs(%25 : memref<8xf32, #hivm.address_space<ub>>)
        hivm.hir.set_flag[<PIPE_MTE3>, <PIPE_V>, <EVENT_ID0>]
        hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID1>]
        hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID2>]
        %26 = scf.for %arg13 = %c0_i32 to %c8_i32 step %c1_i32 iter_args(%arg14 = %25) -> (memref<8xf32, #hivm.address_space<ub>>)  : i32 {
          %alloca_3 = memref.alloca() {normalize_matmul_counter = 0 : i32} : memref<i32>
          memref.store %c0_i32, %alloca_3[] : memref<i32>
          %44 = memref.load %alloca_0[%c0] : memref<1xi64>
          %45 = arith.remui %44, %c2_i64 : i64
          %46 = arith.index_cast %45 : i64 to index
          %47 = arith.index_cast %46 : index to i1
          %48 = arith.select %47, %c1_i64, %c2_i64 : i64
          %49 = affine.apply #map8()[%46]
          %50 = arith.index_cast %49 : index to i64
          %51 = arith.cmpi eq, %45, %c1_i64 : i64
          %52 = arith.select %51, %c4352_i64, %c32_i64 : i64
          %53 = hivm.hir.pointer_cast(%52) : memref<8x32xf32, #hivm.address_space<ub>>
          %54 = arith.select %51, %c4096_i64, %c0_i64 : i64
          %55 = hivm.hir.pointer_cast(%54) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          %subview_4 = memref.subview %55[0, 0, %8, 0] [4, 1, 8, 8] [1, 1, 1, 1] {to_be_bubbled_slice} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>> to memref<4x1x8x8xf32, strided<[128, 128, 8, 1], offset: ?>, #hivm.address_space<cbuf>>
          %56 = affine.apply #map9()[%21]
          %reinterpret_cast_5 = memref.reinterpret_cast %arg2 to offset: [%56], sizes: [16, 32], strides: [128, 1] : memref<?xf32, #hivm.address_space<gm>> to memref<16x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
          %57 = arith.maxsi %21, %c128 : index
          %58 = arith.minsi %23, %57 : index
          %59 = affine.apply #map10()[%58, %21]
          %60 = arith.minsi %59, %c16 : index
          %61 = arith.maxsi %60, %c0 : index
          %62 = arith.cmpi slt, %61, %c16 : index
          %63 = arith.minsi %8, %61 : index
          %64 = affine.apply #map10()[%61, %63]
          %65 = arith.minsi %64, %c8 : index
          %subview_6 = memref.subview %reinterpret_cast_5[%8, 0] [%65, 32] [1, 1] : memref<16x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>> to memref<?x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
          %subview_7 = memref.subview %53[0, 0] [%65, 32] [1, 1] : memref<8x32xf32, #hivm.address_space<ub>> to memref<?x32xf32, strided<[32, 1]>, #hivm.address_space<ub>>
          scf.if %62 {
            func.call @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_0(%53) {hivm.vector_function, no_inline} : (memref<8x32xf32, #hivm.address_space<ub>>) -> ()
            hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID0>]
            hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID0>]
          } {hivm.unlikely_condition}
          hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, %48]
          hivm.hir.load ins(%subview_6 : memref<?x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>) outs(%subview_7 : memref<?x32xf32, strided<[32, 1]>, #hivm.address_space<ub>>) pad_mode = <PadValue> pad_value = %cst : f32
          hivm.hir.set_flag[<PIPE_MTE2>, <PIPE_V>, <EVENT_ID0>]
          %66 = hivm.hir.pointer_cast(%c1056_i64) : memref<4x17x8x1xf32, #hivm.address_space<ub>>
          %subview_8 = memref.subview %66[0, 0, 0, 0] [4, 8, 8, 1] [1, 1, 1, 1] : memref<4x17x8x1xf32, #hivm.address_space<ub>> to memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>>
          hivm.hir.wait_flag[<PIPE_MTE3>, <PIPE_V>, <EVENT_ID0>]
          hivm.hir.wait_flag[<PIPE_MTE2>, <PIPE_V>, <EVENT_ID0>]
          func.call @n6_pd1972_combination_kernel_mix_aiv_fused_0_outlined_vf_0(%53, %24, %subview_8) {hivm.vector_function, no_inline} : (memref<8x32xf32, #hivm.address_space<ub>>, f32, memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>>) -> ()
          hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE3>, <EVENT_ID0>]
          hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, %48]
          %expand_shape = memref.expand_shape %subview_8 [[0], [1, 2], [3]] output_shape [4, 1, 8, 8] : memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>> into memref<4x1x8x8xf32, strided<[136, 64, 8, 1]>, #hivm.address_space<ub>>
          %collapse_shape = memref.collapse_shape %expand_shape [[0, 1], [2, 3]] : memref<4x1x8x8xf32, strided<[136, 64, 8, 1]>, #hivm.address_space<ub>> into memref<4x64xf32, strided<[136, 1]>, #hivm.address_space<ub>>
          %collapse_shape_9 = memref.collapse_shape %subview_4 [[0, 1], [2, 3]] : memref<4x1x8x8xf32, strided<[128, 128, 8, 1], offset: ?>, #hivm.address_space<cbuf>> into memref<4x64xf32, strided<[128, 1], offset: ?>, #hivm.address_space<cbuf>>
          hivm.hir.sync_block_wait[<VECTOR>, <PIPE_MTE1>, <PIPE_MTE3>] flag = %50
          hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE3>, <EVENT_ID0>]
          hivm.hir.copy ins(%collapse_shape : memref<4x64xf32, strided<[136, 1]>, #hivm.address_space<ub>>) outs(%collapse_shape_9 : memref<4x64xf32, strided<[128, 1], offset: ?>, #hivm.address_space<cbuf>>) {"hivm.inserted-copy", tiled_op}
          hivm.hir.set_flag[<PIPE_MTE3>, <PIPE_V>, <EVENT_ID0>]
          hivm.hir.sync_block_set[<VECTOR>, <PIPE_MTE3>, <PIPE_MTE1>] flag = 1
          %67 = arith.addi %44, %c1_i64 : i64
          memref.store %67, %alloca_0[%c0] : memref<1xi64>
          %68 = arith.remui %67, %c2_i64 : i64
          %69 = arith.index_cast %68 : i64 to index
          %70 = arith.index_cast %69 : index to i1
          %71 = arith.select %70, %c1_i64, %c2_i64 : i64
          %72 = affine.apply #map8()[%69]
          %73 = arith.index_cast %72 : index to i64
          %74 = arith.cmpi eq, %68, %c1_i64 : i64
          %75 = arith.select %74, %c4352_i64, %c32_i64 : i64
          %76 = hivm.hir.pointer_cast(%75) : memref<8x32xf32, #hivm.address_space<ub>>
          %77 = arith.select %74, %c4096_i64, %c0_i64 : i64
          %78 = hivm.hir.pointer_cast(%77) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          %subview_10 = memref.subview %78[0, 0, %8, 0] [4, 1, 8, 8] [1, 1, 1, 1] {to_be_bubbled_slice} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>> to memref<4x1x8x8xf32, strided<[128, 128, 8, 1], offset: ?>, #hivm.address_space<cbuf>>
          %79 = affine.apply #map11()[%21]
          %reinterpret_cast_11 = memref.reinterpret_cast %arg2 to offset: [%79], sizes: [16, 32], strides: [128, 1] : memref<?xf32, #hivm.address_space<gm>> to memref<16x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
          %subview_12 = memref.subview %reinterpret_cast_11[%8, 0] [%65, 32] [1, 1] : memref<16x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>> to memref<?x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
          %subview_13 = memref.subview %76[0, 0] [%65, 32] [1, 1] : memref<8x32xf32, #hivm.address_space<ub>> to memref<?x32xf32, strided<[32, 1]>, #hivm.address_space<ub>>
          scf.if %62 {
            func.call @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_0(%76) {hivm.vector_function, no_inline} : (memref<8x32xf32, #hivm.address_space<ub>>) -> ()
            hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID0>]
            hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID0>]
          } {hivm.unlikely_condition}
          hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, %71]
          hivm.hir.load ins(%subview_12 : memref<?x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>) outs(%subview_13 : memref<?x32xf32, strided<[32, 1]>, #hivm.address_space<ub>>) pad_mode = <PadValue> pad_value = %cst : f32
          hivm.hir.set_flag[<PIPE_MTE2>, <PIPE_V>, <EVENT_ID0>]
          %80 = hivm.hir.pointer_cast(%c1056_i64) : memref<4x17x8x1xf32, #hivm.address_space<ub>>
          %subview_14 = memref.subview %80[0, 0, 0, 0] [4, 8, 8, 1] [1, 1, 1, 1] : memref<4x17x8x1xf32, #hivm.address_space<ub>> to memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>>
          hivm.hir.wait_flag[<PIPE_MTE3>, <PIPE_V>, <EVENT_ID0>]
          hivm.hir.wait_flag[<PIPE_MTE2>, <PIPE_V>, <EVENT_ID0>]
          func.call @n6_pd1972_combination_kernel_mix_aiv_fused_0_outlined_vf_0(%76, %24, %subview_14) {hivm.vector_function, no_inline} : (memref<8x32xf32, #hivm.address_space<ub>>, f32, memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>>) -> ()
          hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE3>, <EVENT_ID0>]
          hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, %71]
          %expand_shape_15 = memref.expand_shape %subview_14 [[0], [1, 2], [3]] output_shape [4, 1, 8, 8] : memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>> into memref<4x1x8x8xf32, strided<[136, 64, 8, 1]>, #hivm.address_space<ub>>
          %collapse_shape_16 = memref.collapse_shape %expand_shape_15 [[0, 1], [2, 3]] : memref<4x1x8x8xf32, strided<[136, 64, 8, 1]>, #hivm.address_space<ub>> into memref<4x64xf32, strided<[136, 1]>, #hivm.address_space<ub>>
          %collapse_shape_17 = memref.collapse_shape %subview_10 [[0, 1], [2, 3]] : memref<4x1x8x8xf32, strided<[128, 128, 8, 1], offset: ?>, #hivm.address_space<cbuf>> into memref<4x64xf32, strided<[128, 1], offset: ?>, #hivm.address_space<cbuf>>
          hivm.hir.sync_block_wait[<VECTOR>, <PIPE_MTE1>, <PIPE_MTE3>] flag = %73
          hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE3>, <EVENT_ID0>]
          hivm.hir.copy ins(%collapse_shape_16 : memref<4x64xf32, strided<[136, 1]>, #hivm.address_space<ub>>) outs(%collapse_shape_17 : memref<4x64xf32, strided<[128, 1], offset: ?>, #hivm.address_space<cbuf>>) {"hivm.inserted-copy", tiled_op}
          hivm.hir.set_flag[<PIPE_MTE3>, <PIPE_V>, <EVENT_ID0>]
          hivm.hir.sync_block_set[<VECTOR>, <PIPE_MTE3>, <PIPE_MTE1>] flag = 1
          memref.store %c1_i32, %alloca_3[] : memref<i32>
          %81 = arith.addi %44, %c2_i64 : i64
          memref.store %81, %alloca_0[%c0] : memref<1xi64>
          scf.for %arg15 = %c2_i32 to %c4_i32 step %c1_i32  : i32 {
            %90 = memref.load %alloca_0[%c0] : memref<1xi64>
            %91 = arith.remui %90, %c2_i64 : i64
            %92 = arith.index_cast %91 : i64 to index
            %93 = arith.index_cast %92 : index to i1
            %94 = arith.select %93, %c1_i64, %c2_i64 : i64
            %95 = affine.apply #map8()[%92]
            %96 = arith.index_cast %95 : index to i64
            %97 = arith.cmpi eq, %91, %c1_i64 : i64
            %98 = arith.select %97, %c4352_i64, %c32_i64 : i64
            %99 = hivm.hir.pointer_cast(%98) : memref<8x32xf32, #hivm.address_space<ub>>
            %100 = arith.select %97, %c4096_i64, %c0_i64 : i64
            %101 = hivm.hir.pointer_cast(%100) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
            %subview_18 = memref.subview %101[0, 0, %8, 0] [4, 1, 8, 8] [1, 1, 1, 1] {to_be_bubbled_slice} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>> to memref<4x1x8x8xf32, strided<[128, 128, 8, 1], offset: ?>, #hivm.address_space<cbuf>>
            %102 = arith.muli %arg15, %c32_i32 : i32
            %103 = arith.index_cast %102 : i32 to index
            %104 = affine.apply #map1()[%103, %21]
            %reinterpret_cast_19 = memref.reinterpret_cast %arg2 to offset: [%104], sizes: [16, 32], strides: [128, 1] : memref<?xf32, #hivm.address_space<gm>> to memref<16x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
            %subview_20 = memref.subview %reinterpret_cast_19[%8, 0] [%65, 32] [1, 1] : memref<16x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>> to memref<?x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
            %subview_21 = memref.subview %99[0, 0] [%65, 32] [1, 1] : memref<8x32xf32, #hivm.address_space<ub>> to memref<?x32xf32, strided<[32, 1]>, #hivm.address_space<ub>>
            scf.if %62 {
              func.call @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_0(%99) {hivm.vector_function, no_inline} : (memref<8x32xf32, #hivm.address_space<ub>>) -> ()
              hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID0>]
              hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID0>]
            } {hivm.unlikely_condition}
            hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, %94]
            hivm.hir.load ins(%subview_20 : memref<?x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>) outs(%subview_21 : memref<?x32xf32, strided<[32, 1]>, #hivm.address_space<ub>>) pad_mode = <PadValue> pad_value = %cst : f32
            hivm.hir.set_flag[<PIPE_MTE2>, <PIPE_V>, <EVENT_ID0>]
            %105 = hivm.hir.pointer_cast(%c1056_i64) : memref<4x17x8x1xf32, #hivm.address_space<ub>>
            %subview_22 = memref.subview %105[0, 0, 0, 0] [4, 8, 8, 1] [1, 1, 1, 1] : memref<4x17x8x1xf32, #hivm.address_space<ub>> to memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>>
            hivm.hir.wait_flag[<PIPE_MTE3>, <PIPE_V>, <EVENT_ID0>]
            hivm.hir.wait_flag[<PIPE_MTE2>, <PIPE_V>, <EVENT_ID0>]
            func.call @n6_pd1972_combination_kernel_mix_aiv_fused_0_outlined_vf_0(%99, %24, %subview_22) {hivm.vector_function, no_inline} : (memref<8x32xf32, #hivm.address_space<ub>>, f32, memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>>) -> ()
            hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE3>, <EVENT_ID0>]
            hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, %94]
            %expand_shape_23 = memref.expand_shape %subview_22 [[0], [1, 2], [3]] output_shape [4, 1, 8, 8] : memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>> into memref<4x1x8x8xf32, strided<[136, 64, 8, 1]>, #hivm.address_space<ub>>
            %collapse_shape_24 = memref.collapse_shape %expand_shape_23 [[0, 1], [2, 3]] : memref<4x1x8x8xf32, strided<[136, 64, 8, 1]>, #hivm.address_space<ub>> into memref<4x64xf32, strided<[136, 1]>, #hivm.address_space<ub>>
            %collapse_shape_25 = memref.collapse_shape %subview_18 [[0, 1], [2, 3]] : memref<4x1x8x8xf32, strided<[128, 128, 8, 1], offset: ?>, #hivm.address_space<cbuf>> into memref<4x64xf32, strided<[128, 1], offset: ?>, #hivm.address_space<cbuf>>
            hivm.hir.sync_block_wait[<VECTOR>, <PIPE_MTE1>, <PIPE_MTE3>] flag = %96
            hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE3>, <EVENT_ID0>]
            hivm.hir.copy ins(%collapse_shape_24 : memref<4x64xf32, strided<[136, 1]>, #hivm.address_space<ub>>) outs(%collapse_shape_25 : memref<4x64xf32, strided<[128, 1], offset: ?>, #hivm.address_space<cbuf>>) {"hivm.inserted-copy", tiled_op}
            hivm.hir.set_flag[<PIPE_MTE3>, <PIPE_V>, <EVENT_ID0>]
            hivm.hir.sync_block_set[<VECTOR>, <PIPE_MTE3>, <PIPE_MTE1>] flag = 1
            %106 = memref.load %alloca_3[] : memref<i32>
            %107 = arith.addi %106, %c1_i32 : i32
            memref.store %107, %alloca_3[] : memref<i32>
            %108 = arith.addi %90, %c1_i64 : i64
            memref.store %108, %alloca_0[%c0] : memref<1xi64>
          }
          %82 = memref.load %alloca_0[%c0] : memref<1xi64>
          %83 = memref.load %alloca_3[] : memref<i32>
          %84 = arith.addi %83, %c1_i32 : i32
          memref.store %84, %alloca_3[] : memref<i32>
          %85 = arith.addi %82, %c2_i64 : i64
          memref.store %85, %alloca_0[%c0] : memref<1xi64>
          %86 = hivm.hir.pointer_cast(%c3232_i64) : memref<8x16xf32, #hivm.address_space<ub>>
          %87 = hivm.hir.pointer_cast(%c3744_i64) : memref<8x16xf32, #hivm.address_space<ub>>
          hivm.hir.sync_block_wait[<VECTOR>, <PIPE_FIX>, <PIPE_V>] flag = 0
          hivm.hir.copy ins(%86 : memref<8x16xf32, #hivm.address_space<ub>>) outs(%87 : memref<8x16xf32, #hivm.address_space<ub>>)
          hivm.hir.sync_block_set[<VECTOR>, <PIPE_V>, <PIPE_FIX>] flag = 0
          %88 = hivm.hir.pointer_cast(%c4256_i64) : memref<8xf32, #hivm.address_space<ub>>
          func.call @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_1(%87, %88) {hivm.vector_function, no_inline} : (memref<8x16xf32, #hivm.address_space<ub>>, memref<8xf32, #hivm.address_space<ub>>) -> ()
          %89 = hivm.hir.pointer_cast(%c4288_i64) : memref<8xf32, #hivm.address_space<ub>>
          func.call @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_2(%arg14, %88, %89) {hivm.vector_function, no_inline} : (memref<8xf32, #hivm.address_space<ub>>, memref<8xf32, #hivm.address_space<ub>>, memref<8xf32, #hivm.address_space<ub>>) -> ()
          scf.yield %89 : memref<8xf32, #hivm.address_space<ub>>
        }
        hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID1>]
        hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID2>]
        hivm.hir.wait_flag[<PIPE_MTE3>, <PIPE_V>, <EVENT_ID0>]
        %reinterpret_cast_1 = memref.reinterpret_cast %arg5 to offset: [%21], sizes: [16], strides: [1] : memref<?xf32, #hivm.address_space<gm>> to memref<16xf32, strided<[1], offset: ?>, #hivm.address_space<gm>>
        %27 = arith.maxsi %21, %c32 : index
        %28 = arith.minsi %23, %27 : index
        %29 = affine.apply #map10()[%28, %21]
        %30 = arith.cmpi slt, %29, %c16 : index
        %31 = arith.minsi %8, %29 : index
        %32 = affine.apply #map12()[%31, %28, %21]
        %33 = arith.minsi %32, %c8 : index
        %subview = memref.subview %reinterpret_cast_1[%8] [%33] [1] : memref<16xf32, strided<[1], offset: ?>, #hivm.address_space<gm>> to memref<?xf32, strided<[1], offset: ?>, #hivm.address_space<gm>>
        %subview_2 = memref.subview %14[0] [%33] [1] : memref<8xf32, #hivm.address_space<ub>> to memref<?xf32, strided<[1]>, #hivm.address_space<ub>>
        scf.if %30 {
          func.call @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_3(%14) {hivm.vector_function, no_inline} : (memref<8xf32, #hivm.address_space<ub>>) -> ()
          hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID0>]
          hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID0>]
        } {hivm.unlikely_condition}
        hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, %16]
        hivm.hir.load ins(%subview : memref<?xf32, strided<[1], offset: ?>, #hivm.address_space<gm>>) outs(%subview_2 : memref<?xf32, strided<[1]>, #hivm.address_space<ub>>) pad_mode = <PadValue> pad_value = %cst : f32
        hivm.hir.set_flag[<PIPE_MTE2>, <PIPE_V>, <EVENT_ID0>]
        hivm.hir.wait_flag[<PIPE_MTE2>, <PIPE_V>, <EVENT_ID0>]
        func.call @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_4(%26, %14, %14) {hivm.vector_function, no_inline} : (memref<8xf32, #hivm.address_space<ub>>, memref<8xf32, #hivm.address_space<ub>>, memref<8xf32, #hivm.address_space<ub>>) -> ()
        %34 = arith.index_cast %22 : index to i64
        %35 = arith.index_cast %29 : index to i64
        %36 = arith.maxsi %35, %c0_i64 : i64
        %37 = arith.minsi %36, %c16_i64 : i64
        %38 = arith.index_cast %8 : index to i64
        %39 = arith.muli %38, %c3_i64 : i64
        %40 = arith.addi %34, %39 : i64
        %41 = arith.subi %37, %38 : i64
        %42 = arith.minsi %41, %c8_i64 : i64
        %43 = arith.maxsi %42, %c0_i64 : i64
        hivm.hir.stride_store ins(%14 : memref<8xf32, #hivm.address_space<ub>>) outs(%arg6 : memref<?xf32, #hivm.address_space<gm>>) offset(%40 : i64) strides([%c3_i64 : i64]) numels([%43 : i64])
        hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, %16]
      }
      hivm.hir.set_ctrl true at ctrl[60]
      %19 = arith.addi %10, %c1_i64 : i64
      memref.store %19, %alloca[%c0] : memref<1xi64>
    } {autoblockify.subloop}
    hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID3>]
    hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID4>]
    hivm.hir.sync_block_wait[<VECTOR>, <PIPE_MTE1>, <PIPE_MTE3>] flag = 1
    hivm.hir.sync_block_wait[<VECTOR>, <PIPE_MTE1>, <PIPE_MTE3>] flag = 2
    hivm.hir.pipe_barrier[<PIPE_ALL>]
    return
  }
}
