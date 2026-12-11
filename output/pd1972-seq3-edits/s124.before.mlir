#map = affine_map<()[s0] -> (s0 - ((s0 + 1) floordiv 2) * 2 + 2)>
#map1 = affine_map<()[s0] -> (s0 + 16)>
#map2 = affine_map<()[s0, s1] -> (s0 - s1)>
#map3 = affine_map<(d0) -> (d0 ceildiv 8)>
#map4 = affine_map<()[s0] -> (s0 + 32)>
#map5 = affine_map<()[s0, s1] -> (s0 + s1 * 128)>
#map6 = affine_map<(d0) -> (d0 ceildiv 16)>
#map7 = affine_map<()[s0] -> (s0 + 12288)>
#map8 = affine_map<(d0)[s0] -> (d0 + s0)>
#map9 = affine_map<(d0, d1)[s0] -> (d0 * 136 + d1 + s0)>
#map10 = affine_map<()[s0] -> (s0 * 8)>
#map11 = affine_map<()[s0] -> (s0 * 3)>
#map12 = affine_map<()[s0] -> (s0 + 1)>
#map13 = affine_map<()[s0] -> (s0 * 128)>
#map14 = affine_map<()[s0] -> (s0 * 128 + 32)>
#map15 = affine_map<()[s0, s1, s2] -> (-s0 + s1 - s2)>
module attributes {dlti.target_system_spec = #dlti.target_system_spec<"NPU" : #hacc.target_device_spec<#dlti.dl_entry<"AI_CORE_COUNT", 28 : i32>, #dlti.dl_entry<"CUBE_CORE_COUNT", 28 : i32>, #dlti.dl_entry<"VECTOR_CORE_COUNT", 56 : i32>, #dlti.dl_entry<"UB_SIZE", 2031616 : i32>, #dlti.dl_entry<"L1_SIZE", 4194304 : i32>, #dlti.dl_entry<"L0A_SIZE", 524288 : i32>, #dlti.dl_entry<"L0B_SIZE", 524288 : i32>, #dlti.dl_entry<"L0C_SIZE", 2097152 : i32>, #dlti.dl_entry<"UB_ALIGN_SIZE", 256 : i32>, #dlti.dl_entry<"L1_ALIGN_SIZE", 256 : i32>, #dlti.dl_entry<"L0C_ALIGN_SIZE", 4096 : i32>, #dlti.dl_entry<"MINIMAL_D_CACHE_SIZE", 262144 : i32>, #dlti.dl_entry<"MAXIMUM_D_CACHE_SIZE", 983040 : i32>, #dlti.dl_entry<"ARCH", "dav-c310">>>, hacc.target = #hacc.target<"Ascend950">, hivm.module_core_type = #hivm.module_core_type<MIX>, ssbuffer.insertionOptimization} {
  func.func @n6_pd1972_combination_kernel_mix_aic(%arg0: memref<?xi8, #hivm.address_space<gm>> {hacc.arg_type = #hacc.arg_type<sync_block_lock>}, %arg1: memref<?xi8, #hivm.address_space<gm>> {hacc.arg_type = #hacc.arg_type<workspace>}, %arg2: memref<?xf32, #hivm.address_space<gm>> {tt.tensor_kind = 0 : i32}, %arg3: memref<?xf32, #hivm.address_space<gm>> {tt.tensor_kind = 0 : i32}, %arg4: memref<?xf32, #hivm.address_space<gm>> {tt.tensor_kind = 0 : i32}, %arg5: memref<?xf32, #hivm.address_space<gm>> {tt.tensor_kind = 0 : i32}, %arg6: memref<?xf32, #hivm.address_space<gm>> {tt.tensor_kind = 1 : i32}, %arg7: i32, %arg8: i32, %arg9: i32, %arg10: i32, %arg11: i32) attributes {DirectlyUsedGMArgIdxList = [6], SyncBlockLockArgIdx = 0 : i64, WorkspaceArgIdx = 1 : i64, func_dyn_memref_args = dense<[true, true, true, true, true, true, true, false, false, false, false, false]> : vector<12xi1>, hacc.entry, hacc.function_kind = #hacc.function_kind<DEVICE>, hivm.func_core_type = #hivm.func_core_type<AIC>, hivm.part_of_mix, hivm.vf_mode = #hivm.vf_mode<MIX>, mix_mode = "mix", parallel_mode = "mix_simd_simt"} {
    %c1024_i64 = arith.constant 1024 : i64
    %true = arith.constant true
    %c2_i32 = arith.constant 2 : i32
    %c-1_i64 = arith.constant -1 : i64
    %c1_i64 = arith.constant 1 : i64
    %c16_i32 = arith.constant 16 : i32
    %c16 = arith.constant 16 : index
    %c32 = arith.constant 32 : index
    %c128 = arith.constant 128 : index
    %cst = arith.constant 0.000000e+00 : f32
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
    annotation.mark %0 {hivm.multi_buffer = 2 : i32} : memref<1x1x16x16xf32, #hivm.address_space<cc>>
    %1 = hivm.hir.pointer_cast(%c1024_i64) : memref<1x1x16x16xf32, #hivm.address_space<cc>>
    annotation.mark %1 {hivm.multi_buffer = 2 : i32} : memref<1x1x16x16xf32, #hivm.address_space<cc>>
    %alloca_0 = memref.alloca() : memref<1xi64>
    memref.store %c0_i64, %alloca_0[%c0] : memref<1xi64>
    %2 = arith.muli %arg9, %arg10 : i32
    %3 = arith.muli %2, %arg11 : i32
    annotation.mark %3 {logical_block_num} : i32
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
          %18 = arith.remui %17, %c2_i64 : i64
          %19 = arith.cmpi eq, %18, %c1_i64 : i64
          %20 = arith.select %19, %c4096_i64, %c0_i64 : i64
          %21 = hivm.hir.pointer_cast(%20) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          %22 = arith.select %19, %c0_i64, %c4096_i64 : i64
          %23 = hivm.hir.pointer_cast(%22) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          annotation.mark %23 {hivm.preload_local_buffer = 1 : i32} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          annotation.mark %21 {hivm.preload_local_buffer = 1 : i32} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          annotation.mark %21 {effects = ["write", "read"], hivm.tightly_coupled_buffer = #hivm.tightly_coupled_buffer<1>, hivm.tiling_dim = -1 : index} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          %24 = arith.addi %17, %c1_i64 : i64
          memref.store %24, %alloca_0[%c0] : memref<1xi64>
          %25 = arith.remui %24, %c2_i64 : i64
          %26 = arith.index_cast %25 : i64 to index
          %27 = arith.index_cast %26 : index to i1
          %28 = arith.select %27, %c1_i64, %c2_i64 : i64
          %29 = affine.apply #map()[%26]
          %30 = arith.index_cast %29 : index to i64
          %31 = arith.cmpi eq, %25, %c1_i64 : i64
          %32 = arith.select %31, %c6144_i64, %c2048_i64 : i64
          %33 = hivm.hir.pointer_cast(%32) : memref<2x2x16x8xf32, #hivm.address_space<cbuf>>
          %34 = arith.select %31, %c4096_i64, %c0_i64 : i64
          %35 = hivm.hir.pointer_cast(%34) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          %36 = arith.select %31, %c0_i64, %c4096_i64 : i64
          %37 = hivm.hir.pointer_cast(%36) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          annotation.mark %37 {hivm.preload_local_buffer = 1 : i32} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          annotation.mark %35 {hivm.preload_local_buffer = 1 : i32} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          annotation.mark %35 {effects = ["write", "read"], hivm.tightly_coupled_buffer = #hivm.tightly_coupled_buffer<1>, hivm.tiling_dim = -1 : index} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          %38 = arith.index_cast %16 : i32 to index
          %reinterpret_cast = memref.reinterpret_cast %arg4 to offset: [%38], sizes: [32, 16], strides: [128, 1] : memref<?xf32, #hivm.address_space<gm>> to memref<32x16xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
          %39 = affine.apply #map1()[%38]
          %40 = arith.maxsi %38, %c128 : index
          %41 = arith.minsi %39, %40 : index
          %42 = affine.apply #map2()[%41, %38]
          %43 = arith.minsi %42, %c16 : index
          %44 = arith.maxsi %43, %c0 : index
          %45 = arith.cmpi slt, %44, %c16 : index
          %subview = memref.subview %reinterpret_cast[0, 0] [32, %44] [1, 1] : memref<32x16xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>> to memref<32x?xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
          %cast = memref.cast %subview : memref<32x?xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>> to memref<?x?xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
          %46 = affine.apply #map3(%44)
          %subview_2 = memref.subview %33[0, 0, 0, 0] [%46, 2, 16, 8] [1, 1, 1, 1] : memref<2x2x16x8xf32, #hivm.address_space<cbuf>> to memref<?x2x16x8xf32, strided<[256, 128, 8, 1]>, #hivm.address_space<cbuf>>
          %cast_3 = memref.cast %subview_2 : memref<?x2x16x8xf32, strided<[256, 128, 8, 1]>, #hivm.address_space<cbuf>> to memref<?x?x16x8xf32, strided<[256, 128, 8, 1]>, #hivm.address_space<cbuf>>
          scf.if %45 {
            hivm.hir.set_flag[<PIPE_MTE1>, <PIPE_MTE2>, <EVENT_ID0>]
            %collapse_shape = memref.collapse_shape %33 [[0, 1, 2, 3]] : memref<2x2x16x8xf32, #hivm.address_space<cbuf>> into memref<512xf32, #hivm.address_space<cbuf>>
            hivm.hir.wait_flag[<PIPE_MTE1>, <PIPE_MTE2>, <EVENT_ID0>]
            hivm.hir.vbrc ins(%cst : f32) outs(%collapse_shape : memref<512xf32, #hivm.address_space<cbuf>>)
            hivm.hir.pipe_barrier[<PIPE_MTE2>]
          } {hivm.unlikely_condition}
          hivm.hir.wait_flag[<PIPE_MTE1>, <PIPE_MTE2>, %28]
          hivm.hir.nd2nz {dst_continuous} ins(%cast : memref<?x?xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>) outs(%cast_3 : memref<?x?x16x8xf32, strided<[256, 128, 8, 1]>, #hivm.address_space<cbuf>>)
          hivm.hir.set_flag[<PIPE_MTE2>, <PIPE_MTE1>, <EVENT_ID0>]
          hivm.hir.sync_block_wait[<CUBE>, <PIPE_MTE3>, <PIPE_MTE1>] flag = 1
          hivm.hir.mmadL1 {already_set_real_mkn, fixpipe_for_result_already_inserted = true, hivm.remain_in_l0c, normalized_in_L0C} ins(%37, %33, %true, %c16, %c32, %c16 : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>, memref<2x2x16x8xf32, #hivm.address_space<cbuf>>, i1, index, index, index) outs(%12 : memref<1x1x16x16xf32, #hivm.address_space<cc>>) sync_related_args(%c-1_i64, %c0_i64, %c-1_i64, %28, %c-1_i64, %c-1_i64, %c-1_i64 : i64, i64, i64, i64, i64, i64, i64)
          hivm.hir.sync_block_set[<CUBE>, <PIPE_MTE1>, <PIPE_MTE3>] flag = %30
          memref.store %c1_i32, %alloca_1[] : memref<i32>
          %47 = arith.addi %17, %c2_i64 : i64
          memref.store %47, %alloca_0[%c0] : memref<1xi64>
          scf.for %arg14 = %c2_i32 to %c4_i32 step %c1_i32  : i32 {
            %76 = arith.subi %arg14, %c1_i32 : i32
            %77 = memref.load %alloca_0[%c0] : memref<1xi64>
            %78 = arith.remui %77, %c2_i64 : i64
            %79 = arith.index_cast %78 : i64 to index
            %80 = arith.index_cast %79 : index to i1
            %81 = arith.select %80, %c1_i64, %c2_i64 : i64
            %82 = affine.apply #map()[%79]
            %83 = arith.index_cast %82 : index to i64
            %84 = arith.cmpi eq, %78, %c1_i64 : i64
            %85 = arith.select %84, %c6144_i64, %c2048_i64 : i64
            %86 = hivm.hir.pointer_cast(%85) : memref<2x2x16x8xf32, #hivm.address_space<cbuf>>
            %87 = arith.select %84, %c4096_i64, %c0_i64 : i64
            %88 = hivm.hir.pointer_cast(%87) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
            %89 = arith.select %84, %c0_i64, %c4096_i64 : i64
            %90 = hivm.hir.pointer_cast(%89) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
            annotation.mark %90 {hivm.preload_local_buffer = 1 : i32} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
            annotation.mark %88 {hivm.preload_local_buffer = 1 : i32} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
            annotation.mark %88 {effects = ["write", "read"], hivm.tightly_coupled_buffer = #hivm.tightly_coupled_buffer<1>, hivm.tiling_dim = -1 : index} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
            %91 = arith.muli %76, %c32_i32 : i32
            %92 = arith.index_cast %91 : i32 to index
            %93 = affine.apply #map4()[%92]
            %94 = arith.maxsi %92, %c128 : index
            %95 = arith.minsi %93, %94 : index
            %96 = affine.apply #map2()[%95, %92]
            %97 = arith.minsi %96, %c32 : index
            %98 = arith.maxsi %97, %c0 : index
            %99 = arith.cmpi slt, %98, %c32 : index
            %100 = affine.apply #map5()[%38, %92]
            %reinterpret_cast_9 = memref.reinterpret_cast %arg4 to offset: [%100], sizes: [32, 16], strides: [128, 1] : memref<?xf32, #hivm.address_space<gm>> to memref<32x16xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
            %101 = arith.ori %99, %45 : i1
            %subview_10 = memref.subview %reinterpret_cast_9[0, 0] [%98, %44] [1, 1] : memref<32x16xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>> to memref<?x?xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
            %102 = affine.apply #map6(%98)
            %subview_11 = memref.subview %86[0, 0, 0, 0] [%46, %102, 16, 8] [1, 1, 1, 1] : memref<2x2x16x8xf32, #hivm.address_space<cbuf>> to memref<?x?x16x8xf32, strided<[256, 128, 8, 1]>, #hivm.address_space<cbuf>>
            scf.if %101 {
              hivm.hir.set_flag[<PIPE_MTE1>, <PIPE_MTE2>, <EVENT_ID0>]
              %collapse_shape = memref.collapse_shape %86 [[0, 1, 2, 3]] : memref<2x2x16x8xf32, #hivm.address_space<cbuf>> into memref<512xf32, #hivm.address_space<cbuf>>
              hivm.hir.wait_flag[<PIPE_MTE1>, <PIPE_MTE2>, <EVENT_ID0>]
              hivm.hir.vbrc ins(%cst : f32) outs(%collapse_shape : memref<512xf32, #hivm.address_space<cbuf>>)
              hivm.hir.pipe_barrier[<PIPE_MTE2>]
            } {hivm.unlikely_condition}
            hivm.hir.wait_flag[<PIPE_MTE1>, <PIPE_MTE2>, %81]
            hivm.hir.nd2nz {dst_continuous} ins(%subview_10 : memref<?x?xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>) outs(%subview_11 : memref<?x?x16x8xf32, strided<[256, 128, 8, 1]>, #hivm.address_space<cbuf>>)
            hivm.hir.set_flag[<PIPE_MTE2>, <PIPE_MTE1>, <EVENT_ID0>]
            %103 = memref.load %alloca_1[] : memref<i32>
            %104 = arith.cmpi eq, %103, %c0_i32 : i32
            hivm.hir.sync_block_wait[<CUBE>, <PIPE_MTE3>, <PIPE_MTE1>] flag = 1
            hivm.hir.mmadL1 {already_set_real_mkn, fixpipe_for_result_already_inserted = true, hivm.remain_in_l0c, normalized_in_L0C} ins(%90, %86, %104, %c16, %c32, %c16 : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>, memref<2x2x16x8xf32, #hivm.address_space<cbuf>>, i1, index, index, index) outs(%12 : memref<1x1x16x16xf32, #hivm.address_space<cc>>) sync_related_args(%c-1_i64, %c0_i64, %c-1_i64, %81, %c-1_i64, %c-1_i64, %c-1_i64 : i64, i64, i64, i64, i64, i64, i64)
            hivm.hir.sync_block_set[<CUBE>, <PIPE_MTE1>, <PIPE_MTE3>] flag = %83
            %105 = arith.addi %103, %c1_i32 : i32
            memref.store %105, %alloca_1[] : memref<i32>
            %106 = arith.addi %77, %c1_i64 : i64
            memref.store %106, %alloca_0[%c0] : memref<1xi64>
          }
          %48 = memref.load %alloca_0[%c0] : memref<1xi64>
          %49 = arith.remui %48, %c2_i64 : i64
          %50 = arith.index_cast %49 : i64 to index
          %51 = arith.index_cast %50 : index to i1
          %52 = arith.select %51, %c1_i64, %c2_i64 : i64
          %53 = affine.apply #map()[%50]
          %54 = arith.index_cast %53 : index to i64
          %55 = arith.cmpi eq, %49, %c1_i64 : i64
          %56 = arith.select %55, %c6144_i64, %c2048_i64 : i64
          %57 = hivm.hir.pointer_cast(%56) : memref<2x2x16x8xf32, #hivm.address_space<cbuf>>
          %58 = arith.select %55, %c4096_i64, %c0_i64 : i64
          %59 = hivm.hir.pointer_cast(%58) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          %60 = arith.select %55, %c0_i64, %c4096_i64 : i64
          %61 = hivm.hir.pointer_cast(%60) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          annotation.mark %61 {hivm.preload_local_buffer = 1 : i32} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          annotation.mark %59 {hivm.preload_local_buffer = 1 : i32} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          %62 = affine.apply #map7()[%38]
          %reinterpret_cast_4 = memref.reinterpret_cast %arg4 to offset: [%62], sizes: [32, 16], strides: [128, 1] : memref<?xf32, #hivm.address_space<gm>> to memref<32x16xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
          %subview_5 = memref.subview %reinterpret_cast_4[0, 0] [32, %44] [1, 1] : memref<32x16xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>> to memref<32x?xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
          %cast_6 = memref.cast %subview_5 : memref<32x?xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>> to memref<?x?xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
          %subview_7 = memref.subview %57[0, 0, 0, 0] [%46, 2, 16, 8] [1, 1, 1, 1] : memref<2x2x16x8xf32, #hivm.address_space<cbuf>> to memref<?x2x16x8xf32, strided<[256, 128, 8, 1]>, #hivm.address_space<cbuf>>
          %cast_8 = memref.cast %subview_7 : memref<?x2x16x8xf32, strided<[256, 128, 8, 1]>, #hivm.address_space<cbuf>> to memref<?x?x16x8xf32, strided<[256, 128, 8, 1]>, #hivm.address_space<cbuf>>
          scf.if %45 {
            hivm.hir.set_flag[<PIPE_MTE1>, <PIPE_MTE2>, <EVENT_ID0>]
            %collapse_shape = memref.collapse_shape %57 [[0, 1, 2, 3]] : memref<2x2x16x8xf32, #hivm.address_space<cbuf>> into memref<512xf32, #hivm.address_space<cbuf>>
            hivm.hir.wait_flag[<PIPE_MTE1>, <PIPE_MTE2>, <EVENT_ID0>]
            hivm.hir.vbrc ins(%cst : f32) outs(%collapse_shape : memref<512xf32, #hivm.address_space<cbuf>>)
            hivm.hir.pipe_barrier[<PIPE_MTE2>]
          } {hivm.unlikely_condition}
          hivm.hir.wait_flag[<PIPE_MTE1>, <PIPE_MTE2>, %52]
          hivm.hir.nd2nz {dst_continuous} ins(%cast_6 : memref<?x?xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>) outs(%cast_8 : memref<?x?x16x8xf32, strided<[256, 128, 8, 1]>, #hivm.address_space<cbuf>>)
          hivm.hir.set_flag[<PIPE_MTE2>, <PIPE_MTE1>, <EVENT_ID0>]
          %63 = memref.load %alloca_1[] : memref<i32>
          %64 = arith.cmpi eq, %63, %c0_i32 : i32
          hivm.hir.sync_block_wait[<CUBE>, <PIPE_MTE3>, <PIPE_MTE1>] flag = 1
          hivm.hir.mmadL1 {already_set_real_mkn, fixpipe_for_result_already_inserted = true, hivm.remain_in_l0c, normalized_in_L0C} ins(%61, %57, %64, %c16, %c32, %c16 : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>, memref<2x2x16x8xf32, #hivm.address_space<cbuf>>, i1, index, index, index) outs(%12 : memref<1x1x16x16xf32, #hivm.address_space<cc>>) sync_related_args(%c-1_i64, %c0_i64, %c-1_i64, %52, %c-1_i64, %c-1_i64, %c-1_i64 : i64, i64, i64, i64, i64, i64, i64)
          hivm.hir.sync_block_set[<CUBE>, <PIPE_MTE1>, <PIPE_MTE3>] flag = %54
          %65 = arith.addi %63, %c1_i32 : i32
          memref.store %65, %alloca_1[] : memref<i32>
          %66 = arith.addi %48, %c1_i64 : i64
          memref.store %66, %alloca_0[%c0] : memref<1xi64>
          %67 = arith.remui %66, %c2_i64 : i64
          %68 = arith.cmpi eq, %67, %c1_i64 : i64
          %69 = arith.select %68, %c4096_i64, %c0_i64 : i64
          %70 = hivm.hir.pointer_cast(%69) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          %71 = arith.select %68, %c0_i64, %c4096_i64 : i64
          %72 = hivm.hir.pointer_cast(%71) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          annotation.mark %72 {hivm.preload_local_buffer = 1 : i32} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          annotation.mark %70 {hivm.preload_local_buffer = 1 : i32} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          %73 = arith.addi %48, %c2_i64 : i64
          memref.store %73, %alloca_0[%c0] : memref<1xi64>
          hivm.hir.set_flag[<PIPE_M>, <PIPE_FIX>, <EVENT_ID0>]
          %74 = hivm.hir.pointer_cast(%c3232_i64) : memref<8x16xf32, #hivm.address_space<ub>>
          annotation.mark %74 {effects = ["write", "read"], hivm.tightly_coupled_buffer = #hivm.tightly_coupled_buffer<0>, hivm.tiling_dim = 0 : index, tiledAlloc} : memref<8x16xf32, #hivm.address_space<ub>>
          hivm.hir.sync_block_wait[<CUBE>, <PIPE_V>, <PIPE_FIX>] flag = 0
          hivm.hir.wait_flag[<PIPE_M>, <PIPE_FIX>, <EVENT_ID0>]
          hivm.hir.pipe_barrier[<PIPE_FIX>]
          hivm.hir.fixpipe {dma_mode = #hivm.dma_mode<nz2nd>} ins(%12 : memref<1x1x16x16xf32, #hivm.address_space<cc>>) outs(%74 : memref<8x16xf32, #hivm.address_space<ub>>) dual_dst_mode = <ROW_SPLIT>
          hivm.hir.set_flag[<PIPE_FIX>, <PIPE_M>, %15]
          hivm.hir.sync_block_set[<CUBE>, <PIPE_FIX>, <PIPE_V>] flag = 0
          %75 = arith.addi %8, %c1_i64 : i64
          memref.store %75, %alloca[%c0] : memref<1xi64>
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
    %cst = arith.constant 0.000000e+00 : f32
    %c1 = arith.constant 1 : index
    %c8 = arith.constant 8 : index
    %c0 = arith.constant 0 : index
    scf.for %arg3 = %c0 to %c8 step %c1 {
      %subview = memref.subview %arg2[0, %arg3, 0] [4, 1, 8] [1, 1, 1] : memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>> to memref<4x1x8xf32, strided<[136, 8, 1], offset: ?>, #hivm.address_space<ub>>
      %subview_0 = memref.subview %arg0[%arg3, 0] [1, 32] [1, 1] : memref<8x32xf32, #hivm.address_space<ub>> to memref<1x32xf32, strided<[32, 1], offset: ?>, #hivm.address_space<ub>>
      %0 = ave.hir.pge <VL32> : vector<64xi1>
      %subview_1 = memref.subview %subview_0[0, 0] [1, 32] [1, 1] : memref<1x32xf32, strided<[32, 1], offset: ?>, #hivm.address_space<ub>> to memref<32xf32, #map8, #hivm.address_space<ub>>
      %res = ave.hir.vload <NORM> %subview_1[%c0] : memref<32xf32, #map8, #hivm.address_space<ub>> into vector<64xf32>
      %1 = ave.hir.scalar_broadcast %arg1 : f32 -> vector<64xf32>
      %2 = arith.mulf %res, %1 : vector<64xf32>
      %3 = builtin.unrealized_conversion_cast %0 : vector<64xi1> to vector<8x8xi1>
      annotation.mark %3 {mask_op_idx = -1 : i32} : vector<8x8xi1>
      %subview_2 = memref.subview %subview[0, 0, 0] [4, 1, 8] [1, 1, 1] : memref<4x1x8xf32, strided<[136, 8, 1], offset: ?>, #hivm.address_space<ub>> to memref<4x8xf32, #map9, #hivm.address_space<ub>>
      %4 = builtin.unrealized_conversion_cast %2 : vector<64xf32> to vector<8x8xf32>
      %5 = builtin.unrealized_conversion_cast %0 : vector<64xi1> to vector<8xi1>
      %c136 = arith.constant 136 : index
      ave.hir.store_with_stride %subview_2[%c0, %c0], %c136, %5, %2 : memref<4x8xf32, #map9, #hivm.address_space<ub>>, vector<8xi1>, vector<64xf32>
    }
    return
  }
func.func @n6_pd1972_combination_kernel_mix_aiv_fused_1_outlined_vf_0(%arg0: memref<8x16xf32, #hivm.address_space<ub>>) attributes {hfusion.has_fill, hivm.func_core_type = #hivm.func_core_type<AIV>, hivm.vector_function, no_inline} {
  %cst = arith.constant 0.000000e+00 : f32
  %0 = ave.hir.pge <ALL> : vector<64xi1>
  %1 = ave.hir.broadcast %cst, %0 : f32, vector<64xi1> -> vector<64xf32>
  %c1 = arith.constant 1 : index
  %c8 = arith.constant 8 : index
  %c0 = arith.constant 0 : index
  scf.for %arg1 = %c0 to %c8 step %c1 {
    %subview = memref.subview %arg0[%arg1, 0] [1, 16] [1, 1] : memref<8x16xf32, #hivm.address_space<ub>> to memref<1x16xf32, strided<[16, 1], offset: ?>, #hivm.address_space<ub>>
    %2 = ave.hir.pge <VL16> {mask_op_idx = 0 : i32} : vector<64xi1>
    annotation.mark %2 {mask_op_idx = 0 : i32} : vector<64xi1>
    %subview_0 = memref.subview %subview[0, 0] [1, 16] [1, 1] : memref<1x16xf32, strided<[16, 1], offset: ?>, #hivm.address_space<ub>> to memref<16xf32, affine_map<(d0)[s0] -> (d0 + s0)>, #hivm.address_space<ub>>
    ave.hir.masked_store <NORM_B32> %subview_0[%c0], %2, %1 : memref<16xf32, affine_map<(d0)[s0] -> (d0 + s0)>, #hivm.address_space<ub>>, vector<64xi1>, vector<64xf32>
  }
  return
}
  func.func @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_0(%arg0: memref<8x32xf32, #hivm.address_space<ub>>) attributes {hfusion.has_fill, hivm.func_core_type = #hivm.func_core_type<AIV>, hivm.vector_function, no_inline} {
    %cst = arith.constant dense<0.000000e+00> : vector<64xf32>
    %c1 = arith.constant 1 : index
    %c8 = arith.constant 8 : index
    %c0 = arith.constant 0 : index
    scf.for %arg1 = %c0 to %c8 step %c1 {
      %subview = memref.subview %arg0[%arg1, 0] [1, 32] [1, 1] : memref<8x32xf32, #hivm.address_space<ub>> to memref<1x32xf32, strided<[32, 1], offset: ?>, #hivm.address_space<ub>>
      %0 = ave.hir.pge <VL32> {mask_op_idx = 0 : i32} : vector<64xi1>
      annotation.mark %0 {mask_op_idx = 0 : i32} : vector<64xi1>
      %subview_0 = memref.subview %subview[0, 0] [1, 32] [1, 1] : memref<1x32xf32, strided<[32, 1], offset: ?>, #hivm.address_space<ub>> to memref<32xf32, #map8, #hivm.address_space<ub>>
      ave.hir.masked_store <NORM_B32> %subview_0[%c0], %0, %cst : memref<32xf32, #map8, #hivm.address_space<ub>>, vector<64xi1>, vector<64xf32>
    }
    return
  }
func.func @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_1(%arg0: memref<8x16xf32, #hivm.address_space<ub>>, %arg1: memref<8xf32, #hivm.address_space<ub>>) attributes {hivm.func_core_type = #hivm.func_core_type<AIV>, hivm.vector_function, no_inline} {
  %cst = arith.constant 0.000000e+00 : f32
  %0 = ave.hir.pge <ALL> : vector<64xi1>
  %1 = ave.hir.broadcast %cst, %0 : f32, vector<64xi1> -> vector<64xf32>
  %cst_0 = arith.constant 0.000000e+00 : f32
  %c1 = arith.constant 1 : index
  %c8 = arith.constant 8 : index
  %c0 = arith.constant 0 : index
  scf.for %arg2 = %c0 to %c8 step %c1 {
    %subview = memref.subview %arg1[%arg2] [1] [1] : memref<8xf32, #hivm.address_space<ub>> to memref<1xf32, strided<[1], offset: ?>, #hivm.address_space<ub>>
    %subview_1 = memref.subview %arg0[%arg2, 0] [1, 16] [1, 1] : memref<8x16xf32, #hivm.address_space<ub>> to memref<1x16xf32, strided<[16, 1], offset: ?>, #hivm.address_space<ub>>
    %2 = ave.hir.pge <VL16> : vector<64xi1>
    %subview_2 = memref.subview %subview_1[0, 0] [1, 16] [1, 1] : memref<1x16xf32, strided<[16, 1], offset: ?>, #hivm.address_space<ub>> to memref<16xf32, affine_map<(d0)[s0] -> (d0 + s0)>, #hivm.address_space<ub>>
    %res = ave.hir.vload <NORM> %subview_2[%c0] : memref<16xf32, affine_map<(d0)[s0] -> (d0 + s0)>, #hivm.address_space<ub>> into vector<64xf32>
    %3 = ave.hir.vsel %2, %res, %1 : vector<64xi1>, vector<64xf32>
    %4 = ave.hir.pge <ALL> : vector<64xi1>
    %5 = ave.hir.vadd %3, %1, %4 {reductionOp} : vector<64xf32>, vector<64xi1>
    %subview_3 = memref.subview %subview[0] [1] [1] : memref<1xf32, strided<[1], offset: ?>, #hivm.address_space<ub>> to memref<f32, strided<[], offset: ?>, #hivm.address_space<ub>>
    %6 = ave.hir.pge <ALL> : vector<64xi1>
    %7 = ave.hir.reduction <add>, %5, %6 : vector<64xf32>, vector<64xi1> -> vector<64xf32>
    %8 = builtin.unrealized_conversion_cast %7 : vector<64xf32> to vector<1xf32>
    %9 = builtin.unrealized_conversion_cast %8 : vector<1xf32> to vector<f32>
    %10 = ave.hir.pge <ALL> : vector<1xi1>
    ave.hir.masked_store <ONEPT_B32> %subview_3[], %10, %8 {ave.unaligned_ub_access = #ave.unaligned_ub_access, hivm.is_continuous} : memref<f32, strided<[], offset: ?>, #hivm.address_space<ub>>, vector<1xi1>, vector<1xf32>
  }
  return
}
  func.func @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_2(%arg0: memref<8xf32, #hivm.address_space<ub>>, %arg1: memref<8xf32, #hivm.address_space<ub>>, %arg2: memref<8xf32, #hivm.address_space<ub>>) attributes {hivm.func_core_type = #hivm.func_core_type<AIV>, hivm.vector_function, no_inline} {
    %cst = arith.constant 0.000000e+00 : f32
    %c0 = arith.constant 0 : index
    %0 = ave.hir.pge <VL8> {mask_op_idx = 0 : i32} : vector<64xi1>
    annotation.mark %0 {mask_op_idx = 0 : i32} : vector<64xi1>
    %res = ave.hir.vload <NORM> %arg0[%c0] : memref<8xf32, #hivm.address_space<ub>> into vector<64xf32>
    annotation.mark %res {reached_mask_ops_idx = 0 : i32} : vector<64xf32>
    %res_0 = ave.hir.vload <NORM> %arg1[%c0] : memref<8xf32, #hivm.address_space<ub>> into vector<64xf32>
    annotation.mark %res_0 {reached_mask_ops_idx = 0 : i32} : vector<64xf32>
    %1 = arith.addf %res, %res_0 : vector<64xf32>
    annotation.mark %1 {reached_mask_ops_idx = 0 : i32} : vector<64xf32>
    ave.hir.masked_store <NORM_B32> %arg2[%c0], %0, %1 : memref<8xf32, #hivm.address_space<ub>>, vector<64xi1>, vector<64xf32>
    return
  }
  func.func @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_3(%arg0: memref<8xf32, #hivm.address_space<ub>>) attributes {hfusion.has_fill, hivm.func_core_type = #hivm.func_core_type<AIV>, hivm.vector_function, no_inline} {
    %cst = arith.constant dense<0.000000e+00> : vector<64xf32>
    %c0 = arith.constant 0 : index
    %0 = ave.hir.pge <VL8> {mask_op_idx = 0 : i32} : vector<64xi1>
    annotation.mark %0 {mask_op_idx = 0 : i32} : vector<64xi1>
    ave.hir.masked_store <NORM_B32> %arg0[%c0], %0, %cst : memref<8xf32, #hivm.address_space<ub>>, vector<64xi1>, vector<64xf32>
    return
  }
func.func @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_4(%arg0: memref<8xf32, #hivm.address_space<ub>>, %arg1: memref<8xf32, #hivm.address_space<ub>>, %arg2: memref<8xf32, #hivm.address_space<ub>>) attributes {hivm.func_core_type = #hivm.func_core_type<AIV>, hivm.vector_function, no_inline} {
  %cst = arith.constant 0.000000e+00 : f32
  %c0 = arith.constant 0 : index
  %0 = ave.hir.pge <VL8> {mask_op_idx = 0 : i32} : vector<64xi1>
  annotation.mark %0 {mask_op_idx = 0 : i32} : vector<64xi1>
  %res = ave.hir.vload <NORM> %arg0[%c0] : memref<8xf32, #hivm.address_space<ub>> into vector<64xf32>
  annotation.mark %res {reached_mask_ops_idx = 0 : i32} : vector<64xf32>
  %res_0 = ave.hir.vload <NORM> %arg1[%c0] : memref<8xf32, #hivm.address_space<ub>> into vector<64xf32>
  annotation.mark %res_0 {reached_mask_ops_idx = 0 : i32} : vector<64xf32>
  %1 = ave.hir.vadd %res, %res_0, %0 : vector<64xf32>, vector<64xi1>
  annotation.mark %1 {reached_mask_ops_idx = 0 : i32} : vector<64xf32>
  ave.hir.masked_store <NORM_B32> %arg2[%c0], %0, %1 : memref<8xf32, #hivm.address_space<ub>>, vector<64xi1>, vector<64xf32>
  return
}
func.func @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_5(%arg0: memref<8xf32, #hivm.address_space<ub>>) attributes {hfusion.has_fill, hivm.func_core_type = #hivm.func_core_type<AIV>, hivm.vector_function, no_inline} {
  %cst = arith.constant 0.000000e+00 : f32
  %0 = ave.hir.pge <ALL> : vector<64xi1>
  %1 = ave.hir.broadcast %cst, %0 : f32, vector<64xi1> -> vector<64xf32>
  %c0 = arith.constant 0 : index
  %2 = ave.hir.pge <VL8> {mask_op_idx = 0 : i32} : vector<64xi1>
  annotation.mark %2 {mask_op_idx = 0 : i32} : vector<64xi1>
  ave.hir.masked_store <NORM_B32> %arg0[%c0], %2, %1 : memref<8xf32, #hivm.address_space<ub>>, vector<64xi1>, vector<64xf32>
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
    annotation.mark %0 {hivm.multi_buffer = 2 : i32} : memref<8xf32, #hivm.address_space<ub>>
    %1 = hivm.hir.pointer_cast(%c5376_i64) : memref<8xf32, #hivm.address_space<ub>>
    annotation.mark %1 {hivm.multi_buffer = 2 : i32} : memref<8xf32, #hivm.address_space<ub>>
    %alloca_0 = memref.alloca() : memref<1xi64>
    memref.store %c0_i64, %alloca_0[%c0] : memref<1xi64>
    %2 = arith.muli %arg9, %arg10 : i32
    %3 = arith.muli %2, %arg11 : i32
    %4 = hivm.hir.get_block_idx -> i64
    %5 = arith.trunci %4 : i64 to i32
    %6 = hivm.hir.get_sub_block_idx -> i64
    %7 = arith.index_cast %6 : i64 to index
    %8 = affine.apply #map10()[%7]
    annotation.mark %3 {logical_block_num} : i32
    %9 = hivm.hir.pointer_cast(%c0_i64) : memref<8xf32, #hivm.address_space<ub>>
    call @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_5(%9) {hivm.vector_function, no_inline} : (memref<8xf32, #hivm.address_space<ub>>) -> ()
    hivm.hir.sync_block_set[<VECTOR>, <PIPE_V>, <PIPE_FIX>] flag = 0
    hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID3>]
    hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID4>]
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
        %22 = affine.apply #map11()[%21]
        %23 = affine.apply #map1()[%21]
        %reinterpret_cast = memref.reinterpret_cast %arg3 to offset: [0], sizes: [1], strides: [1] : memref<?xf32, #hivm.address_space<gm>> to memref<1xf32, strided<[1]>, #hivm.address_space<gm>>
        %24 = memref.load %reinterpret_cast[%c0] : memref<1xf32, strided<[1]>, #hivm.address_space<gm>>
        %25 = hivm.hir.pointer_cast(%c4288_i64) : memref<8xf32, #hivm.address_space<ub>>
        hivm.hir.copy ins(%9 : memref<8xf32, #hivm.address_space<ub>>) outs(%25 : memref<8xf32, #hivm.address_space<ub>>)
        hivm.hir.set_flag[<PIPE_MTE3>, <PIPE_V>, <EVENT_ID0>]
        hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID1>]
        hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID2>]
        %26 = scf.for %arg13 = %c0_i32 to %c8_i32 step %c1_i32 iter_args(%arg14 = %25) -> (memref<8xf32, #hivm.address_space<ub>>)  : i32 {
          %44 = arith.muli %arg13, %c16_i32 : i32
          %alloca_3 = memref.alloca() {normalize_matmul_counter = 0 : i32} : memref<i32>
          memref.store %c0_i32, %alloca_3[] : memref<i32>
          %45 = memref.load %alloca_0[%c0] : memref<1xi64>
          %46 = arith.remui %45, %c2_i64 : i64
          %47 = arith.index_cast %46 : i64 to index
          %48 = arith.index_cast %47 : index to i1
          %49 = arith.select %48, %c1_i64, %c2_i64 : i64
          %50 = affine.apply #map12()[%47]
          %51 = arith.index_cast %50 : index to i64
          %52 = arith.cmpi eq, %46, %c1_i64 : i64
          %53 = arith.select %52, %c4352_i64, %c32_i64 : i64
          %54 = hivm.hir.pointer_cast(%53) : memref<8x32xf32, #hivm.address_space<ub>>
          %55 = arith.select %52, %c4096_i64, %c0_i64 : i64
          %56 = hivm.hir.pointer_cast(%55) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          %57 = arith.select %52, %c0_i64, %c4096_i64 : i64
          %58 = hivm.hir.pointer_cast(%57) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          annotation.mark %58 {hivm.preload_local_buffer = 1 : i32} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          annotation.mark %56 {hivm.preload_local_buffer = 1 : i32} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          %subview_4 = memref.subview %56[0, 0, %8, 0] [4, 1, 8, 8] [1, 1, 1, 1] {to_be_bubbled_slice} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>> to memref<4x1x8x8xf32, strided<[128, 128, 8, 1], offset: ?>, #hivm.address_space<cbuf>>
          %59 = affine.apply #map13()[%21]
          %reinterpret_cast_5 = memref.reinterpret_cast %arg2 to offset: [%59], sizes: [16, 32], strides: [128, 1] : memref<?xf32, #hivm.address_space<gm>> to memref<16x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
          %60 = arith.maxsi %21, %c32 : index
          %61 = arith.minsi %23, %60 : index
          %62 = affine.apply #map2()[%61, %21]
          %63 = arith.minsi %62, %c16 : index
          %64 = arith.maxsi %63, %c0 : index
          %65 = arith.cmpi slt, %64, %c16 : index
          %66 = arith.minsi %8, %64 : index
          %67 = affine.apply #map2()[%64, %66]
          %68 = arith.minsi %67, %c8 : index
          %subview_6 = memref.subview %reinterpret_cast_5[%8, 0] [%68, 32] [1, 1] : memref<16x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>> to memref<?x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
          %subview_7 = memref.subview %54[0, 0] [%68, 32] [1, 1] : memref<8x32xf32, #hivm.address_space<ub>> to memref<?x32xf32, strided<[32, 1]>, #hivm.address_space<ub>>
          scf.if %65 {
            func.call @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_0(%54) {hivm.vector_function, no_inline} : (memref<8x32xf32, #hivm.address_space<ub>>) -> ()
            hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID0>]
            hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID0>]
          } {hivm.unlikely_condition}
          hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, %49]
          hivm.hir.load ins(%subview_6 : memref<?x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>) outs(%subview_7 : memref<?x32xf32, strided<[32, 1]>, #hivm.address_space<ub>>) pad_mode = <PadValue> pad_value = %cst : f32
          hivm.hir.set_flag[<PIPE_MTE2>, <PIPE_V>, <EVENT_ID0>]
          %69 = hivm.hir.pointer_cast(%c1056_i64) : memref<4x17x8x1xf32, #hivm.address_space<ub>>
          %subview_8 = memref.subview %69[0, 0, 0, 0] [4, 8, 8, 1] [1, 1, 1, 1] : memref<4x17x8x1xf32, #hivm.address_space<ub>> to memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>>
          hivm.hir.wait_flag[<PIPE_MTE3>, <PIPE_V>, <EVENT_ID0>]
          hivm.hir.wait_flag[<PIPE_MTE2>, <PIPE_V>, <EVENT_ID0>]
          func.call @n6_pd1972_combination_kernel_mix_aiv_fused_0_outlined_vf_0(%54, %24, %subview_8) {hivm.vector_function, no_inline} : (memref<8x32xf32, #hivm.address_space<ub>>, f32, memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>>) -> ()
          hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE3>, <EVENT_ID0>]
          hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, %49]
          %expand_shape = memref.expand_shape %subview_8 [[0], [1, 2], [3]] output_shape [4, 1, 8, 8] : memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>> into memref<4x1x8x8xf32, strided<[136, 64, 8, 1]>, #hivm.address_space<ub>>
          annotation.mark %56 {effects = ["write", "read"], hivm.tightly_coupled_buffer = #hivm.tightly_coupled_buffer<1>, hivm.tiling_dim = 2 : index} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          %collapse_shape = memref.collapse_shape %expand_shape [[0, 1], [2, 3]] : memref<4x1x8x8xf32, strided<[136, 64, 8, 1]>, #hivm.address_space<ub>> into memref<4x64xf32, strided<[136, 1]>, #hivm.address_space<ub>>
          %collapse_shape_9 = memref.collapse_shape %subview_4 [[0, 1], [2, 3]] : memref<4x1x8x8xf32, strided<[128, 128, 8, 1], offset: ?>, #hivm.address_space<cbuf>> into memref<4x64xf32, strided<[128, 1], offset: ?>, #hivm.address_space<cbuf>>
          hivm.hir.sync_block_wait[<VECTOR>, <PIPE_MTE1>, <PIPE_MTE3>] flag = %51
          hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE3>, <EVENT_ID0>]
          hivm.hir.copy ins(%collapse_shape : memref<4x64xf32, strided<[136, 1]>, #hivm.address_space<ub>>) outs(%collapse_shape_9 : memref<4x64xf32, strided<[128, 1], offset: ?>, #hivm.address_space<cbuf>>) {"hivm.inserted-copy", tiled_op}
          hivm.hir.set_flag[<PIPE_MTE3>, <PIPE_V>, <EVENT_ID0>]
          hivm.hir.sync_block_set[<VECTOR>, <PIPE_MTE3>, <PIPE_MTE1>] flag = 1
          %70 = arith.addi %45, %c1_i64 : i64
          memref.store %70, %alloca_0[%c0] : memref<1xi64>
          %71 = arith.remui %70, %c2_i64 : i64
          %72 = arith.index_cast %71 : i64 to index
          %73 = arith.index_cast %72 : index to i1
          %74 = arith.select %73, %c1_i64, %c2_i64 : i64
          %75 = affine.apply #map12()[%72]
          %76 = arith.index_cast %75 : index to i64
          %77 = arith.cmpi eq, %71, %c1_i64 : i64
          %78 = arith.select %77, %c4352_i64, %c32_i64 : i64
          %79 = hivm.hir.pointer_cast(%78) : memref<8x32xf32, #hivm.address_space<ub>>
          %80 = arith.select %77, %c4096_i64, %c0_i64 : i64
          %81 = hivm.hir.pointer_cast(%80) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          %82 = arith.select %77, %c0_i64, %c4096_i64 : i64
          %83 = hivm.hir.pointer_cast(%82) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          annotation.mark %83 {hivm.preload_local_buffer = 1 : i32} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          annotation.mark %81 {hivm.preload_local_buffer = 1 : i32} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          %subview_10 = memref.subview %81[0, 0, %8, 0] [4, 1, 8, 8] [1, 1, 1, 1] {to_be_bubbled_slice} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>> to memref<4x1x8x8xf32, strided<[128, 128, 8, 1], offset: ?>, #hivm.address_space<cbuf>>
          %84 = affine.apply #map14()[%21]
          %reinterpret_cast_11 = memref.reinterpret_cast %arg2 to offset: [%84], sizes: [16, 32], strides: [128, 1] : memref<?xf32, #hivm.address_space<gm>> to memref<16x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
          %subview_12 = memref.subview %reinterpret_cast_11[%8, 0] [%68, 32] [1, 1] : memref<16x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>> to memref<?x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
          %subview_13 = memref.subview %79[0, 0] [%68, 32] [1, 1] : memref<8x32xf32, #hivm.address_space<ub>> to memref<?x32xf32, strided<[32, 1]>, #hivm.address_space<ub>>
          scf.if %65 {
            func.call @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_0(%79) {hivm.vector_function, no_inline} : (memref<8x32xf32, #hivm.address_space<ub>>) -> ()
            hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID0>]
            hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID0>]
          } {hivm.unlikely_condition}
          hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, %74]
          hivm.hir.load ins(%subview_12 : memref<?x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>) outs(%subview_13 : memref<?x32xf32, strided<[32, 1]>, #hivm.address_space<ub>>) pad_mode = <PadValue> pad_value = %cst : f32
          hivm.hir.set_flag[<PIPE_MTE2>, <PIPE_V>, <EVENT_ID0>]
          %85 = hivm.hir.pointer_cast(%c1056_i64) : memref<4x17x8x1xf32, #hivm.address_space<ub>>
          %subview_14 = memref.subview %85[0, 0, 0, 0] [4, 8, 8, 1] [1, 1, 1, 1] : memref<4x17x8x1xf32, #hivm.address_space<ub>> to memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>>
          hivm.hir.wait_flag[<PIPE_MTE3>, <PIPE_V>, <EVENT_ID0>]
          hivm.hir.wait_flag[<PIPE_MTE2>, <PIPE_V>, <EVENT_ID0>]
          func.call @n6_pd1972_combination_kernel_mix_aiv_fused_0_outlined_vf_0(%79, %24, %subview_14) {hivm.vector_function, no_inline} : (memref<8x32xf32, #hivm.address_space<ub>>, f32, memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>>) -> ()
          hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE3>, <EVENT_ID0>]
          hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, %74]
          %expand_shape_15 = memref.expand_shape %subview_14 [[0], [1, 2], [3]] output_shape [4, 1, 8, 8] : memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>> into memref<4x1x8x8xf32, strided<[136, 64, 8, 1]>, #hivm.address_space<ub>>
          annotation.mark %81 {effects = ["write", "read"], hivm.tightly_coupled_buffer = #hivm.tightly_coupled_buffer<1>, hivm.tiling_dim = 2 : index} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          %collapse_shape_16 = memref.collapse_shape %expand_shape_15 [[0, 1], [2, 3]] : memref<4x1x8x8xf32, strided<[136, 64, 8, 1]>, #hivm.address_space<ub>> into memref<4x64xf32, strided<[136, 1]>, #hivm.address_space<ub>>
          %collapse_shape_17 = memref.collapse_shape %subview_10 [[0, 1], [2, 3]] : memref<4x1x8x8xf32, strided<[128, 128, 8, 1], offset: ?>, #hivm.address_space<cbuf>> into memref<4x64xf32, strided<[128, 1], offset: ?>, #hivm.address_space<cbuf>>
          hivm.hir.sync_block_wait[<VECTOR>, <PIPE_MTE1>, <PIPE_MTE3>] flag = %76
          hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE3>, <EVENT_ID0>]
          hivm.hir.copy ins(%collapse_shape_16 : memref<4x64xf32, strided<[136, 1]>, #hivm.address_space<ub>>) outs(%collapse_shape_17 : memref<4x64xf32, strided<[128, 1], offset: ?>, #hivm.address_space<cbuf>>) {"hivm.inserted-copy", tiled_op}
          hivm.hir.set_flag[<PIPE_MTE3>, <PIPE_V>, <EVENT_ID0>]
          hivm.hir.sync_block_set[<VECTOR>, <PIPE_MTE3>, <PIPE_MTE1>] flag = 1
          memref.store %c1_i32, %alloca_3[] : memref<i32>
          %86 = arith.addi %45, %c2_i64 : i64
          memref.store %86, %alloca_0[%c0] : memref<1xi64>
          scf.for %arg15 = %c2_i32 to %c4_i32 step %c1_i32  : i32 {
            %113 = memref.load %alloca_0[%c0] : memref<1xi64>
            %114 = arith.remui %113, %c2_i64 : i64
            %115 = arith.index_cast %114 : i64 to index
            %116 = arith.index_cast %115 : index to i1
            %117 = arith.select %116, %c1_i64, %c2_i64 : i64
            %118 = affine.apply #map12()[%115]
            %119 = arith.index_cast %118 : index to i64
            %120 = arith.cmpi eq, %114, %c1_i64 : i64
            %121 = arith.select %120, %c4352_i64, %c32_i64 : i64
            %122 = hivm.hir.pointer_cast(%121) : memref<8x32xf32, #hivm.address_space<ub>>
            %123 = arith.select %120, %c4096_i64, %c0_i64 : i64
            %124 = hivm.hir.pointer_cast(%123) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
            %125 = arith.select %120, %c0_i64, %c4096_i64 : i64
            %126 = hivm.hir.pointer_cast(%125) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
            annotation.mark %126 {hivm.preload_local_buffer = 1 : i32} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
            annotation.mark %124 {hivm.preload_local_buffer = 1 : i32} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
            %subview_20 = memref.subview %124[0, 0, %8, 0] [4, 1, 8, 8] [1, 1, 1, 1] {to_be_bubbled_slice} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>> to memref<4x1x8x8xf32, strided<[128, 128, 8, 1], offset: ?>, #hivm.address_space<cbuf>>
            %127 = arith.muli %arg15, %c32_i32 : i32
            %128 = arith.index_cast %127 : i32 to index
            %129 = affine.apply #map5()[%128, %21]
            %130 = affine.apply #map4()[%128]
            %reinterpret_cast_21 = memref.reinterpret_cast %arg2 to offset: [%129], sizes: [16, 32], strides: [128, 1] : memref<?xf32, #hivm.address_space<gm>> to memref<16x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
            %131 = arith.maxsi %128, %c128 : index
            %132 = arith.minsi %130, %131 : index
            %133 = affine.apply #map2()[%132, %128]
            %134 = arith.minsi %133, %c32 : index
            %135 = arith.maxsi %134, %c0 : index
            %136 = arith.cmpi slt, %135, %c32 : index
            %137 = arith.ori %65, %136 : i1
            %subview_22 = memref.subview %reinterpret_cast_21[%8, 0] [%68, %135] [1, 1] : memref<16x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>> to memref<?x?xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
            %subview_23 = memref.subview %122[0, 0] [%68, %135] [1, 1] : memref<8x32xf32, #hivm.address_space<ub>> to memref<?x?xf32, strided<[32, 1]>, #hivm.address_space<ub>>
            scf.if %137 {
              func.call @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_0(%122) {hivm.vector_function, no_inline} : (memref<8x32xf32, #hivm.address_space<ub>>) -> ()
              hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID0>]
              hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID0>]
            } {hivm.unlikely_condition}
            hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, %117]
            hivm.hir.load ins(%subview_22 : memref<?x?xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>) outs(%subview_23 : memref<?x?xf32, strided<[32, 1]>, #hivm.address_space<ub>>) pad_mode = <PadValue> pad_value = %cst : f32
            hivm.hir.set_flag[<PIPE_MTE2>, <PIPE_V>, <EVENT_ID0>]
            %138 = hivm.hir.pointer_cast(%c1056_i64) : memref<4x17x8x1xf32, #hivm.address_space<ub>>
            %subview_24 = memref.subview %138[0, 0, 0, 0] [4, 8, 8, 1] [1, 1, 1, 1] : memref<4x17x8x1xf32, #hivm.address_space<ub>> to memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>>
            hivm.hir.wait_flag[<PIPE_MTE3>, <PIPE_V>, <EVENT_ID0>]
            hivm.hir.wait_flag[<PIPE_MTE2>, <PIPE_V>, <EVENT_ID0>]
            func.call @n6_pd1972_combination_kernel_mix_aiv_fused_0_outlined_vf_0(%122, %24, %subview_24) {hivm.vector_function, no_inline} : (memref<8x32xf32, #hivm.address_space<ub>>, f32, memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>>) -> ()
            hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE3>, <EVENT_ID0>]
            hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, %117]
            %expand_shape_25 = memref.expand_shape %subview_24 [[0], [1, 2], [3]] output_shape [4, 1, 8, 8] : memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>> into memref<4x1x8x8xf32, strided<[136, 64, 8, 1]>, #hivm.address_space<ub>>
            annotation.mark %124 {effects = ["write", "read"], hivm.tightly_coupled_buffer = #hivm.tightly_coupled_buffer<1>, hivm.tiling_dim = 2 : index} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
            %collapse_shape_26 = memref.collapse_shape %expand_shape_25 [[0, 1], [2, 3]] : memref<4x1x8x8xf32, strided<[136, 64, 8, 1]>, #hivm.address_space<ub>> into memref<4x64xf32, strided<[136, 1]>, #hivm.address_space<ub>>
            %collapse_shape_27 = memref.collapse_shape %subview_20 [[0, 1], [2, 3]] : memref<4x1x8x8xf32, strided<[128, 128, 8, 1], offset: ?>, #hivm.address_space<cbuf>> into memref<4x64xf32, strided<[128, 1], offset: ?>, #hivm.address_space<cbuf>>
            hivm.hir.sync_block_wait[<VECTOR>, <PIPE_MTE1>, <PIPE_MTE3>] flag = %119
            hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE3>, <EVENT_ID0>]
            hivm.hir.copy ins(%collapse_shape_26 : memref<4x64xf32, strided<[136, 1]>, #hivm.address_space<ub>>) outs(%collapse_shape_27 : memref<4x64xf32, strided<[128, 1], offset: ?>, #hivm.address_space<cbuf>>) {"hivm.inserted-copy", tiled_op}
            hivm.hir.set_flag[<PIPE_MTE3>, <PIPE_V>, <EVENT_ID0>]
            hivm.hir.sync_block_set[<VECTOR>, <PIPE_MTE3>, <PIPE_MTE1>] flag = 1
            %139 = memref.load %alloca_3[] : memref<i32>
            %140 = arith.addi %139, %c1_i32 : i32
            memref.store %140, %alloca_3[] : memref<i32>
            %141 = arith.addi %113, %c1_i64 : i64
            memref.store %141, %alloca_0[%c0] : memref<1xi64>
          }
          %87 = memref.load %alloca_0[%c0] : memref<1xi64>
          %88 = arith.remui %87, %c2_i64 : i64
          %89 = arith.cmpi eq, %88, %c1_i64 : i64
          %90 = arith.select %89, %c4096_i64, %c0_i64 : i64
          %91 = hivm.hir.pointer_cast(%90) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          %92 = arith.select %89, %c0_i64, %c4096_i64 : i64
          %93 = hivm.hir.pointer_cast(%92) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          annotation.mark %93 {hivm.preload_local_buffer = 1 : i32} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          annotation.mark %91 {hivm.preload_local_buffer = 1 : i32} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          %94 = memref.load %alloca_3[] : memref<i32>
          %95 = arith.addi %94, %c1_i32 : i32
          memref.store %95, %alloca_3[] : memref<i32>
          %96 = arith.addi %87, %c1_i64 : i64
          memref.store %96, %alloca_0[%c0] : memref<1xi64>
          %97 = arith.remui %96, %c2_i64 : i64
          %98 = arith.cmpi eq, %97, %c1_i64 : i64
          %99 = arith.select %98, %c4096_i64, %c0_i64 : i64
          %100 = hivm.hir.pointer_cast(%99) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          %101 = arith.select %98, %c0_i64, %c4096_i64 : i64
          %102 = hivm.hir.pointer_cast(%101) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          annotation.mark %102 {hivm.preload_local_buffer = 1 : i32} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          annotation.mark %100 {hivm.preload_local_buffer = 1 : i32} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          %103 = arith.addi %87, %c2_i64 : i64
          memref.store %103, %alloca_0[%c0] : memref<1xi64>
          %104 = hivm.hir.pointer_cast(%c3232_i64) : memref<8x16xf32, #hivm.address_space<ub>>
          annotation.mark %104 {effects = ["write", "read"], hivm.tightly_coupled_buffer = #hivm.tightly_coupled_buffer<0>, hivm.tiling_dim = 0 : index, tiledAlloc} : memref<8x16xf32, #hivm.address_space<ub>>
          %105 = arith.index_cast %44 : i32 to index
          %106 = affine.apply #map1()[%105]
          %107 = arith.maxsi %105, %c128 : index
          %108 = arith.minsi %106, %107 : index
          %109 = affine.apply #map2()[%108, %105]
          %subview_18 = memref.subview %104[0, 0] [8, %109] [1, 1] : memref<8x16xf32, #hivm.address_space<ub>> to memref<8x?xf32, strided<[16, 1]>, #hivm.address_space<ub>>
          %110 = hivm.hir.pointer_cast(%c3744_i64) : memref<8x16xf32, #hivm.address_space<ub>>
          func.call @n6_pd1972_combination_kernel_mix_aiv_fused_1_outlined_vf_0(%110) {hivm.vector_function, no_inline} : (memref<8x16xf32, #hivm.address_space<ub>>) -> ()
          %subview_19 = memref.subview %110[0, 0] [8, %109] [1, 1] : memref<8x16xf32, #hivm.address_space<ub>> to memref<8x?xf32, strided<[16, 1]>, #hivm.address_space<ub>>
          hivm.hir.sync_block_wait[<VECTOR>, <PIPE_FIX>, <PIPE_V>] flag = 0
          hivm.hir.copy ins(%subview_18 : memref<8x?xf32, strided<[16, 1]>, #hivm.address_space<ub>>) outs(%subview_19 : memref<8x?xf32, strided<[16, 1]>, #hivm.address_space<ub>>)
          hivm.hir.sync_block_set[<VECTOR>, <PIPE_V>, <PIPE_FIX>] flag = 0
          %111 = hivm.hir.pointer_cast(%c4256_i64) : memref<8xf32, #hivm.address_space<ub>>
          func.call @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_1(%110, %111) {hivm.vector_function, no_inline} : (memref<8x16xf32, #hivm.address_space<ub>>, memref<8xf32, #hivm.address_space<ub>>) -> ()
          %112 = hivm.hir.pointer_cast(%c4288_i64) : memref<8xf32, #hivm.address_space<ub>>
          func.call @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_2(%arg14, %111, %112) {hivm.vector_function, no_inline} : (memref<8xf32, #hivm.address_space<ub>>, memref<8xf32, #hivm.address_space<ub>>, memref<8xf32, #hivm.address_space<ub>>) -> ()
          scf.yield %112 : memref<8xf32, #hivm.address_space<ub>>
        }
        hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID1>]
        hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID2>]
        hivm.hir.wait_flag[<PIPE_MTE3>, <PIPE_V>, <EVENT_ID0>]
        %reinterpret_cast_1 = memref.reinterpret_cast %arg5 to offset: [%21], sizes: [16], strides: [1] : memref<?xf32, #hivm.address_space<gm>> to memref<16xf32, strided<[1], offset: ?>, #hivm.address_space<gm>>
        %27 = arith.maxsi %21, %c32 : index
        %28 = arith.minsi %23, %27 : index
        %29 = affine.apply #map2()[%28, %21]
        %30 = arith.cmpi slt, %29, %c16 : index
        %31 = arith.minsi %8, %29 : index
        %32 = affine.apply #map15()[%31, %28, %21]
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