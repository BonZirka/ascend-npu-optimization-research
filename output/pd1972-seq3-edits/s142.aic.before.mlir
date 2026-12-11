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
          %23 = affine.apply #map()[%20]
          %24 = arith.index_cast %23 : index to i64
          %25 = arith.cmpi eq, %19, %c1_i64 : i64
          %26 = arith.select %25, %c6144_i64, %c2048_i64 : i64
          %27 = hivm.hir.pointer_cast(%26) : memref<2x2x16x8xf32, #hivm.address_space<cbuf>>
          %28 = arith.select %25, %c0_i64, %c4096_i64 : i64
          %29 = hivm.hir.pointer_cast(%28) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          %30 = arith.index_cast %16 : i32 to index
          %reinterpret_cast = memref.reinterpret_cast %arg4 to offset: [%30], sizes: [32, 16], strides: [128, 1] : memref<?xf32, #hivm.address_space<gm>> to memref<32x16xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
          %31 = affine.apply #map1()[%30]
          %32 = arith.maxsi %30, %c128 : index
          %33 = arith.minsi %31, %32 : index
          %34 = affine.apply #map2()[%33, %30]
          %35 = arith.minsi %34, %c16 : index
          %36 = arith.maxsi %35, %c0 : index
          %37 = arith.cmpi slt, %36, %c16 : index
          %subview = memref.subview %reinterpret_cast[0, 0] [32, %36] [1, 1] : memref<32x16xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>> to memref<32x?xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
          %cast = memref.cast %subview : memref<32x?xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>> to memref<?x?xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
          %38 = affine.apply #map3(%36)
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
            %66 = affine.apply #map()[%63]
            %67 = arith.index_cast %66 : index to i64
            %68 = arith.cmpi eq, %62, %c1_i64 : i64
            %69 = arith.select %68, %c6144_i64, %c2048_i64 : i64
            %70 = hivm.hir.pointer_cast(%69) : memref<2x2x16x8xf32, #hivm.address_space<cbuf>>
            %71 = arith.select %68, %c0_i64, %c4096_i64 : i64
            %72 = hivm.hir.pointer_cast(%71) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
            %73 = arith.muli %60, %c32_i32 : i32
            %74 = arith.index_cast %73 : i32 to index
            %75 = affine.apply #map4()[%74]
            %76 = arith.maxsi %74, %c128 : index
            %77 = arith.minsi %75, %76 : index
            %78 = affine.apply #map2()[%77, %74]
            %79 = arith.minsi %78, %c32 : index
            %80 = arith.maxsi %79, %c0 : index
            %81 = arith.cmpi slt, %80, %c32 : index
            %82 = affine.apply #map5()[%30, %74]
            %reinterpret_cast_9 = memref.reinterpret_cast %arg4 to offset: [%82], sizes: [32, 16], strides: [128, 1] : memref<?xf32, #hivm.address_space<gm>> to memref<32x16xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
            %83 = arith.ori %81, %37 : i1
            %subview_10 = memref.subview %reinterpret_cast_9[0, 0] [%80, %36] [1, 1] : memref<32x16xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>> to memref<?x?xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
            %84 = affine.apply #map6(%80)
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
          %45 = affine.apply #map()[%42]
          %46 = arith.index_cast %45 : index to i64
          %47 = arith.cmpi eq, %41, %c1_i64 : i64
          %48 = arith.select %47, %c6144_i64, %c2048_i64 : i64
          %49 = hivm.hir.pointer_cast(%48) : memref<2x2x16x8xf32, #hivm.address_space<cbuf>>
          %50 = arith.select %47, %c0_i64, %c4096_i64 : i64
          %51 = hivm.hir.pointer_cast(%50) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          %52 = affine.apply #map7()[%30]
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
