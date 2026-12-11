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
        %23 = affine.apply affine_map<()[s0] -> (s0 - ((s0 + 1) floordiv 2) * 2 + 2)>()[%20]
        %24 = arith.index_cast %23 : index to i64
        %25 = arith.cmpi eq, %19, %c1_i64 : i64
        %26 = arith.select %25, %c6144_i64, %c2048_i64 : i64
        %27 = hivm.hir.pointer_cast(%26) : memref<2x2x16x8xf32, #hivm.address_space<cbuf>>
        %28 = arith.select %25, %c0_i64, %c4096_i64 : i64
        %29 = hivm.hir.pointer_cast(%28) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
        %30 = arith.index_cast %16 : i32 to index
        %reinterpret_cast = memref.reinterpret_cast %arg4 to offset: [%30], sizes: [32, 16], strides: [128, 1] : memref<?xf32, #hivm.address_space<gm>> to memref<32x16xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
        %31 = affine.apply affine_map<()[s0] -> (s0 + 16)>()[%30]
        %32 = arith.maxsi %30, %c128 : index
        %33 = arith.minsi %31, %32 : index
        %34 = affine.apply affine_map<()[s0, s1] -> (s0 - s1)>()[%33, %30]
        %35 = arith.minsi %34, %c16 : index
        %36 = arith.maxsi %35, %c0 : index
        %37 = arith.cmpi slt, %36, %c16 : index
        %subview = memref.subview %reinterpret_cast[0, 0] [32, %36] [1, 1] : memref<32x16xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>> to memref<32x?xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
        %cast = memref.cast %subview : memref<32x?xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>> to memref<?x?xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
        %38 = affine.apply affine_map<(d0) -> (d0 ceildiv 8)>(%36)
        %subview_2 = memref.subview %27[0, 0, 0, 0] [%38, 2, 16, 8] [1, 1, 1, 1] : memref<2x2x16x8xf32, #hivm.address_space<cbuf>> to memref<?x2x16x8xf32, strided<[256, 128, 8, 1]>, #hivm.address_space<cbuf>>
        %cast_3 = memref.cast %subview_2 : memref<?x2x16x8xf32, strided<[256, 128, 8, 1]>, #hivm.address_space<cbuf>> to memref<?x?x16x8xf32, strided<[256, 128, 8, 1]>, #hivm.address_space<cbuf>>
        scf.if %37 {
          hivm.hir.set_flag[<PIPE_MTE1>, <PIPE_MTE2>, <EVENT_ID0>]
          %collapse_shape = memref.collapse_shape %27 [[0, 1, 2, 3]] : memref<2x2x16x8xf32, #hivm.address_space<cbuf>> into memref<512xf32, #hivm.address_space<cbuf>>
          hivm.hir.wait_flag[<PIPE_MTE1>, <PIPE_MTE2>, <EVENT_ID0>]
          hivm.hir.vbrc ins(%cst : f32) outs(%collapse_shape : memref<512xf32, #hivm.address_space<cbuf>>)
          hivm.hir.pipe_barrier[<PIPE_MTE2>]
        } {hivm.unlikely_condition}
        hivm.hir.wait_flag[<PIPE_MTE1>, <PIPE_MTE2>, %22]
        hivm.hir.nd2nz {dst_continuous} ins(%cast : memref<?x?xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>) outs(%cast_3 : memref<?x?x16x8xf32, strided<[256, 128, 8, 1]>, #hivm.address_space<cbuf>>)
        hivm.hir.set_flag[<PIPE_MTE2>, <PIPE_MTE1>, <EVENT_ID0>]
        hivm.hir.sync_block_wait[<CUBE>, <PIPE_MTE3>, <PIPE_MTE1>] flag = 1
        hivm.hir.mmadL1 {already_set_real_mkn, fixpipe_for_result_already_inserted = true, hivm.remain_in_l0c, normalized_in_L0C} ins(%29, %27, %true, %c16, %c32, %c16 : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>, memref<2x2x16x8xf32, #hivm.address_space<cbuf>>, i1, index, index, index) outs(%12 : memref<1x1x16x16xf32, #hivm.address_space<cc>>) sync_related_args(%c-1_i64, %c0_i64, %c-1_i64, %22, %c-1_i64, %c-1_i64, %c-1_i64 : i64, i64, i64, i64, i64, i64, i64)
        hivm.hir.sync_block_set[<CUBE>, <PIPE_MTE1>, <PIPE_MTE3>] flag = %24
        memref.store %c1_i32, %alloca_1[] : memref<i32>
        %39 = arith.addi %17, %c2_i64 : i64
        memref.store %39, %alloca_0[%c0] : memref<1xi64>
        scf.for %arg14 = %c2_i32 to %c4_i32 step %c1_i32  : i32 {
          %60 = arith.subi %arg14, %c1_i32 : i32
          %61 = memref.load %alloca_0[%c0] : memref<1xi64>
          %62 = arith.remui %61, %c2_i64 : i64
          %63 = arith.index_cast %62 : i64 to index
          %64 = arith.index_cast %63 : index to i1
          %65 = arith.select %64, %c1_i64, %c2_i64 : i64
          %66 = affine.apply affine_map<()[s0] -> (s0 - ((s0 + 1) floordiv 2) * 2 + 2)>()[%63]
          %67 = arith.index_cast %66 : index to i64
          %68 = arith.cmpi eq, %62, %c1_i64 : i64
          %69 = arith.select %68, %c6144_i64, %c2048_i64 : i64
          %70 = hivm.hir.pointer_cast(%69) : memref<2x2x16x8xf32, #hivm.address_space<cbuf>>
          %71 = arith.select %68, %c0_i64, %c4096_i64 : i64
          %72 = hivm.hir.pointer_cast(%71) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          %73 = arith.muli %60, %c32_i32 : i32
          %74 = arith.index_cast %73 : i32 to index
          %75 = affine.apply affine_map<()[s0] -> (s0 + 32)>()[%74]
          %76 = arith.maxsi %74, %c128 : index
          %77 = arith.minsi %75, %76 : index
          %78 = affine.apply affine_map<()[s0, s1] -> (s0 - s1)>()[%77, %74]
          %79 = arith.minsi %78, %c32 : index
          %80 = arith.maxsi %79, %c0 : index
          %81 = arith.cmpi slt, %80, %c32 : index
          %82 = affine.apply affine_map<()[s0, s1] -> (s0 + s1 * 128)>()[%30, %74]
          %reinterpret_cast_9 = memref.reinterpret_cast %arg4 to offset: [%82], sizes: [32, 16], strides: [128, 1] : memref<?xf32, #hivm.address_space<gm>> to memref<32x16xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
          %83 = arith.ori %81, %37 : i1
          %subview_10 = memref.subview %reinterpret_cast_9[0, 0] [%80, %36] [1, 1] : memref<32x16xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>> to memref<?x?xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
          %84 = affine.apply affine_map<(d0) -> (d0 ceildiv 16)>(%80)
          %subview_11 = memref.subview %70[0, 0, 0, 0] [%38, %84, 16, 8] [1, 1, 1, 1] : memref<2x2x16x8xf32, #hivm.address_space<cbuf>> to memref<?x?x16x8xf32, strided<[256, 128, 8, 1]>, #hivm.address_space<cbuf>>
          scf.if %83 {
            hivm.hir.set_flag[<PIPE_MTE1>, <PIPE_MTE2>, <EVENT_ID0>]
            %collapse_shape = memref.collapse_shape %70 [[0, 1, 2, 3]] : memref<2x2x16x8xf32, #hivm.address_space<cbuf>> into memref<512xf32, #hivm.address_space<cbuf>>
            hivm.hir.wait_flag[<PIPE_MTE1>, <PIPE_MTE2>, <EVENT_ID0>]
            hivm.hir.vbrc ins(%cst : f32) outs(%collapse_shape : memref<512xf32, #hivm.address_space<cbuf>>)
            hivm.hir.pipe_barrier[<PIPE_MTE2>]
          } {hivm.unlikely_condition}
          hivm.hir.wait_flag[<PIPE_MTE1>, <PIPE_MTE2>, %65]
          hivm.hir.nd2nz {dst_continuous} ins(%subview_10 : memref<?x?xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>) outs(%subview_11 : memref<?x?x16x8xf32, strided<[256, 128, 8, 1]>, #hivm.address_space<cbuf>>)
          hivm.hir.set_flag[<PIPE_MTE2>, <PIPE_MTE1>, <EVENT_ID0>]
          %85 = memref.load %alloca_1[] : memref<i32>
          %86 = arith.cmpi eq, %85, %c0_i32 : i32
          hivm.hir.sync_block_wait[<CUBE>, <PIPE_MTE3>, <PIPE_MTE1>] flag = 1
          hivm.hir.mmadL1 {already_set_real_mkn, fixpipe_for_result_already_inserted = true, hivm.remain_in_l0c, normalized_in_L0C} ins(%72, %70, %86, %c16, %c32, %c16 : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>, memref<2x2x16x8xf32, #hivm.address_space<cbuf>>, i1, index, index, index) outs(%12 : memref<1x1x16x16xf32, #hivm.address_space<cc>>) sync_related_args(%c-1_i64, %c0_i64, %c-1_i64, %65, %c-1_i64, %c-1_i64, %c-1_i64 : i64, i64, i64, i64, i64, i64, i64)
          hivm.hir.sync_block_set[<CUBE>, <PIPE_MTE1>, <PIPE_MTE3>] flag = %67
          %87 = arith.addi %85, %c1_i32 : i32
          memref.store %87, %alloca_1[] : memref<i32>
          %88 = arith.addi %61, %c1_i64 : i64
          memref.store %88, %alloca_0[%c0] : memref<1xi64>
        }
        %40 = memref.load %alloca_0[%c0] : memref<1xi64>
        %41 = arith.remui %40, %c2_i64 : i64
        %42 = arith.index_cast %41 : i64 to index
        %43 = arith.index_cast %42 : index to i1
        %44 = arith.select %43, %c1_i64, %c2_i64 : i64
        %45 = affine.apply affine_map<()[s0] -> (s0 - ((s0 + 1) floordiv 2) * 2 + 2)>()[%42]
        %46 = arith.index_cast %45 : index to i64
        %47 = arith.cmpi eq, %41, %c1_i64 : i64
        %48 = arith.select %47, %c6144_i64, %c2048_i64 : i64
        %49 = hivm.hir.pointer_cast(%48) : memref<2x2x16x8xf32, #hivm.address_space<cbuf>>
        %50 = arith.select %47, %c0_i64, %c4096_i64 : i64
        %51 = hivm.hir.pointer_cast(%50) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
        %52 = affine.apply affine_map<()[s0] -> (s0 + 12288)>()[%30]
        %reinterpret_cast_4 = memref.reinterpret_cast %arg4 to offset: [%52], sizes: [32, 16], strides: [128, 1] : memref<?xf32, #hivm.address_space<gm>> to memref<32x16xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
        %subview_5 = memref.subview %reinterpret_cast_4[0, 0] [32, %36] [1, 1] : memref<32x16xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>> to memref<32x?xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
        %cast_6 = memref.cast %subview_5 : memref<32x?xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>> to memref<?x?xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
        %subview_7 = memref.subview %49[0, 0, 0, 0] [%38, 2, 16, 8] [1, 1, 1, 1] : memref<2x2x16x8xf32, #hivm.address_space<cbuf>> to memref<?x2x16x8xf32, strided<[256, 128, 8, 1]>, #hivm.address_space<cbuf>>
        %cast_8 = memref.cast %subview_7 : memref<?x2x16x8xf32, strided<[256, 128, 8, 1]>, #hivm.address_space<cbuf>> to memref<?x?x16x8xf32, strided<[256, 128, 8, 1]>, #hivm.address_space<cbuf>>
        scf.if %37 {
          hivm.hir.set_flag[<PIPE_MTE1>, <PIPE_MTE2>, <EVENT_ID0>]
          %collapse_shape = memref.collapse_shape %49 [[0, 1, 2, 3]] : memref<2x2x16x8xf32, #hivm.address_space<cbuf>> into memref<512xf32, #hivm.address_space<cbuf>>
          hivm.hir.wait_flag[<PIPE_MTE1>, <PIPE_MTE2>, <EVENT_ID0>]
          hivm.hir.vbrc ins(%cst : f32) outs(%collapse_shape : memref<512xf32, #hivm.address_space<cbuf>>)
          hivm.hir.pipe_barrier[<PIPE_MTE2>]
        } {hivm.unlikely_condition}
        hivm.hir.wait_flag[<PIPE_MTE1>, <PIPE_MTE2>, %44]
        hivm.hir.nd2nz {dst_continuous} ins(%cast_6 : memref<?x?xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>) outs(%cast_8 : memref<?x?x16x8xf32, strided<[256, 128, 8, 1]>, #hivm.address_space<cbuf>>)
        hivm.hir.set_flag[<PIPE_MTE2>, <PIPE_MTE1>, <EVENT_ID0>]
        %53 = memref.load %alloca_1[] : memref<i32>
        %54 = arith.cmpi eq, %53, %c0_i32 : i32
        hivm.hir.sync_block_wait[<CUBE>, <PIPE_MTE3>, <PIPE_MTE1>] flag = 1
        hivm.hir.mmadL1 {already_set_real_mkn, fixpipe_for_result_already_inserted = true, hivm.remain_in_l0c, normalized_in_L0C} ins(%51, %49, %54, %c16, %c32, %c16 : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>, memref<2x2x16x8xf32, #hivm.address_space<cbuf>>, i1, index, index, index) outs(%12 : memref<1x1x16x16xf32, #hivm.address_space<cc>>) sync_related_args(%c-1_i64, %c0_i64, %c-1_i64, %44, %c-1_i64, %c-1_i64, %c-1_i64 : i64, i64, i64, i64, i64, i64, i64)
        hivm.hir.sync_block_set[<CUBE>, <PIPE_MTE1>, <PIPE_MTE3>] flag = %46
        %55 = arith.addi %53, %c1_i32 : i32
        memref.store %55, %alloca_1[] : memref<i32>
        %56 = arith.addi %40, %c1_i64 : i64
        memref.store %56, %alloca_0[%c0] : memref<1xi64>
        %57 = arith.addi %40, %c2_i64 : i64
        memref.store %57, %alloca_0[%c0] : memref<1xi64>
        hivm.hir.set_flag[<PIPE_M>, <PIPE_FIX>, <EVENT_ID0>]
        %58 = hivm.hir.pointer_cast(%c3232_i64) : memref<8x16xf32, #hivm.address_space<ub>>
        hivm.hir.sync_block_wait[<CUBE>, <PIPE_V>, <PIPE_FIX>] flag = 0
        hivm.hir.wait_flag[<PIPE_M>, <PIPE_FIX>, <EVENT_ID0>]
        hivm.hir.pipe_barrier[<PIPE_FIX>]
        hivm.hir.fixpipe {dma_mode = #hivm.dma_mode<nz2nd>} ins(%12 : memref<1x1x16x16xf32, #hivm.address_space<cc>>) outs(%58 : memref<8x16xf32, #hivm.address_space<ub>>) dual_dst_mode = <ROW_SPLIT>
        hivm.hir.set_flag[<PIPE_FIX>, <PIPE_M>, %15]
        hivm.hir.sync_block_set[<CUBE>, <PIPE_FIX>, <PIPE_V>] flag = 0
        %59 = arith.addi %8, %c1_i64 : i64
        memref.store %59, %alloca[%c0] : memref<1xi64>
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
    %subview_1 = memref.subview %subview_0[0, 0] [1, 32] [1, 1] : memref<1x32xf32, strided<[32, 1], offset: ?>, #hivm.address_space<ub>> to memref<32xf32, affine_map<(d0)[s0] -> (d0 + s0)>, #hivm.address_space<ub>>
    %res = ave.hir.vload <NORM> %subview_1[%c0] : memref<32xf32, affine_map<(d0)[s0] -> (d0 + s0)>, #hivm.address_space<ub>> into vector<64xf32>
    %0 = ave.hir.pge <ALL> : vector<64xi1>
    %1 = ave.hir.vmuls %res, %arg1, %0 : vector<64xf32>, f32, vector<64xi1>
    %subview_2 = memref.subview %subview[0, 0, 0] [4, 1, 8] [1, 1, 1] : memref<4x1x8xf32, strided<[136, 8, 1], offset: ?>, #hivm.address_space<ub>> to memref<4x8xf32, affine_map<(d0, d1)[s0] -> (d0 * 136 + d1 + s0)>, #hivm.address_space<ub>>
    %2 = ave.hir.pge <VL32> : vector<64xi1>
    ave.hir.store_with_stride %subview_2[%c0, %c0], %c136, %2, %1 : memref<4x8xf32, affine_map<(d0, d1)[s0] -> (d0 * 136 + d1 + s0)>, #hivm.address_space<ub>>, vector<64xi1>, vector<64xf32>
  }
  return
}
func.func @n6_pd1972_combination_kernel_mix_aiv_fused_1_outlined_vf_0(%arg0: memref<8x16xf32, #hivm.address_space<ub>>) attributes {hfusion.has_fill, hivm.func_core_type = #hivm.func_core_type<AIV>, hivm.vector_function, no_inline} {
  %c0 = arith.constant 0 : index
  %c8 = arith.constant 8 : index
  %c1 = arith.constant 1 : index
  %cst = arith.constant 0.000000e+00 : f32
  %0 = ave.hir.pge <ALL> : vector<64xi1>
  %1 = ave.hir.broadcast %cst, %0 : f32, vector<64xi1> -> vector<64xf32>
  scf.for %arg1 = %c0 to %c8 step %c1 {
    %subview = memref.subview %arg0[%arg1, 0] [1, 16] [1, 1] : memref<8x16xf32, #hivm.address_space<ub>> to memref<1x16xf32, strided<[16, 1], offset: ?>, #hivm.address_space<ub>>
    %2 = ave.hir.pge <VL16> {mask_op_idx = 0 : i32} : vector<64xi1>
    %subview_0 = memref.subview %subview[0, 0] [1, 16] [1, 1] : memref<1x16xf32, strided<[16, 1], offset: ?>, #hivm.address_space<ub>> to memref<16xf32, affine_map<(d0)[s0] -> (d0 + s0)>, #hivm.address_space<ub>>
    ave.hir.masked_store <NORM_B32> %subview_0[%c0], %2, %1 : memref<16xf32, affine_map<(d0)[s0] -> (d0 + s0)>, #hivm.address_space<ub>>, vector<64xi1>, vector<64xf32>
  }
  return
}
func.func @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_0(%arg0: memref<8x32xf32, #hivm.address_space<ub>>) attributes {hfusion.has_fill, hivm.func_core_type = #hivm.func_core_type<AIV>, hivm.vector_function, no_inline} {
  %c0 = arith.constant 0 : index
  %c8 = arith.constant 8 : index
  %c1 = arith.constant 1 : index
  %cst = arith.constant 0.000000e+00 : f32
  %0 = ave.hir.pge <ALL> : vector<64xi1>
  %1 = ave.hir.broadcast %cst, %0 : f32, vector<64xi1> -> vector<64xf32>
  scf.for %arg1 = %c0 to %c8 step %c1 {
    %subview = memref.subview %arg0[%arg1, 0] [1, 32] [1, 1] : memref<8x32xf32, #hivm.address_space<ub>> to memref<1x32xf32, strided<[32, 1], offset: ?>, #hivm.address_space<ub>>
    %2 = ave.hir.pge <VL32> {mask_op_idx = 0 : i32} : vector<64xi1>
    %subview_0 = memref.subview %subview[0, 0] [1, 32] [1, 1] : memref<1x32xf32, strided<[32, 1], offset: ?>, #hivm.address_space<ub>> to memref<32xf32, affine_map<(d0)[s0] -> (d0 + s0)>, #hivm.address_space<ub>>
    ave.hir.masked_store <NORM_B32> %subview_0[%c0], %2, %1 : memref<32xf32, affine_map<(d0)[s0] -> (d0 + s0)>, #hivm.address_space<ub>>, vector<64xi1>, vector<64xf32>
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
    %subview_1 = memref.subview %subview_0[0, 0] [1, 16] [1, 1] : memref<1x16xf32, strided<[16, 1], offset: ?>, #hivm.address_space<ub>> to memref<16xf32, affine_map<(d0)[s0] -> (d0 + s0)>, #hivm.address_space<ub>>
    %res = ave.hir.vload <NORM> %subview_1[%c0] {functionType = #ave.func_dist_type<norm>} : memref<16xf32, affine_map<(d0)[s0] -> (d0 + s0)>, #hivm.address_space<ub>> into vector<64xf32>
    %3 = ave.hir.vsel %2, %res, %1 : vector<64xi1>, vector<64xf32>
    %subview_2 = memref.subview %subview[0] [1] [1] : memref<1xf32, strided<[1], offset: ?>, #hivm.address_space<ub>> to memref<f32, strided<[], offset: ?>, #hivm.address_space<ub>>
    %4 = ave.hir.pge <ALL> {functionType = #ave.func_dist_type<pb32>} : vector<64xi1>
    %5 = ave.hir.reduction <add>, %3, %4 : vector<64xf32>, vector<64xi1> -> vector<64xf32>
    %6 = builtin.unrealized_conversion_cast %5 : vector<64xf32> to vector<1xf32>
    %7 = ave.hir.pge <ALL> {functionType = #ave.func_dist_type<pb32>} : vector<1xi1>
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
  %8 = affine.apply affine_map<()[s0] -> (s0 * 8)>()[%7]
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
      %22 = affine.apply affine_map<()[s0] -> (s0 * 3)>()[%21]
      %23 = affine.apply affine_map<()[s0] -> (s0 + 16)>()[%21]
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
        %50 = affine.apply affine_map<()[s0] -> (s0 + 1)>()[%47]
        %51 = arith.index_cast %50 : index to i64
        %52 = arith.cmpi eq, %46, %c1_i64 : i64
        %53 = arith.select %52, %c4352_i64, %c32_i64 : i64
        %54 = hivm.hir.pointer_cast(%53) : memref<8x32xf32, #hivm.address_space<ub>>
        %55 = arith.select %52, %c4096_i64, %c0_i64 : i64
        %56 = hivm.hir.pointer_cast(%55) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
        %subview_4 = memref.subview %56[0, 0, %8, 0] [4, 1, 8, 8] [1, 1, 1, 1] {to_be_bubbled_slice} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>> to memref<4x1x8x8xf32, strided<[128, 128, 8, 1], offset: ?>, #hivm.address_space<cbuf>>
        %57 = affine.apply affine_map<()[s0] -> (s0 * 128)>()[%21]
        %reinterpret_cast_5 = memref.reinterpret_cast %arg2 to offset: [%57], sizes: [16, 32], strides: [128, 1] : memref<?xf32, #hivm.address_space<gm>> to memref<16x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
        %58 = arith.maxsi %21, %c32 : index
        %59 = arith.minsi %23, %58 : index
        %60 = affine.apply affine_map<()[s0, s1] -> (s0 - s1)>()[%59, %21]
        %61 = arith.minsi %60, %c16 : index
        %62 = arith.maxsi %61, %c0 : index
        %63 = arith.cmpi slt, %62, %c16 : index
        %64 = arith.minsi %8, %62 : index
        %65 = affine.apply affine_map<()[s0, s1] -> (s0 - s1)>()[%62, %64]
        %66 = arith.minsi %65, %c8 : index
        %subview_6 = memref.subview %reinterpret_cast_5[%8, 0] [%66, 32] [1, 1] : memref<16x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>> to memref<?x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
        %subview_7 = memref.subview %54[0, 0] [%66, 32] [1, 1] : memref<8x32xf32, #hivm.address_space<ub>> to memref<?x32xf32, strided<[32, 1]>, #hivm.address_space<ub>>
        scf.if %63 {
          func.call @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_0(%54) {hivm.vector_function, no_inline} : (memref<8x32xf32, #hivm.address_space<ub>>) -> ()
          hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID0>]
          hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID0>]
        } {hivm.unlikely_condition}
        hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, %49]
        hivm.hir.load ins(%subview_6 : memref<?x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>) outs(%subview_7 : memref<?x32xf32, strided<[32, 1]>, #hivm.address_space<ub>>) pad_mode = <PadValue> pad_value = %cst : f32
        hivm.hir.set_flag[<PIPE_MTE2>, <PIPE_V>, <EVENT_ID0>]
        %67 = hivm.hir.pointer_cast(%c1056_i64) : memref<4x17x8x1xf32, #hivm.address_space<ub>>
        %subview_8 = memref.subview %67[0, 0, 0, 0] [4, 8, 8, 1] [1, 1, 1, 1] : memref<4x17x8x1xf32, #hivm.address_space<ub>> to memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>>
        hivm.hir.wait_flag[<PIPE_MTE3>, <PIPE_V>, <EVENT_ID0>]
        hivm.hir.wait_flag[<PIPE_MTE2>, <PIPE_V>, <EVENT_ID0>]
        func.call @n6_pd1972_combination_kernel_mix_aiv_fused_0_outlined_vf_0(%54, %24, %subview_8) {hivm.vector_function, no_inline} : (memref<8x32xf32, #hivm.address_space<ub>>, f32, memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>>) -> ()
        hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE3>, <EVENT_ID0>]
        hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, %49]
        %expand_shape = memref.expand_shape %subview_8 [[0], [1, 2], [3]] output_shape [4, 1, 8, 8] : memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>> into memref<4x1x8x8xf32, strided<[136, 64, 8, 1]>, #hivm.address_space<ub>>
        %collapse_shape = memref.collapse_shape %expand_shape [[0, 1], [2, 3]] : memref<4x1x8x8xf32, strided<[136, 64, 8, 1]>, #hivm.address_space<ub>> into memref<4x64xf32, strided<[136, 1]>, #hivm.address_space<ub>>
        %collapse_shape_9 = memref.collapse_shape %subview_4 [[0, 1], [2, 3]] : memref<4x1x8x8xf32, strided<[128, 128, 8, 1], offset: ?>, #hivm.address_space<cbuf>> into memref<4x64xf32, strided<[128, 1], offset: ?>, #hivm.address_space<cbuf>>
        hivm.hir.sync_block_wait[<VECTOR>, <PIPE_MTE1>, <PIPE_MTE3>] flag = %51
        hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE3>, <EVENT_ID0>]
        hivm.hir.copy ins(%collapse_shape : memref<4x64xf32, strided<[136, 1]>, #hivm.address_space<ub>>) outs(%collapse_shape_9 : memref<4x64xf32, strided<[128, 1], offset: ?>, #hivm.address_space<cbuf>>) {"hivm.inserted-copy", tiled_op}
        hivm.hir.set_flag[<PIPE_MTE3>, <PIPE_V>, <EVENT_ID0>]
        hivm.hir.sync_block_set[<VECTOR>, <PIPE_MTE3>, <PIPE_MTE1>] flag = 1
        %68 = arith.addi %45, %c1_i64 : i64
        memref.store %68, %alloca_0[%c0] : memref<1xi64>
        %69 = arith.remui %68, %c2_i64 : i64
        %70 = arith.index_cast %69 : i64 to index
        %71 = arith.index_cast %70 : index to i1
        %72 = arith.select %71, %c1_i64, %c2_i64 : i64
        %73 = affine.apply affine_map<()[s0] -> (s0 + 1)>()[%70]
        %74 = arith.index_cast %73 : index to i64
        %75 = arith.cmpi eq, %69, %c1_i64 : i64
        %76 = arith.select %75, %c4352_i64, %c32_i64 : i64
        %77 = hivm.hir.pointer_cast(%76) : memref<8x32xf32, #hivm.address_space<ub>>
        %78 = arith.select %75, %c4096_i64, %c0_i64 : i64
        %79 = hivm.hir.pointer_cast(%78) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
        %subview_10 = memref.subview %79[0, 0, %8, 0] [4, 1, 8, 8] [1, 1, 1, 1] {to_be_bubbled_slice} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>> to memref<4x1x8x8xf32, strided<[128, 128, 8, 1], offset: ?>, #hivm.address_space<cbuf>>
        %80 = affine.apply affine_map<()[s0] -> (s0 * 128 + 32)>()[%21]
        %reinterpret_cast_11 = memref.reinterpret_cast %arg2 to offset: [%80], sizes: [16, 32], strides: [128, 1] : memref<?xf32, #hivm.address_space<gm>> to memref<16x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
        %subview_12 = memref.subview %reinterpret_cast_11[%8, 0] [%66, 32] [1, 1] : memref<16x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>> to memref<?x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
        %subview_13 = memref.subview %77[0, 0] [%66, 32] [1, 1] : memref<8x32xf32, #hivm.address_space<ub>> to memref<?x32xf32, strided<[32, 1]>, #hivm.address_space<ub>>
        scf.if %63 {
          func.call @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_0(%77) {hivm.vector_function, no_inline} : (memref<8x32xf32, #hivm.address_space<ub>>) -> ()
          hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID0>]
          hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID0>]
        } {hivm.unlikely_condition}
        hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, %72]
        hivm.hir.load ins(%subview_12 : memref<?x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>) outs(%subview_13 : memref<?x32xf32, strided<[32, 1]>, #hivm.address_space<ub>>) pad_mode = <PadValue> pad_value = %cst : f32
        hivm.hir.set_flag[<PIPE_MTE2>, <PIPE_V>, <EVENT_ID0>]
        %81 = hivm.hir.pointer_cast(%c1056_i64) : memref<4x17x8x1xf32, #hivm.address_space<ub>>
        %subview_14 = memref.subview %81[0, 0, 0, 0] [4, 8, 8, 1] [1, 1, 1, 1] : memref<4x17x8x1xf32, #hivm.address_space<ub>> to memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>>
        hivm.hir.wait_flag[<PIPE_MTE3>, <PIPE_V>, <EVENT_ID0>]
        hivm.hir.wait_flag[<PIPE_MTE2>, <PIPE_V>, <EVENT_ID0>]
        func.call @n6_pd1972_combination_kernel_mix_aiv_fused_0_outlined_vf_0(%77, %24, %subview_14) {hivm.vector_function, no_inline} : (memref<8x32xf32, #hivm.address_space<ub>>, f32, memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>>) -> ()
        hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE3>, <EVENT_ID0>]
        hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, %72]
        %expand_shape_15 = memref.expand_shape %subview_14 [[0], [1, 2], [3]] output_shape [4, 1, 8, 8] : memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>> into memref<4x1x8x8xf32, strided<[136, 64, 8, 1]>, #hivm.address_space<ub>>
        %collapse_shape_16 = memref.collapse_shape %expand_shape_15 [[0, 1], [2, 3]] : memref<4x1x8x8xf32, strided<[136, 64, 8, 1]>, #hivm.address_space<ub>> into memref<4x64xf32, strided<[136, 1]>, #hivm.address_space<ub>>
        %collapse_shape_17 = memref.collapse_shape %subview_10 [[0, 1], [2, 3]] : memref<4x1x8x8xf32, strided<[128, 128, 8, 1], offset: ?>, #hivm.address_space<cbuf>> into memref<4x64xf32, strided<[128, 1], offset: ?>, #hivm.address_space<cbuf>>
        hivm.hir.sync_block_wait[<VECTOR>, <PIPE_MTE1>, <PIPE_MTE3>] flag = %74
        hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE3>, <EVENT_ID0>]
        hivm.hir.copy ins(%collapse_shape_16 : memref<4x64xf32, strided<[136, 1]>, #hivm.address_space<ub>>) outs(%collapse_shape_17 : memref<4x64xf32, strided<[128, 1], offset: ?>, #hivm.address_space<cbuf>>) {"hivm.inserted-copy", tiled_op}
        hivm.hir.set_flag[<PIPE_MTE3>, <PIPE_V>, <EVENT_ID0>]
        hivm.hir.sync_block_set[<VECTOR>, <PIPE_MTE3>, <PIPE_MTE1>] flag = 1
        memref.store %c1_i32, %alloca_3[] : memref<i32>
        %82 = arith.addi %45, %c2_i64 : i64
        memref.store %82, %alloca_0[%c0] : memref<1xi64>
        scf.for %arg15 = %c2_i32 to %c4_i32 step %c1_i32  : i32 {
          %97 = memref.load %alloca_0[%c0] : memref<1xi64>
          %98 = arith.remui %97, %c2_i64 : i64
          %99 = arith.index_cast %98 : i64 to index
          %100 = arith.index_cast %99 : index to i1
          %101 = arith.select %100, %c1_i64, %c2_i64 : i64
          %102 = affine.apply affine_map<()[s0] -> (s0 + 1)>()[%99]
          %103 = arith.index_cast %102 : index to i64
          %104 = arith.cmpi eq, %98, %c1_i64 : i64
          %105 = arith.select %104, %c4352_i64, %c32_i64 : i64
          %106 = hivm.hir.pointer_cast(%105) : memref<8x32xf32, #hivm.address_space<ub>>
          %107 = arith.select %104, %c4096_i64, %c0_i64 : i64
          %108 = hivm.hir.pointer_cast(%107) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          %subview_20 = memref.subview %108[0, 0, %8, 0] [4, 1, 8, 8] [1, 1, 1, 1] {to_be_bubbled_slice} : memref<4x1x16x8xf32, #hivm.address_space<cbuf>> to memref<4x1x8x8xf32, strided<[128, 128, 8, 1], offset: ?>, #hivm.address_space<cbuf>>
          %109 = arith.muli %arg15, %c32_i32 : i32
          %110 = arith.index_cast %109 : i32 to index
          %111 = affine.apply affine_map<()[s0, s1] -> (s0 + s1 * 128)>()[%110, %21]
          %112 = affine.apply affine_map<()[s0] -> (s0 + 32)>()[%110]
          %reinterpret_cast_21 = memref.reinterpret_cast %arg2 to offset: [%111], sizes: [16, 32], strides: [128, 1] : memref<?xf32, #hivm.address_space<gm>> to memref<16x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
          %113 = arith.maxsi %110, %c128 : index
          %114 = arith.minsi %112, %113 : index
          %115 = affine.apply affine_map<()[s0, s1] -> (s0 - s1)>()[%114, %110]
          %116 = arith.minsi %115, %c32 : index
          %117 = arith.maxsi %116, %c0 : index
          %118 = arith.cmpi slt, %117, %c32 : index
          %119 = arith.ori %63, %118 : i1
          %subview_22 = memref.subview %reinterpret_cast_21[%8, 0] [%66, %117] [1, 1] : memref<16x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>> to memref<?x?xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
          %subview_23 = memref.subview %106[0, 0] [%66, %117] [1, 1] : memref<8x32xf32, #hivm.address_space<ub>> to memref<?x?xf32, strided<[32, 1]>, #hivm.address_space<ub>>
          scf.if %119 {
            func.call @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_0(%106) {hivm.vector_function, no_inline} : (memref<8x32xf32, #hivm.address_space<ub>>) -> ()
            hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID0>]
            hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID0>]
          } {hivm.unlikely_condition}
          hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, %101]
          hivm.hir.load ins(%subview_22 : memref<?x?xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>) outs(%subview_23 : memref<?x?xf32, strided<[32, 1]>, #hivm.address_space<ub>>) pad_mode = <PadValue> pad_value = %cst : f32
          hivm.hir.set_flag[<PIPE_MTE2>, <PIPE_V>, <EVENT_ID0>]
          %120 = hivm.hir.pointer_cast(%c1056_i64) : memref<4x17x8x1xf32, #hivm.address_space<ub>>
          %subview_24 = memref.subview %120[0, 0, 0, 0] [4, 8, 8, 1] [1, 1, 1, 1] : memref<4x17x8x1xf32, #hivm.address_space<ub>> to memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>>
          hivm.hir.wait_flag[<PIPE_MTE3>, <PIPE_V>, <EVENT_ID0>]
          hivm.hir.wait_flag[<PIPE_MTE2>, <PIPE_V>, <EVENT_ID0>]
          func.call @n6_pd1972_combination_kernel_mix_aiv_fused_0_outlined_vf_0(%106, %24, %subview_24) {hivm.vector_function, no_inline} : (memref<8x32xf32, #hivm.address_space<ub>>, f32, memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>>) -> ()
          hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE3>, <EVENT_ID0>]
          hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, %101]
          %expand_shape_25 = memref.expand_shape %subview_24 [[0], [1, 2], [3]] output_shape [4, 1, 8, 8] : memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>> into memref<4x1x8x8xf32, strided<[136, 64, 8, 1]>, #hivm.address_space<ub>>
          %collapse_shape_26 = memref.collapse_shape %expand_shape_25 [[0, 1], [2, 3]] : memref<4x1x8x8xf32, strided<[136, 64, 8, 1]>, #hivm.address_space<ub>> into memref<4x64xf32, strided<[136, 1]>, #hivm.address_space<ub>>
          %collapse_shape_27 = memref.collapse_shape %subview_20 [[0, 1], [2, 3]] : memref<4x1x8x8xf32, strided<[128, 128, 8, 1], offset: ?>, #hivm.address_space<cbuf>> into memref<4x64xf32, strided<[128, 1], offset: ?>, #hivm.address_space<cbuf>>
          hivm.hir.sync_block_wait[<VECTOR>, <PIPE_MTE1>, <PIPE_MTE3>] flag = %103
          hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE3>, <EVENT_ID0>]
          hivm.hir.copy ins(%collapse_shape_26 : memref<4x64xf32, strided<[136, 1]>, #hivm.address_space<ub>>) outs(%collapse_shape_27 : memref<4x64xf32, strided<[128, 1], offset: ?>, #hivm.address_space<cbuf>>) {"hivm.inserted-copy", tiled_op}
          hivm.hir.set_flag[<PIPE_MTE3>, <PIPE_V>, <EVENT_ID0>]
          hivm.hir.sync_block_set[<VECTOR>, <PIPE_MTE3>, <PIPE_MTE1>] flag = 1
          %121 = memref.load %alloca_3[] : memref<i32>
          %122 = arith.addi %121, %c1_i32 : i32
          memref.store %122, %alloca_3[] : memref<i32>
          %123 = arith.addi %97, %c1_i64 : i64
          memref.store %123, %alloca_0[%c0] : memref<1xi64>
        }
        %83 = memref.load %alloca_0[%c0] : memref<1xi64>
        %84 = memref.load %alloca_3[] : memref<i32>
        %85 = arith.addi %84, %c1_i32 : i32
        memref.store %85, %alloca_3[] : memref<i32>
        %86 = arith.addi %83, %c1_i64 : i64
        memref.store %86, %alloca_0[%c0] : memref<1xi64>
        %87 = arith.addi %83, %c2_i64 : i64
        memref.store %87, %alloca_0[%c0] : memref<1xi64>
        %88 = hivm.hir.pointer_cast(%c3232_i64) : memref<8x16xf32, #hivm.address_space<ub>>
        %89 = arith.index_cast %44 : i32 to index
        %90 = affine.apply affine_map<()[s0] -> (s0 + 16)>()[%89]
        %91 = arith.maxsi %89, %c128 : index
        %92 = arith.minsi %90, %91 : index
        %93 = affine.apply affine_map<()[s0, s1] -> (s0 - s1)>()[%92, %89]
        %subview_18 = memref.subview %88[0, 0] [8, %93] [1, 1] : memref<8x16xf32, #hivm.address_space<ub>> to memref<8x?xf32, strided<[16, 1]>, #hivm.address_space<ub>>
        %94 = hivm.hir.pointer_cast(%c3744_i64) : memref<8x16xf32, #hivm.address_space<ub>>
        func.call @n6_pd1972_combination_kernel_mix_aiv_fused_1_outlined_vf_0(%94) {hivm.vector_function, no_inline} : (memref<8x16xf32, #hivm.address_space<ub>>) -> ()
        %subview_19 = memref.subview %94[0, 0] [8, %93] [1, 1] : memref<8x16xf32, #hivm.address_space<ub>> to memref<8x?xf32, strided<[16, 1]>, #hivm.address_space<ub>>
        hivm.hir.sync_block_wait[<VECTOR>, <PIPE_FIX>, <PIPE_V>] flag = 0
        hivm.hir.copy ins(%subview_18 : memref<8x?xf32, strided<[16, 1]>, #hivm.address_space<ub>>) outs(%subview_19 : memref<8x?xf32, strided<[16, 1]>, #hivm.address_space<ub>>)
        hivm.hir.sync_block_set[<VECTOR>, <PIPE_V>, <PIPE_FIX>] flag = 0
        %95 = hivm.hir.pointer_cast(%c4256_i64) : memref<8xf32, #hivm.address_space<ub>>
        func.call @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_1(%94, %95) {hivm.vector_function, no_inline} : (memref<8x16xf32, #hivm.address_space<ub>>, memref<8xf32, #hivm.address_space<ub>>) -> ()
        %96 = hivm.hir.pointer_cast(%c4288_i64) : memref<8xf32, #hivm.address_space<ub>>
        func.call @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_2(%arg14, %95, %96) {hivm.vector_function, no_inline} : (memref<8xf32, #hivm.address_space<ub>>, memref<8xf32, #hivm.address_space<ub>>, memref<8xf32, #hivm.address_space<ub>>) -> ()
        scf.yield %96 : memref<8xf32, #hivm.address_space<ub>>
      }
      hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID1>]
      hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID2>]
      hivm.hir.wait_flag[<PIPE_MTE3>, <PIPE_V>, <EVENT_ID0>]
      %reinterpret_cast_1 = memref.reinterpret_cast %arg5 to offset: [%21], sizes: [16], strides: [1] : memref<?xf32, #hivm.address_space<gm>> to memref<16xf32, strided<[1], offset: ?>, #hivm.address_space<gm>>
      %27 = arith.maxsi %21, %c32 : index
      %28 = arith.minsi %23, %27 : index
      %29 = affine.apply affine_map<()[s0, s1] -> (s0 - s1)>()[%28, %21]
      %30 = arith.cmpi slt, %29, %c16 : index
      %31 = arith.minsi %8, %29 : index
      %32 = affine.apply affine_map<()[s0, s1, s2] -> (-s0 + s1 - s2)>()[%31, %28, %21]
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