#map = affine_map<()[s0] -> (s0 - ((s0 + 1) floordiv 2) * 2 + 2)>
#map1 = affine_map<()[s0, s1] -> (s0 + s1 * 128)>
#map2 = affine_map<()[s0] -> (s0 + 12288)>
#map3 = affine_map<()[s0] -> (s0 * 32)>
#map4 = affine_map<(d0)[s0] -> (d0 + s0)>
#map5 = affine_map<()[s0] -> (s0 * 8)>
#map6 = affine_map<(d0, d1)[s0] -> (d0 * 136 + d1 + s0)>
#map7 = affine_map<()[s0] -> (s0 * 16)>
#map8 = affine_map<()[s0] -> (s0 * 3)>
#map9 = affine_map<()[s0] -> (s0 + 16)>
#map10 = affine_map<()[s0] -> (s0 + 1)>
#map11 = affine_map<()[s0] -> (s0 * 128)>
#map12 = affine_map<()[s0, s1] -> (s0 - s1)>
#map13 = affine_map<()[s0, s1] -> (s0 + s1 * 1024)>
#map14 = affine_map<()[s0] -> (s0 * 64)>
#map15 = affine_map<()[s0] -> (s0 * 128 + 32)>
#map16 = affine_map<()[s0, s1, s2] -> (-s0 + s1 - s2)>
#map17 = affine_map<()[s0, s1] -> (s0 + s1 * 8)>
module attributes {dlti.target_system_spec = #dlti.target_system_spec<"NPU" : #hacc.target_device_spec<#dlti.dl_entry<"AI_CORE_COUNT", 28 : i32>, #dlti.dl_entry<"CUBE_CORE_COUNT", 28 : i32>, #dlti.dl_entry<"VECTOR_CORE_COUNT", 56 : i32>, #dlti.dl_entry<"UB_SIZE", 2031616 : i32>, #dlti.dl_entry<"L1_SIZE", 4194304 : i32>, #dlti.dl_entry<"L0A_SIZE", 524288 : i32>, #dlti.dl_entry<"L0B_SIZE", 524288 : i32>, #dlti.dl_entry<"L0C_SIZE", 2097152 : i32>, #dlti.dl_entry<"UB_ALIGN_SIZE", 256 : i32>, #dlti.dl_entry<"L1_ALIGN_SIZE", 256 : i32>, #dlti.dl_entry<"L0C_ALIGN_SIZE", 4096 : i32>, #dlti.dl_entry<"MINIMAL_D_CACHE_SIZE", 262144 : i32>, #dlti.dl_entry<"MAXIMUM_D_CACHE_SIZE", 983040 : i32>, #dlti.dl_entry<"ARCH", "dav-c310">>>, hacc.target = #hacc.target<"Ascend950PR_950z">, hivm.module_core_type = #hivm.module_core_type<MIX>, ssbuffer.insertionOptimization} {
  func.func @n6_pd1972_combination_kernel_mix_aic(%arg0: memref<?xi8, #hivm.address_space<gm>> {hacc.arg_type = #hacc.arg_type<sync_block_lock>}, %arg1: memref<?xi8, #hivm.address_space<gm>> {hacc.arg_type = #hacc.arg_type<workspace>}, %arg2: memref<?xf32, #hivm.address_space<gm>> {tt.tensor_kind = 0 : i32}, %arg3: memref<?xf32, #hivm.address_space<gm>> {tt.tensor_kind = 0 : i32}, %arg4: memref<?xf32, #hivm.address_space<gm>> {tt.tensor_kind = 0 : i32}, %arg5: memref<?xf32, #hivm.address_space<gm>> {tt.tensor_kind = 0 : i32}, %arg6: memref<?xf32, #hivm.address_space<gm>> {tt.tensor_kind = 1 : i32}, %arg7: i32, %arg8: i32, %arg9: i32, %arg10: i32, %arg11: i32) attributes {DirectlyUsedGMArgIdxList = [6], SyncBlockLockArgIdx = 0 : i64, WorkspaceArgIdx = 1 : i64, func_dyn_memref_args = dense<[true, true, true, true, true, true, true, false, false, false, false, false]> : vector<12xi1>, hacc.entry, hacc.function_kind = #hacc.function_kind<DEVICE>, hivm.func_core_type = #hivm.func_core_type<AIC>, hivm.part_of_mix, hivm.vf_mode = #hivm.vf_mode<MIX>, hivm_regbaseintrins.target = #hivm_regbaseintrins.target<"dav-c310">, mix_mode = "mix", parallel_mode = "mix_simd_simt"} {
    %0 = llvm.mlir.constant(0 : i64) : i64
    %1 = llvm.mlir.constant(0 : index) : i64
    %2 = llvm.mlir.constant(2 : i64) : i64
    %3 = llvm.mlir.constant(3232 : i64) : i64
    %4 = llvm.mlir.constant(6144 : i64) : i64
    %5 = llvm.mlir.constant(2048 : i64) : i64
    %6 = llvm.mlir.constant(4096 : i64) : i64
    %7 = llvm.mlir.constant(28 : i32) : i32
    %8 = llvm.mlir.constant(1 : i32) : i32
    %9 = llvm.mlir.constant(4 : i32) : i32
    %10 = llvm.mlir.constant(8 : i32) : i32
    %11 = llvm.mlir.constant(0 : i32) : i32
    %12 = llvm.mlir.constant(32 : i32) : i32
    %13 = llvm.mlir.constant(32 : index) : i64
    %14 = llvm.mlir.constant(1 : i8) : i8
    %15 = llvm.mlir.constant(1.000000e+00 : f32) : f32
    %16 = llvm.mlir.constant(false) : i1
    %17 = llvm.mlir.constant(0 : i8) : i8
    %18 = llvm.mlir.constant(1024 : i64) : i64
    %19 = llvm.mlir.constant(true) : i1
    %20 = llvm.mlir.constant(2 : i32) : i32
    %21 = llvm.mlir.constant(-1 : i64) : i64
    %22 = llvm.mlir.constant(1 : i64) : i64
    %23 = llvm.mlir.constant(16 : i32) : i32
    %24 = llvm.mlir.constant(16 : index) : i64
    %25 = builtin.unrealized_conversion_cast %24 : i64 to index
    %26 = builtin.unrealized_conversion_cast %13 : i64 to index
    %27 = builtin.unrealized_conversion_cast %1 : i64 to index
    %alloca = memref.alloca() : memref<1xi64>
    memref.store %0, %alloca[%27] : memref<1xi64>
    %28 = hivm.hir.pointer_cast(%0) : memref<1x1x16x16xf32, #hivm.address_space<cc>>
    %29 = builtin.unrealized_conversion_cast %28 : memref<1x1x16x16xf32, #hivm.address_space<cc>> to !llvm.struct<(ptr<5>, ptr<5>, i64, array<4 x i64>, array<4 x i64>)>
    %30 = hivm.hir.pointer_cast(%18) : memref<1x1x16x16xf32, #hivm.address_space<cc>>
    %31 = builtin.unrealized_conversion_cast %30 : memref<1x1x16x16xf32, #hivm.address_space<cc>> to !llvm.struct<(ptr<5>, ptr<5>, i64, array<4 x i64>, array<4 x i64>)>
    %alloca_0 = memref.alloca() : memref<1xi64>
    memref.store %0, %alloca_0[%27] : memref<1xi64>
    %32 = llvm.mul %arg9, %arg10 : i32
    %33 = llvm.mul %32, %arg11 : i32
    %34 = hivm.hir.get_block_idx -> i64
    %35 = llvm.trunc %34 : i64 to i32
    hivm.hir.sync_block_set[<CUBE>, <PIPE_MTE1>, <PIPE_MTE3>] flag = 1
    hivm.hir.sync_block_set[<CUBE>, <PIPE_MTE1>, <PIPE_MTE3>] flag = 2
    hivm.hir.set_flag[<PIPE_M>, <PIPE_MTE1>, <EVENT_ID0>]
    hivm.hir.set_flag[<PIPE_M>, <PIPE_MTE1>, <EVENT_ID1>]
    scf.for %arg12 = %35 to %33 step %7  : i32 {
      hivm.hir.set_ctrl false at ctrl[60]
      hivm.hir.set_ctrl true at ctrl[48]
      %36 = llvm.srem %arg12, %arg9  : i32
      %37 = llvm.icmp "slt" %36, %arg8 : i32
      scf.if %37 {
        hivm.hir.set_flag[<PIPE_MTE1>, <PIPE_MTE2>, <EVENT_ID1>]
        hivm.hir.set_flag[<PIPE_MTE1>, <PIPE_MTE2>, <EVENT_ID2>]
        hivm.hir.set_flag[<PIPE_FIX>, <PIPE_M>, <EVENT_ID0>]
        hivm.hir.set_flag[<PIPE_FIX>, <PIPE_M>, <EVENT_ID1>]
        scf.for %arg13 = %11 to %10 step %8  : i32 {
          hivm.hir.set_ctrl false at ctrl[60]
          hivm.hir.set_ctrl true at ctrl[48]
          %38 = memref.load %alloca[%27] {markDCacheInvalidatePatternVisited = 0 : i32} : memref<1xi64>
          %39 = llvm.urem %38, %2  : i64
          %40 = llvm.icmp "eq" %39, %22 : i64
          %41 = llvm.select %40, %31, %29 : i1, !llvm.struct<(ptr<5>, ptr<5>, i64, array<4 x i64>, array<4 x i64>)>
          %42 = builtin.unrealized_conversion_cast %41 : !llvm.struct<(ptr<5>, ptr<5>, i64, array<4 x i64>, array<4 x i64>)> to memref<1x1x16x16xf32, #hivm.address_space<cc>>
          %43 = llvm.trunc %39 : i64 to i1
          %44 = llvm.xor %43, %19  : i1
          %45 = llvm.zext %44 : i1 to i64
          %46 = llvm.mul %arg13, %23 : i32
          %alloca_1 = memref.alloca() {normalize_matmul_counter = 0 : i32} : memref<i32>
          memref.store %11, %alloca_1[] : memref<i32>
          hivm.hir.wait_flag[<PIPE_FIX>, <PIPE_M>, %45]
          %47 = memref.load %alloca_0[%27] {markDCacheInvalidatePatternVisited = 0 : i32} : memref<1xi64>
          %48 = llvm.add %47, %22 : i64
          memref.store %48, %alloca_0[%27] : memref<1xi64>
          %49 = llvm.urem %48, %2  : i64
          %50 = builtin.unrealized_conversion_cast %49 : i64 to index
          %51 = llvm.trunc %49 : i64 to i1
          %52 = llvm.select %51, %22, %2 : i1, i64
          %53 = affine.apply #map()[%50]
          %54 = builtin.unrealized_conversion_cast %53 : index to i64
          %55 = llvm.icmp "eq" %49, %22 : i64
          %56 = llvm.select %55, %4, %5 : i1, i64
          %57 = hivm.hir.pointer_cast(%56) : memref<2x2x16x8xf32, #hivm.address_space<cbuf>>
          %58 = llvm.select %55, %0, %6 : i1, i64
          %59 = hivm.hir.pointer_cast(%58) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          %60 = llvm.sext %46 : i32 to i64
          %61 = builtin.unrealized_conversion_cast %60 : i64 to index
          %reinterpret_cast = memref.reinterpret_cast %arg4 to offset: [%61], sizes: [32, 16], strides: [128, 1] : memref<?xf32, #hivm.address_space<gm>> to memref<32x16xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
          hivm.hir.wait_flag[<PIPE_MTE1>, <PIPE_MTE2>, %52]
          %cast = memref.cast %reinterpret_cast : memref<32x16xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>> to memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<gm>>
          %cast_2 = memref.cast %57 : memref<2x2x16x8xf32, #hivm.address_space<cbuf>> to memref<?x?x?x?xf32, strided<[?, ?, ?, ?], offset: ?>, #hivm.address_space<cbuf>>
          func.call @nd2nz_float(%cast, %cast_2, %11) : (memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<gm>>, memref<?x?x?x?xf32, strided<[?, ?, ?, ?], offset: ?>, #hivm.address_space<cbuf>>, i32) -> ()
          hivm.hir.set_flag[<PIPE_MTE2>, <PIPE_MTE1>, <EVENT_ID0>]
          hivm.hir.sync_block_wait[<CUBE>, <PIPE_MTE3>, <PIPE_MTE1>] flag = 1
          %cast_3 = memref.cast %59 : memref<4x1x16x8xf32, #hivm.address_space<cbuf>> to memref<?x?x?x?xf32, strided<[?, ?, ?, ?], offset: ?>, #hivm.address_space<cbuf>>
          %cast_4 = memref.cast %57 : memref<2x2x16x8xf32, #hivm.address_space<cbuf>> to memref<?x?x?x?xf32, strided<[?, ?, ?, ?], offset: ?>, #hivm.address_space<cbuf>>
          %cast_5 = memref.cast %42 : memref<1x1x16x16xf32, #hivm.address_space<cc>> to memref<?x?x?x?xf32, strided<[?, ?, ?, ?], offset: ?>, #hivm.address_space<cc>>
          func.call @mma_tile_float_to_float(%cast_3, %cast_4, %19, %25, %26, %25, %cast_5, %21, %0, %21, %52, %21, %21, %21, %17, %0) : (memref<?x?x?x?xf32, strided<[?, ?, ?, ?], offset: ?>, #hivm.address_space<cbuf>>, memref<?x?x?x?xf32, strided<[?, ?, ?, ?], offset: ?>, #hivm.address_space<cbuf>>, i1, index, index, index, memref<?x?x?x?xf32, strided<[?, ?, ?, ?], offset: ?>, #hivm.address_space<cc>>, i64, i64, i64, i64, i64, i64, i64, i8, i64) -> ()
          hivm.hir.sync_block_set[<CUBE>, <PIPE_MTE1>, <PIPE_MTE3>] flag = %54
          memref.store %8, %alloca_1[] : memref<i32>
          %62 = llvm.add %47, %2 : i64
          memref.store %62, %alloca_0[%27] : memref<1xi64>
          scf.for %arg14 = %20 to %9 step %8  : i32 {
            %82 = llvm.sub %arg14, %8 : i32
            %83 = memref.load %alloca_0[%27] {markDCacheInvalidatePatternVisited = 0 : i32} : memref<1xi64>
            %84 = llvm.urem %83, %2  : i64
            %85 = builtin.unrealized_conversion_cast %84 : i64 to index
            %86 = llvm.trunc %84 : i64 to i1
            %87 = llvm.select %86, %22, %2 : i1, i64
            %88 = affine.apply #map()[%85]
            %89 = builtin.unrealized_conversion_cast %88 : index to i64
            %90 = llvm.icmp "eq" %84, %22 : i64
            %91 = llvm.select %90, %4, %5 : i1, i64
            %92 = hivm.hir.pointer_cast(%91) : memref<2x2x16x8xf32, #hivm.address_space<cbuf>>
            %93 = llvm.select %90, %0, %6 : i1, i64
            %94 = hivm.hir.pointer_cast(%93) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
            %95 = llvm.mul %82, %12 : i32
            %96 = llvm.sext %95 : i32 to i64
            %97 = builtin.unrealized_conversion_cast %96 : i64 to index
            %98 = affine.apply #map1()[%61, %97]
            %reinterpret_cast_14 = memref.reinterpret_cast %arg4 to offset: [%98], sizes: [32, 16], strides: [128, 1] : memref<?xf32, #hivm.address_space<gm>> to memref<32x16xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
            hivm.hir.wait_flag[<PIPE_MTE1>, <PIPE_MTE2>, %87]
            %cast_15 = memref.cast %reinterpret_cast_14 : memref<32x16xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>> to memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<gm>>
            %cast_16 = memref.cast %92 : memref<2x2x16x8xf32, #hivm.address_space<cbuf>> to memref<?x?x?x?xf32, strided<[?, ?, ?, ?], offset: ?>, #hivm.address_space<cbuf>>
            func.call @nd2nz_float(%cast_15, %cast_16, %11) : (memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<gm>>, memref<?x?x?x?xf32, strided<[?, ?, ?, ?], offset: ?>, #hivm.address_space<cbuf>>, i32) -> ()
            hivm.hir.set_flag[<PIPE_MTE2>, <PIPE_MTE1>, <EVENT_ID0>]
            %99 = memref.load %alloca_1[] {markDCacheInvalidatePatternVisited = 0 : i32} : memref<i32>
            %100 = llvm.icmp "eq" %99, %11 : i32
            hivm.hir.sync_block_wait[<CUBE>, <PIPE_MTE3>, <PIPE_MTE1>] flag = 1
            %cast_17 = memref.cast %94 : memref<4x1x16x8xf32, #hivm.address_space<cbuf>> to memref<?x?x?x?xf32, strided<[?, ?, ?, ?], offset: ?>, #hivm.address_space<cbuf>>
            %cast_18 = memref.cast %92 : memref<2x2x16x8xf32, #hivm.address_space<cbuf>> to memref<?x?x?x?xf32, strided<[?, ?, ?, ?], offset: ?>, #hivm.address_space<cbuf>>
            %cast_19 = memref.cast %42 : memref<1x1x16x16xf32, #hivm.address_space<cc>> to memref<?x?x?x?xf32, strided<[?, ?, ?, ?], offset: ?>, #hivm.address_space<cc>>
            func.call @mma_tile_float_to_float(%cast_17, %cast_18, %100, %25, %26, %25, %cast_19, %21, %0, %21, %87, %21, %21, %21, %17, %0) : (memref<?x?x?x?xf32, strided<[?, ?, ?, ?], offset: ?>, #hivm.address_space<cbuf>>, memref<?x?x?x?xf32, strided<[?, ?, ?, ?], offset: ?>, #hivm.address_space<cbuf>>, i1, index, index, index, memref<?x?x?x?xf32, strided<[?, ?, ?, ?], offset: ?>, #hivm.address_space<cc>>, i64, i64, i64, i64, i64, i64, i64, i8, i64) -> ()
            hivm.hir.sync_block_set[<CUBE>, <PIPE_MTE1>, <PIPE_MTE3>] flag = %89
            %101 = llvm.add %99, %8 : i32
            memref.store %101, %alloca_1[] : memref<i32>
            %102 = llvm.add %83, %22 : i64
            memref.store %102, %alloca_0[%27] : memref<1xi64>
          }
          %63 = memref.load %alloca_0[%27] {markDCacheInvalidatePatternVisited = 0 : i32} : memref<1xi64>
          %64 = llvm.urem %63, %2  : i64
          %65 = builtin.unrealized_conversion_cast %64 : i64 to index
          %66 = llvm.trunc %64 : i64 to i1
          %67 = llvm.select %66, %22, %2 : i1, i64
          %68 = affine.apply #map()[%65]
          %69 = builtin.unrealized_conversion_cast %68 : index to i64
          %70 = llvm.icmp "eq" %64, %22 : i64
          %71 = llvm.select %70, %4, %5 : i1, i64
          %72 = hivm.hir.pointer_cast(%71) : memref<2x2x16x8xf32, #hivm.address_space<cbuf>>
          %73 = llvm.select %70, %0, %6 : i1, i64
          %74 = hivm.hir.pointer_cast(%73) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          %75 = affine.apply #map2()[%61]
          %reinterpret_cast_6 = memref.reinterpret_cast %arg4 to offset: [%75], sizes: [32, 16], strides: [128, 1] : memref<?xf32, #hivm.address_space<gm>> to memref<32x16xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
          hivm.hir.wait_flag[<PIPE_MTE1>, <PIPE_MTE2>, %67]
          %cast_7 = memref.cast %reinterpret_cast_6 : memref<32x16xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>> to memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<gm>>
          %cast_8 = memref.cast %72 : memref<2x2x16x8xf32, #hivm.address_space<cbuf>> to memref<?x?x?x?xf32, strided<[?, ?, ?, ?], offset: ?>, #hivm.address_space<cbuf>>
          func.call @nd2nz_float(%cast_7, %cast_8, %11) : (memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<gm>>, memref<?x?x?x?xf32, strided<[?, ?, ?, ?], offset: ?>, #hivm.address_space<cbuf>>, i32) -> ()
          hivm.hir.set_flag[<PIPE_MTE2>, <PIPE_MTE1>, <EVENT_ID0>]
          %76 = memref.load %alloca_1[] {markDCacheInvalidatePatternVisited = 0 : i32} : memref<i32>
          %77 = llvm.icmp "eq" %76, %11 : i32
          hivm.hir.sync_block_wait[<CUBE>, <PIPE_MTE3>, <PIPE_MTE1>] flag = 1
          %cast_9 = memref.cast %74 : memref<4x1x16x8xf32, #hivm.address_space<cbuf>> to memref<?x?x?x?xf32, strided<[?, ?, ?, ?], offset: ?>, #hivm.address_space<cbuf>>
          %cast_10 = memref.cast %72 : memref<2x2x16x8xf32, #hivm.address_space<cbuf>> to memref<?x?x?x?xf32, strided<[?, ?, ?, ?], offset: ?>, #hivm.address_space<cbuf>>
          %cast_11 = memref.cast %42 : memref<1x1x16x16xf32, #hivm.address_space<cc>> to memref<?x?x?x?xf32, strided<[?, ?, ?, ?], offset: ?>, #hivm.address_space<cc>>
          func.call @mma_tile_float_to_float(%cast_9, %cast_10, %77, %25, %26, %25, %cast_11, %21, %0, %21, %67, %21, %21, %21, %17, %0) : (memref<?x?x?x?xf32, strided<[?, ?, ?, ?], offset: ?>, #hivm.address_space<cbuf>>, memref<?x?x?x?xf32, strided<[?, ?, ?, ?], offset: ?>, #hivm.address_space<cbuf>>, i1, index, index, index, memref<?x?x?x?xf32, strided<[?, ?, ?, ?], offset: ?>, #hivm.address_space<cc>>, i64, i64, i64, i64, i64, i64, i64, i8, i64) -> ()
          hivm.hir.sync_block_set[<CUBE>, <PIPE_MTE1>, <PIPE_MTE3>] flag = %69
          %78 = llvm.add %76, %8 : i32
          memref.store %78, %alloca_1[] : memref<i32>
          %79 = llvm.add %63, %2 : i64
          memref.store %79, %alloca_0[%27] : memref<1xi64>
          hivm.hir.set_flag[<PIPE_M>, <PIPE_FIX>, <EVENT_ID0>]
          %80 = hivm.hir.pointer_cast(%3) : memref<8x16xf32, #hivm.address_space<ub>>
          hivm.hir.sync_block_wait[<CUBE>, <PIPE_V>, <PIPE_FIX>] flag = 0
          hivm.hir.wait_flag[<PIPE_M>, <PIPE_FIX>, <EVENT_ID0>]
          hivm.hir.pipe_barrier[<PIPE_FIX>]
          %cast_12 = memref.cast %42 : memref<1x1x16x16xf32, #hivm.address_space<cc>> to memref<?x?x?x?xf32, strided<[?, ?, ?, ?], offset: ?>, #hivm.address_space<cc>>
          %cast_13 = memref.cast %80 : memref<8x16xf32, #hivm.address_space<ub>> to memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<ub>>
          func.call @fixpipe_nz2nd_dual_float_to_float_4d_to_2d_ubuf(%cast_12, %cast_13, %0, %15, %0, %16, %19, %17, %0, %14) : (memref<?x?x?x?xf32, strided<[?, ?, ?, ?], offset: ?>, #hivm.address_space<cc>>, memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<ub>>, i64, f32, i64, i1, i1, i8, i64, i8) -> ()
          hivm.hir.set_flag[<PIPE_FIX>, <PIPE_M>, %45]
          hivm.hir.sync_block_set[<CUBE>, <PIPE_FIX>, <PIPE_V>] flag = 0
          %81 = llvm.add %38, %22 : i64
          memref.store %81, %alloca[%27] : memref<1xi64>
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
    %0 = llvm.mlir.constant(1114112 : i32) : i32
    %1 = llvm.mlir.constant(12 : i32) : i32
    %2 = llvm.mlir.constant(136 : index) : i64
    %3 = llvm.mlir.constant(0 : index) : i64
    %4 = llvm.mlir.constant(0 : i32) : i32
    %5 = llvm.mlir.constant(8 : i32) : i32
    %6 = llvm.mlir.constant(1 : i32) : i32
    scf.for %arg3 = %4 to %5 step %6  : i32 {
      %7 = llvm.sext %arg3 : i32 to i64
      %8 = builtin.unrealized_conversion_cast %7 : i64 to index
      %base_buffer, %offset, %sizes:2, %strides:2 = memref.extract_strided_metadata %arg0 : memref<8x32xf32, #hivm.address_space<ub>> -> memref<f32, #hivm.address_space<ub>>, index, index, index, index, index
      %9 = affine.apply #map3()[%8]
      %reinterpret_cast = memref.reinterpret_cast %base_buffer to offset: [%9], sizes: [32], strides: [1] : memref<f32, #hivm.address_space<ub>> to memref<32xf32, #map4, #hivm.address_space<ub>>
      %10 = builtin.unrealized_conversion_cast %reinterpret_cast : memref<32xf32, #map4, #hivm.address_space<ub>> to !llvm.struct<(ptr<6>, ptr<6>, i64, array<1 x i64>, array<1 x i64>)>
      %11 = llvm.extractvalue %10[1] : !llvm.struct<(ptr<6>, ptr<6>, i64, array<1 x i64>, array<1 x i64>)> 
      %12 = llvm.extractvalue %10[2] : !llvm.struct<(ptr<6>, ptr<6>, i64, array<1 x i64>, array<1 x i64>)> 
      %13 = llvm.getelementptr %11[%12] : (!llvm.ptr<6>, i64) -> !llvm.ptr<6>, f32
      %14 = "hivm_regbaseintrins.intr.hivm.vldsx1.v64f32"(%13, %4, %4, %4) : (!llvm.ptr<6>, i32, i32, i32) -> vector<64xf32>
      %15 = "hivm_regbaseintrins.intr.hivm.pge.b32"(%4, %4) {mask_bit_width = 32 : i32} : (i32, i32) -> vector<256xi1>
      %16 = "hivm_regbaseintrins.intr.hivm.vmuls.s.x"(%14, %arg1, %15) : (vector<64xf32>, f32, vector<256xi1>) -> vector<64xf32>
      %base_buffer_0, %offset_1, %sizes_2:3, %strides_3:3 = memref.extract_strided_metadata %arg2 : memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>> -> memref<f32, #hivm.address_space<ub>>, index, index, index, index, index, index, index
      %17 = affine.apply #map5()[%8]
      %reinterpret_cast_4 = memref.reinterpret_cast %base_buffer_0 to offset: [%17], sizes: [4, 8], strides: [136, 1] : memref<f32, #hivm.address_space<ub>> to memref<4x8xf32, #map6, #hivm.address_space<ub>>
      %18 = builtin.unrealized_conversion_cast %reinterpret_cast_4 : memref<4x8xf32, #map6, #hivm.address_space<ub>> to !llvm.struct<(ptr<6>, ptr<6>, i64, array<2 x i64>, array<2 x i64>)>
      %19 = "hivm_regbaseintrins.intr.hivm.pge.b32"(%1, %4) {mask_bit_width = 32 : i32} : (i32, i32) -> vector<256xi1>
      %20 = llvm.extractvalue %18[1] : !llvm.struct<(ptr<6>, ptr<6>, i64, array<2 x i64>, array<2 x i64>)> 
      %21 = llvm.extractvalue %18[2] : !llvm.struct<(ptr<6>, ptr<6>, i64, array<2 x i64>, array<2 x i64>)> 
      %22 = llvm.getelementptr %20[%21] : (!llvm.ptr<6>, i64) -> !llvm.ptr<6>, f32
      %23 = llvm.mul %3, %2 : i64
      %24 = llvm.add %23, %3 : i64
      %25 = llvm.getelementptr %22[%24] : (!llvm.ptr<6>, i64) -> !llvm.ptr<6>, f32
      "hivm_regbaseintrins.intr.hivm.vsstb.v64f32"(%16, %25, %0, %4, %19) : (vector<64xf32>, !llvm.ptr<6>, i32, i32, vector<256xi1>) -> ()
    }
    return
  }
  func.func @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_0(%arg0: memref<8x32xf32, #hivm.address_space<ub>>) attributes {hfusion.has_fill, hivm.func_core_type = #hivm.func_core_type<AIV>, hivm.vector_function, no_inline} {
    %0 = llvm.mlir.constant(2 : i32) : i32
    %1 = llvm.mlir.constant(12 : i32) : i32
    %2 = llvm.mlir.constant(1 : i32) : i32
    %3 = llvm.mlir.constant(8 : i32) : i32
    %4 = llvm.mlir.constant(0 : i32) : i32
    %5 = llvm.mlir.constant(0.000000e+00 : f32) : f32
    %6 = "hivm_regbaseintrins.intr.hivm.pge.b32"(%4, %4) {mask_bit_width = 32 : i32} : (i32, i32) -> vector<256xi1>
    %7 = "hivm_regbaseintrins.intr.hivm.vdups.z"(%5, %6, %2) : (f32, vector<256xi1>, i32) -> vector<64xf32>
    scf.for %arg1 = %4 to %3 step %2  : i32 {
      %8 = llvm.sext %arg1 : i32 to i64
      %9 = builtin.unrealized_conversion_cast %8 : i64 to index
      %10 = "hivm_regbaseintrins.intr.hivm.pge.b32"(%1, %4) {mask_bit_width = 32 : i32, mask_op_idx = 0 : i32} : (i32, i32) -> vector<256xi1>
      %base_buffer, %offset, %sizes:2, %strides:2 = memref.extract_strided_metadata %arg0 : memref<8x32xf32, #hivm.address_space<ub>> -> memref<f32, #hivm.address_space<ub>>, index, index, index, index, index
      %11 = affine.apply #map3()[%9]
      %reinterpret_cast = memref.reinterpret_cast %base_buffer to offset: [%11], sizes: [32], strides: [1] : memref<f32, #hivm.address_space<ub>> to memref<32xf32, #map4, #hivm.address_space<ub>>
      %12 = builtin.unrealized_conversion_cast %reinterpret_cast : memref<32xf32, #map4, #hivm.address_space<ub>> to !llvm.struct<(ptr<6>, ptr<6>, i64, array<1 x i64>, array<1 x i64>)>
      %13 = llvm.extractvalue %12[1] : !llvm.struct<(ptr<6>, ptr<6>, i64, array<1 x i64>, array<1 x i64>)> 
      %14 = llvm.extractvalue %12[2] : !llvm.struct<(ptr<6>, ptr<6>, i64, array<1 x i64>, array<1 x i64>)> 
      %15 = llvm.getelementptr %13[%14] : (!llvm.ptr<6>, i64) -> !llvm.ptr<6>, f32
      "hivm_regbaseintrins.intr.hivm.vstsx1.v64f32"(%7, %15, %4, %0, %4, %10) : (vector<64xf32>, !llvm.ptr<6>, i32, i32, i32, vector<256xi1>) -> ()
    }
    return
  }
  func.func @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_1(%arg0: memref<8x16xf32, #hivm.address_space<ub>>, %arg1: memref<8xf32, #hivm.address_space<ub>>) attributes {hivm.func_core_type = #hivm.func_core_type<AIV>, hivm.vector_function, no_inline} {
    %0 = llvm.mlir.undef : !llvm.ptr<6>
    %1 = llvm.mlir.constant(4 : i32) : i32
    %2 = llvm.mlir.constant(6 : i32) : i32
    %3 = llvm.mlir.constant(1 : i32) : i32
    %4 = llvm.mlir.constant(8 : i32) : i32
    %5 = llvm.mlir.constant(0 : i32) : i32
    %6 = llvm.mlir.constant(0.000000e+00 : f32) : f32
    %7 = "hivm_regbaseintrins.intr.hivm.pge.b32"(%5, %5) {mask_bit_width = 32 : i32} : (i32, i32) -> vector<256xi1>
    %8 = "hivm_regbaseintrins.intr.hivm.vdups.z"(%6, %7, %3) : (f32, vector<256xi1>, i32) -> vector<64xf32>
    %9 = "hivm_regbaseintrins.intr.hivm.init.vector.align.data"() : () -> vector<32xi8>
    %10:2 = scf.for %arg2 = %5 to %4 step %3 iter_args(%arg3 = %9, %arg4 = %0) -> (vector<32xi8>, !llvm.ptr<6>)  : i32 {
      %11 = llvm.sext %arg2 : i32 to i64
      %12 = builtin.unrealized_conversion_cast %11 : i64 to index
      %13 = "hivm_regbaseintrins.intr.hivm.pge.b32"(%2, %5) {mask_bit_width = 32 : i32} : (i32, i32) -> vector<256xi1>
      %base_buffer, %offset, %sizes:2, %strides:2 = memref.extract_strided_metadata %arg0 : memref<8x16xf32, #hivm.address_space<ub>> -> memref<f32, #hivm.address_space<ub>>, index, index, index, index, index
      %14 = affine.apply #map7()[%12]
      %reinterpret_cast = memref.reinterpret_cast %base_buffer to offset: [%14], sizes: [16], strides: [1] : memref<f32, #hivm.address_space<ub>> to memref<16xf32, #map4, #hivm.address_space<ub>>
      %15 = builtin.unrealized_conversion_cast %reinterpret_cast : memref<16xf32, #map4, #hivm.address_space<ub>> to !llvm.struct<(ptr<6>, ptr<6>, i64, array<1 x i64>, array<1 x i64>)>
      %16 = llvm.extractvalue %15[1] : !llvm.struct<(ptr<6>, ptr<6>, i64, array<1 x i64>, array<1 x i64>)> 
      %17 = llvm.extractvalue %15[2] : !llvm.struct<(ptr<6>, ptr<6>, i64, array<1 x i64>, array<1 x i64>)> 
      %18 = llvm.getelementptr %16[%17] : (!llvm.ptr<6>, i64) -> !llvm.ptr<6>, f32
      %19 = "hivm_regbaseintrins.intr.hivm.vldsx1.v64f32"(%18, %5, %5, %5) : (!llvm.ptr<6>, i32, i32, i32) -> vector<64xf32>
      %20 = "hivm_regbaseintrins.intr.hivm.vsel"(%19, %8, %13) : (vector<64xf32>, vector<64xf32>, vector<256xi1>) -> vector<64xf32>
      %base_buffer_0, %offset_1, %sizes_2, %strides_3 = memref.extract_strided_metadata %arg1 : memref<8xf32, #hivm.address_space<ub>> -> memref<f32, #hivm.address_space<ub>>, index, index, index
      %reinterpret_cast_4 = memref.reinterpret_cast %base_buffer_0 to offset: [%12], sizes: [], strides: [] : memref<f32, #hivm.address_space<ub>> to memref<f32, strided<[], offset: ?>, #hivm.address_space<ub>>
      %21 = builtin.unrealized_conversion_cast %reinterpret_cast_4 : memref<f32, strided<[], offset: ?>, #hivm.address_space<ub>> to !llvm.struct<(ptr<6>, ptr<6>, i64)>
      %22 = "hivm_regbaseintrins.intr.hivm.pge.b32"(%5, %5) {mask_bit_width = 32 : i32} : (i32, i32) -> vector<256xi1>
      %23 = "hivm_regbaseintrins.intr.hivm.vcadd.s.x"(%20, %22) : (vector<64xf32>, vector<256xi1>) -> vector<64xf32>
      %24 = "hivm_regbaseintrins.intr.hivm.pge.b32"(%3, %5) {mask_bit_width = 32 : i32} : (i32, i32) -> vector<256xi1>
      %25 = llvm.extractvalue %21[1] : !llvm.struct<(ptr<6>, ptr<6>, i64)> 
      %26 = llvm.extractvalue %21[2] : !llvm.struct<(ptr<6>, ptr<6>, i64)> 
      %27 = llvm.getelementptr %25[%26] : (!llvm.ptr<6>, i64) -> !llvm.ptr<6>, f32
      %28 = "hivm_regbaseintrins.intr.hivm.vstus.post.f32"(%23, %27, %1, %arg3) {hivm.is_continuous} : (vector<64xf32>, !llvm.ptr<6>, i32, vector<32xi8>) -> !llvm.struct<(vector<32xi8>, ptr<6>)>
      %29 = llvm.extractvalue %28[0] : !llvm.struct<(vector<32xi8>, ptr<6>)> 
      %30 = llvm.extractvalue %28[1] : !llvm.struct<(vector<32xi8>, ptr<6>)> 
      scf.yield %29, %30 : vector<32xi8>, !llvm.ptr<6>
    }
    "hivm_regbaseintrins.intr.hivm.vstas"(%10#0, %10#1, %5, %5) : (vector<32xi8>, !llvm.ptr<6>, i32, i32) -> ()
    return
  }
  func.func @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_2(%arg0: memref<8xf32, #hivm.address_space<ub>>, %arg1: memref<8xf32, #hivm.address_space<ub>>, %arg2: memref<8xf32, #hivm.address_space<ub>>) attributes {hivm.func_core_type = #hivm.func_core_type<AIV>, hivm.vector_function, no_inline} {
    %0 = llvm.mlir.constant(2 : i32) : i32
    %1 = llvm.mlir.constant(0 : i32) : i32
    %2 = llvm.mlir.constant(5 : i32) : i32
    %3 = builtin.unrealized_conversion_cast %arg2 : memref<8xf32, #hivm.address_space<ub>> to !llvm.struct<(ptr<6>, ptr<6>, i64, array<1 x i64>, array<1 x i64>)>
    %4 = builtin.unrealized_conversion_cast %arg1 : memref<8xf32, #hivm.address_space<ub>> to !llvm.struct<(ptr<6>, ptr<6>, i64, array<1 x i64>, array<1 x i64>)>
    %5 = builtin.unrealized_conversion_cast %arg0 : memref<8xf32, #hivm.address_space<ub>> to !llvm.struct<(ptr<6>, ptr<6>, i64, array<1 x i64>, array<1 x i64>)>
    %6 = "hivm_regbaseintrins.intr.hivm.pge.b32"(%2, %1) {mask_bit_width = 32 : i32, mask_op_idx = 0 : i32} : (i32, i32) -> vector<256xi1>
    %7 = llvm.extractvalue %5[1] : !llvm.struct<(ptr<6>, ptr<6>, i64, array<1 x i64>, array<1 x i64>)> 
    %8 = "hivm_regbaseintrins.intr.hivm.vldsx1.v64f32"(%7, %1, %1, %1) : (!llvm.ptr<6>, i32, i32, i32) -> vector<64xf32>
    %9 = llvm.extractvalue %4[1] : !llvm.struct<(ptr<6>, ptr<6>, i64, array<1 x i64>, array<1 x i64>)> 
    %10 = "hivm_regbaseintrins.intr.hivm.vldsx1.v64f32"(%9, %1, %1, %1) : (!llvm.ptr<6>, i32, i32, i32) -> vector<64xf32>
    %11 = "hivm_regbaseintrins.intr.hivm.vadd.s.x"(%8, %10, %6) : (vector<64xf32>, vector<64xf32>, vector<256xi1>) -> vector<64xf32>
    %12 = llvm.extractvalue %3[1] : !llvm.struct<(ptr<6>, ptr<6>, i64, array<1 x i64>, array<1 x i64>)> 
    "hivm_regbaseintrins.intr.hivm.vstsx1.v64f32"(%11, %12, %1, %0, %1, %6) : (vector<64xf32>, !llvm.ptr<6>, i32, i32, i32, vector<256xi1>) -> ()
    return
  }
  func.func @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_3(%arg0: memref<8xf32, #hivm.address_space<ub>>) attributes {hfusion.has_fill, hivm.func_core_type = #hivm.func_core_type<AIV>, hivm.vector_function, no_inline} {
    %0 = llvm.mlir.constant(2 : i32) : i32
    %1 = llvm.mlir.constant(5 : i32) : i32
    %2 = llvm.mlir.constant(1 : i32) : i32
    %3 = llvm.mlir.constant(0 : i32) : i32
    %4 = llvm.mlir.constant(0.000000e+00 : f32) : f32
    %5 = builtin.unrealized_conversion_cast %arg0 : memref<8xf32, #hivm.address_space<ub>> to !llvm.struct<(ptr<6>, ptr<6>, i64, array<1 x i64>, array<1 x i64>)>
    %6 = "hivm_regbaseintrins.intr.hivm.pge.b32"(%3, %3) {mask_bit_width = 32 : i32} : (i32, i32) -> vector<256xi1>
    %7 = "hivm_regbaseintrins.intr.hivm.vdups.z"(%4, %6, %2) : (f32, vector<256xi1>, i32) -> vector<64xf32>
    %8 = "hivm_regbaseintrins.intr.hivm.pge.b32"(%1, %3) {mask_bit_width = 32 : i32, mask_op_idx = 0 : i32} : (i32, i32) -> vector<256xi1>
    %9 = llvm.extractvalue %5[1] : !llvm.struct<(ptr<6>, ptr<6>, i64, array<1 x i64>, array<1 x i64>)> 
    "hivm_regbaseintrins.intr.hivm.vstsx1.v64f32"(%7, %9, %3, %0, %3, %8) : (vector<64xf32>, !llvm.ptr<6>, i32, i32, i32, vector<256xi1>) -> ()
    return
  }
  func.func @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_4(%arg0: memref<8xf32, #hivm.address_space<ub>>, %arg1: memref<8xf32, #hivm.address_space<ub>>, %arg2: memref<8xf32, #hivm.address_space<ub>>) attributes {hivm.func_core_type = #hivm.func_core_type<AIV>, hivm.vector_function, no_inline} {
    %0 = llvm.mlir.constant(2 : i32) : i32
    %1 = llvm.mlir.constant(0 : i32) : i32
    %2 = llvm.mlir.constant(5 : i32) : i32
    %3 = builtin.unrealized_conversion_cast %arg2 : memref<8xf32, #hivm.address_space<ub>> to !llvm.struct<(ptr<6>, ptr<6>, i64, array<1 x i64>, array<1 x i64>)>
    %4 = builtin.unrealized_conversion_cast %arg1 : memref<8xf32, #hivm.address_space<ub>> to !llvm.struct<(ptr<6>, ptr<6>, i64, array<1 x i64>, array<1 x i64>)>
    %5 = builtin.unrealized_conversion_cast %arg0 : memref<8xf32, #hivm.address_space<ub>> to !llvm.struct<(ptr<6>, ptr<6>, i64, array<1 x i64>, array<1 x i64>)>
    %6 = "hivm_regbaseintrins.intr.hivm.pge.b32"(%2, %1) {mask_bit_width = 32 : i32, mask_op_idx = 0 : i32} : (i32, i32) -> vector<256xi1>
    %7 = llvm.extractvalue %5[1] : !llvm.struct<(ptr<6>, ptr<6>, i64, array<1 x i64>, array<1 x i64>)> 
    %8 = "hivm_regbaseintrins.intr.hivm.vldsx1.v64f32"(%7, %1, %1, %1) : (!llvm.ptr<6>, i32, i32, i32) -> vector<64xf32>
    %9 = llvm.extractvalue %4[1] : !llvm.struct<(ptr<6>, ptr<6>, i64, array<1 x i64>, array<1 x i64>)> 
    %10 = "hivm_regbaseintrins.intr.hivm.vldsx1.v64f32"(%9, %1, %1, %1) : (!llvm.ptr<6>, i32, i32, i32) -> vector<64xf32>
    %11 = "hivm_regbaseintrins.intr.hivm.vadd.s.x"(%8, %10, %6) : (vector<64xf32>, vector<64xf32>, vector<256xi1>) -> vector<64xf32>
    %12 = llvm.extractvalue %3[1] : !llvm.struct<(ptr<6>, ptr<6>, i64, array<1 x i64>, array<1 x i64>)> 
    "hivm_regbaseintrins.intr.hivm.vstsx1.v64f32"(%11, %12, %1, %0, %1, %6) : (vector<64xf32>, !llvm.ptr<6>, i32, i32, i32, vector<256xi1>) -> ()
    return
  }
  func.func @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_5(%arg0: memref<8xf32, #hivm.address_space<ub>>) attributes {hfusion.has_fill, hivm.func_core_type = #hivm.func_core_type<AIV>, hivm.vector_function, no_inline} {
    %0 = llvm.mlir.constant(2 : i32) : i32
    %1 = llvm.mlir.constant(5 : i32) : i32
    %2 = llvm.mlir.constant(1 : i32) : i32
    %3 = llvm.mlir.constant(0 : i32) : i32
    %4 = llvm.mlir.constant(0.000000e+00 : f32) : f32
    %5 = builtin.unrealized_conversion_cast %arg0 : memref<8xf32, #hivm.address_space<ub>> to !llvm.struct<(ptr<6>, ptr<6>, i64, array<1 x i64>, array<1 x i64>)>
    %6 = "hivm_regbaseintrins.intr.hivm.pge.b32"(%3, %3) {mask_bit_width = 32 : i32} : (i32, i32) -> vector<256xi1>
    %7 = "hivm_regbaseintrins.intr.hivm.vdups.z"(%4, %6, %2) : (f32, vector<256xi1>, i32) -> vector<64xf32>
    %8 = "hivm_regbaseintrins.intr.hivm.pge.b32"(%1, %3) {mask_bit_width = 32 : i32, mask_op_idx = 0 : i32} : (i32, i32) -> vector<256xi1>
    %9 = llvm.extractvalue %5[1] : !llvm.struct<(ptr<6>, ptr<6>, i64, array<1 x i64>, array<1 x i64>)> 
    "hivm_regbaseintrins.intr.hivm.vstsx1.v64f32"(%7, %9, %3, %0, %3, %8) : (vector<64xf32>, !llvm.ptr<6>, i32, i32, i32, vector<256xi1>) -> ()
    return
  }
  func.func private @nd2nz_float(memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<gm>>, memref<?x?x?x?xf32, strided<[?, ?, ?, ?], offset: ?>, #hivm.address_space<cbuf>>, i32) attributes {hacc.always_inline, hivm.func_core_type = #hivm.func_core_type<AIC>, llvm.emit_c_interface}
  func.func private @mma_tile_float_to_float(memref<?x?x?x?xf32, strided<[?, ?, ?, ?], offset: ?>, #hivm.address_space<cbuf>>, memref<?x?x?x?xf32, strided<[?, ?, ?, ?], offset: ?>, #hivm.address_space<cbuf>>, i1, index, index, index, memref<?x?x?x?xf32, strided<[?, ?, ?, ?], offset: ?>, #hivm.address_space<cc>>, i64, i64, i64, i64, i64, i64, i64, i8, i64) attributes {hacc.always_inline, hivm.func_core_type = #hivm.func_core_type<AIC>, llvm.emit_c_interface}
  func.func private @fixpipe_nz2nd_dual_float_to_float_4d_to_2d_ubuf(memref<?x?x?x?xf32, strided<[?, ?, ?, ?], offset: ?>, #hivm.address_space<cc>>, memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<ub>>, i64, f32, i64, i1, i1, i8, i64, i8) attributes {hacc.always_inline, hivm.func_core_type = #hivm.func_core_type<AIC>, llvm.emit_c_interface}
  func.func private @copy_ubuf_to_ubuf_1d_float(memref<?xf32, strided<[?], offset: ?>, #hivm.address_space<ub>>, memref<?xf32, strided<[?], offset: ?>, #hivm.address_space<ub>>) attributes {hacc.function_kind = #hacc.function_kind<DEVICE>, hacc.noinline, hivm.func_core_type = #hivm.func_core_type<AIV>, hivm_regbaseintrins.target = #hivm_regbaseintrins.target<"dav-c310">, llvm.emit_c_interface}
  func.func private @load_gm_to_ubuf_2d_float(memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<gm>>, memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<ub>>, i32, f32, index, i32) attributes {hacc.function_kind = #hacc.function_kind<DEVICE>, hacc.noinline, hivm.func_core_type = #hivm.func_core_type<AIV>, hivm_regbaseintrins.target = #hivm_regbaseintrins.target<"dav-c310">, llvm.emit_c_interface}
  func.func private @copy_ubuf_to_cbuf_2d_float(memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<ub>>, memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<cbuf>>) attributes {hacc.function_kind = #hacc.function_kind<DEVICE>, hacc.noinline, hivm.func_core_type = #hivm.func_core_type<AIV>, hivm_regbaseintrins.target = #hivm_regbaseintrins.target<"dav-c310">, llvm.emit_c_interface}
  func.func private @copy_ubuf_to_ubuf_2d_float(memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<ub>>, memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<ub>>) attributes {hacc.function_kind = #hacc.function_kind<DEVICE>, hacc.noinline, hivm.func_core_type = #hivm.func_core_type<AIV>, hivm_regbaseintrins.target = #hivm_regbaseintrins.target<"dav-c310">, llvm.emit_c_interface}
  func.func private @load_gm_to_ubuf_1d_float(memref<?xf32, strided<[?], offset: ?>, #hivm.address_space<gm>>, memref<?xf32, strided<[?], offset: ?>, #hivm.address_space<ub>>, i32, f32, index, i32) attributes {hacc.function_kind = #hacc.function_kind<DEVICE>, hacc.noinline, hivm.func_core_type = #hivm.func_core_type<AIV>, hivm_regbaseintrins.target = #hivm_regbaseintrins.target<"dav-c310">, llvm.emit_c_interface}
  func.func private @stride_store_1d_float_int64_t(memref<?xf32, strided<[?], offset: ?>, #hivm.address_space<gm>>, memref<?xf32, strided<[?], offset: ?>, #hivm.address_space<ub>>, i64, i64, i64) attributes {hacc.function_kind = #hacc.function_kind<DEVICE>, hacc.noinline, hivm.func_core_type = #hivm.func_core_type<AIV>, hivm_regbaseintrins.target = #hivm_regbaseintrins.target<"dav-c310">, llvm.emit_c_interface}
  func.func @n6_pd1972_combination_kernel_mix_aiv(%arg0: memref<?xi8, #hivm.address_space<gm>> {hacc.arg_type = #hacc.arg_type<sync_block_lock>}, %arg1: memref<?xi8, #hivm.address_space<gm>> {hacc.arg_type = #hacc.arg_type<workspace>}, %arg2: memref<?xf32, #hivm.address_space<gm>> {tt.tensor_kind = 0 : i32}, %arg3: memref<?xf32, #hivm.address_space<gm>> {tt.tensor_kind = 0 : i32}, %arg4: memref<?xf32, #hivm.address_space<gm>> {tt.tensor_kind = 0 : i32}, %arg5: memref<?xf32, #hivm.address_space<gm>> {tt.tensor_kind = 0 : i32}, %arg6: memref<?xf32, #hivm.address_space<gm>> {tt.tensor_kind = 1 : i32}, %arg7: i32, %arg8: i32, %arg9: i32, %arg10: i32, %arg11: i32) attributes {DirectlyUsedGMArgIdxList = [6], SyncBlockLockArgIdx = 0 : i64, WorkspaceArgIdx = 1 : i64, func_dyn_memref_args = dense<[true, true, true, true, true, true, true, false, false, false, false, false]> : vector<12xi1>, hacc.entry, hacc.function_kind = #hacc.function_kind<DEVICE>, hivm.func_core_type = #hivm.func_core_type<AIV>, hivm.part_of_mix, hivm.vf_mode = #hivm.vf_mode<MIX>, hivm_regbaseintrins.target = #hivm_regbaseintrins.target<"dav-c310">, mix_mode = "mix", parallel_mode = "mix_simd_simt"} {
    %0 = llvm.mlir.constant(0 : i64) : i64
    %1 = llvm.mlir.constant(5376 : i64) : i64
    %2 = llvm.mlir.constant(4320 : i64) : i64
    %3 = llvm.mlir.constant(2 : i32) : i32
    %4 = llvm.mlir.constant(1 : i64) : i64
    %5 = llvm.mlir.constant(4 : i64) : i64
    %6 = llvm.mlir.constant(28 : i32) : i32
    %7 = llvm.mlir.constant(1 : i32) : i32
    %8 = llvm.mlir.constant(4 : i32) : i32
    %9 = llvm.mlir.constant(8 : i32) : i32
    %10 = llvm.mlir.constant(0 : i32) : i32
    %11 = llvm.mlir.constant(16 : i64) : i64
    %12 = llvm.mlir.constant(32 : i32) : i32
    %13 = llvm.mlir.constant(0.000000e+00 : f32) : f32
    %14 = llvm.mlir.constant(128 : index) : i64
    %15 = llvm.mlir.constant(32 : index) : i64
    %16 = llvm.mlir.constant(16 : index) : i64
    %17 = llvm.mlir.constant(3 : i64) : i64
    %18 = llvm.mlir.constant(16 : i32) : i32
    %19 = llvm.mlir.constant(8 : i64) : i64
    %20 = llvm.mlir.constant(8 : index) : i64
    %21 = llvm.mlir.constant(4288 : i64) : i64
    %22 = llvm.mlir.constant(4096 : i64) : i64
    %23 = llvm.mlir.constant(32 : i64) : i64
    %24 = llvm.mlir.constant(4352 : i64) : i64
    %25 = llvm.mlir.constant(1056 : i64) : i64
    %26 = llvm.mlir.constant(3232 : i64) : i64
    %27 = llvm.mlir.constant(3744 : i64) : i64
    %28 = llvm.mlir.constant(4256 : i64) : i64
    %29 = llvm.mlir.constant(2 : i64) : i64
    %30 = llvm.mlir.constant(0 : index) : i64
    %31 = builtin.unrealized_conversion_cast %30 : i64 to index
    %alloca = memref.alloca() : memref<1xi64>
    memref.store %0, %alloca[%31] : memref<1xi64>
    %32 = hivm.hir.pointer_cast(%2) : memref<8xf32, #hivm.address_space<ub>>
    %33 = builtin.unrealized_conversion_cast %32 : memref<8xf32, #hivm.address_space<ub>> to !llvm.struct<(ptr<6>, ptr<6>, i64, array<1 x i64>, array<1 x i64>)>
    %34 = hivm.hir.pointer_cast(%1) : memref<8xf32, #hivm.address_space<ub>>
    %35 = builtin.unrealized_conversion_cast %34 : memref<8xf32, #hivm.address_space<ub>> to !llvm.struct<(ptr<6>, ptr<6>, i64, array<1 x i64>, array<1 x i64>)>
    %alloca_0 = memref.alloca() : memref<1xi64>
    memref.store %0, %alloca_0[%31] : memref<1xi64>
    %36 = llvm.mul %arg9, %arg10 : i32
    %37 = llvm.mul %36, %arg11 : i32
    %38 = hivm.hir.get_block_idx -> i64
    %39 = llvm.trunc %38 : i64 to i32
    %40 = hivm.hir.get_sub_block_idx -> i64
    %41 = builtin.unrealized_conversion_cast %40 : i64 to index
    %42 = affine.apply #map5()[%41]
    %43 = builtin.unrealized_conversion_cast %42 : index to i64
    %44 = hivm.hir.pointer_cast(%0) : memref<8xf32, #hivm.address_space<ub>>
    call @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_5(%44) {hivm.vector_function, no_inline} : (memref<8xf32, #hivm.address_space<ub>>) -> ()
    hivm.hir.sync_block_set[<VECTOR>, <PIPE_V>, <PIPE_FIX>] flag = 0
    hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID3>]
    hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID4>]
    %reinterpret_cast = memref.reinterpret_cast %arg3 to offset: [0], sizes: [1], strides: [1] : memref<?xf32, #hivm.address_space<gm>> to memref<1xf32, strided<[1]>, #hivm.address_space<gm>>
    %45 = memref.load %reinterpret_cast[%31] {markDCacheInvalidatePatternVisited = 0 : i32} : memref<1xf32, strided<[1]>, #hivm.address_space<gm>>
    scf.for %arg12 = %39 to %37 step %6  : i32 {
      %46 = memref.load %alloca[%31] {markDCacheInvalidatePatternVisited = 0 : i32} : memref<1xi64>
      %47 = llvm.urem %46, %29  : i64
      %48 = llvm.icmp "eq" %47, %4 : i64
      %49 = llvm.select %48, %35, %33 : i1, !llvm.struct<(ptr<6>, ptr<6>, i64, array<1 x i64>, array<1 x i64>)>
      %50 = builtin.unrealized_conversion_cast %49 : !llvm.struct<(ptr<6>, ptr<6>, i64, array<1 x i64>, array<1 x i64>)> to memref<8xf32, #hivm.address_space<ub>>
      %51 = llvm.trunc %47 : i64 to i1
      %52 = llvm.select %51, %17, %5 : i1, i64
      hivm.hir.set_ctrl false at ctrl[60]
      hivm.hir.set_ctrl true at ctrl[48]
      %53 = llvm.srem %arg12, %arg9  : i32
      %54 = llvm.icmp "slt" %53, %arg8 : i32
      scf.if %54 {
        %56 = llvm.mul %53, %18 : i32
        %57 = llvm.sext %56 : i32 to i64
        %58 = builtin.unrealized_conversion_cast %57 : i64 to index
        %59 = affine.apply #map8()[%58]
        %60 = builtin.unrealized_conversion_cast %59 : index to i64
        %61 = affine.apply #map9()[%58]
        %62 = builtin.unrealized_conversion_cast %61 : index to i64
        %63 = hivm.hir.pointer_cast(%21) : memref<8xf32, #hivm.address_space<ub>>
        %cast = memref.cast %44 : memref<8xf32, #hivm.address_space<ub>> to memref<?xf32, strided<[?], offset: ?>, #hivm.address_space<ub>>
        %cast_1 = memref.cast %63 : memref<8xf32, #hivm.address_space<ub>> to memref<?xf32, strided<[?], offset: ?>, #hivm.address_space<ub>>
        func.call @copy_ubuf_to_ubuf_1d_float(%cast, %cast_1) : (memref<?xf32, strided<[?], offset: ?>, #hivm.address_space<ub>>, memref<?xf32, strided<[?], offset: ?>, #hivm.address_space<ub>>) -> ()
        hivm.hir.set_flag[<PIPE_MTE3>, <PIPE_V>, <EVENT_ID0>]
        hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID1>]
        hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID2>]
        %64 = scf.for %arg13 = %10 to %9 step %7 iter_args(%arg14 = %63) -> (memref<8xf32, #hivm.address_space<ub>>)  : i32 {
          %85 = memref.load %alloca_0[%31] {markDCacheInvalidatePatternVisited = 0 : i32} : memref<1xi64>
          %86 = llvm.urem %85, %29  : i64
          %87 = builtin.unrealized_conversion_cast %86 : i64 to index
          %88 = llvm.trunc %86 : i64 to i1
          %89 = llvm.select %88, %4, %29 : i1, i64
          %90 = affine.apply #map10()[%87]
          %91 = builtin.unrealized_conversion_cast %90 : index to i64
          %92 = llvm.icmp "eq" %86, %4 : i64
          %93 = llvm.select %92, %24, %23 : i1, i64
          %94 = hivm.hir.pointer_cast(%93) : memref<8x32xf32, #hivm.address_space<ub>>
          %95 = llvm.select %92, %22, %0 : i1, i64
          %96 = hivm.hir.pointer_cast(%95) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          %97 = affine.apply #map11()[%58]
          %98 = llvm.intr.smax(%57, %14)  : (i64, i64) -> i64
          %99 = llvm.intr.smin(%62, %98)  : (i64, i64) -> i64
          %100 = builtin.unrealized_conversion_cast %99 : i64 to index
          %101 = affine.apply #map12()[%100, %58]
          %102 = builtin.unrealized_conversion_cast %101 : index to i64
          %103 = llvm.intr.smin(%102, %16)  : (i64, i64) -> i64
          %104 = llvm.intr.smax(%103, %30)  : (i64, i64) -> i64
          %105 = builtin.unrealized_conversion_cast %104 : i64 to index
          %106 = llvm.icmp "slt" %104, %16 : i64
          %107 = llvm.intr.smin(%43, %104)  : (i64, i64) -> i64
          %108 = builtin.unrealized_conversion_cast %107 : i64 to index
          %109 = affine.apply #map12()[%105, %108]
          %110 = builtin.unrealized_conversion_cast %109 : index to i64
          %111 = llvm.intr.smin(%110, %20)  : (i64, i64) -> i64
          %112 = builtin.unrealized_conversion_cast %111 : i64 to index
          %base_buffer_13, %offset_14, %sizes_15, %strides_16 = memref.extract_strided_metadata %arg2 : memref<?xf32, #hivm.address_space<gm>> -> memref<f32, #hivm.address_space<gm>>, index, index, index
          %113 = affine.apply #map13()[%97, %41]
          %reinterpret_cast_17 = memref.reinterpret_cast %base_buffer_13 to offset: [%113], sizes: [%112, 32], strides: [128, 1] : memref<f32, #hivm.address_space<gm>> to memref<?x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
          %base_buffer_18, %offset_19, %sizes_20:2, %strides_21:2 = memref.extract_strided_metadata %94 : memref<8x32xf32, #hivm.address_space<ub>> -> memref<f32, #hivm.address_space<ub>>, index, index, index, index, index
          %reinterpret_cast_22 = memref.reinterpret_cast %base_buffer_18 to offset: [0], sizes: [%112, 32], strides: [32, 1] : memref<f32, #hivm.address_space<ub>> to memref<?x32xf32, strided<[32, 1]>, #hivm.address_space<ub>>
          scf.if %106 {
            func.call @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_0(%94) {hivm.vector_function, no_inline} : (memref<8x32xf32, #hivm.address_space<ub>>) -> ()
            hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID0>]
            hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID0>]
          } {hivm.unlikely_condition}
          hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, %89]
          %cast_23 = memref.cast %reinterpret_cast_17 : memref<?x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>> to memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<gm>>
          %cast_24 = memref.cast %reinterpret_cast_22 : memref<?x32xf32, strided<[32, 1]>, #hivm.address_space<ub>> to memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<ub>>
          func.call @load_gm_to_ubuf_2d_float(%cast_23, %cast_24, %3, %13, %31, %10) : (memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<gm>>, memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<ub>>, i32, f32, index, i32) -> ()
          hivm.hir.set_flag[<PIPE_MTE2>, <PIPE_V>, <EVENT_ID0>]
          %114 = hivm.hir.pointer_cast(%25) : memref<4x17x8x1xf32, #hivm.address_space<ub>>
          %base_buffer_25, %offset_26, %sizes_27:4, %strides_28:4 = memref.extract_strided_metadata %114 : memref<4x17x8x1xf32, #hivm.address_space<ub>> -> memref<f32, #hivm.address_space<ub>>, index, index, index, index, index, index, index, index, index
          %reinterpret_cast_29 = memref.reinterpret_cast %base_buffer_25 to offset: [0], sizes: [4, 8, 8], strides: [136, 8, 1] : memref<f32, #hivm.address_space<ub>> to memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>>
          hivm.hir.wait_flag[<PIPE_MTE3>, <PIPE_V>, <EVENT_ID0>]
          hivm.hir.wait_flag[<PIPE_MTE2>, <PIPE_V>, <EVENT_ID0>]
          func.call @n6_pd1972_combination_kernel_mix_aiv_fused_0_outlined_vf_0(%94, %45, %reinterpret_cast_29) {hivm.vector_function, no_inline} : (memref<8x32xf32, #hivm.address_space<ub>>, f32, memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>>) -> ()
          hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE3>, <EVENT_ID0>]
          hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, %89]
          %base_buffer_30, %offset_31, %sizes_32:4, %strides_33:4 = memref.extract_strided_metadata %114 : memref<4x17x8x1xf32, #hivm.address_space<ub>> -> memref<f32, #hivm.address_space<ub>>, index, index, index, index, index, index, index, index, index
          %reinterpret_cast_34 = memref.reinterpret_cast %base_buffer_30 to offset: [0], sizes: [4, 64], strides: [136, 1] : memref<f32, #hivm.address_space<ub>> to memref<4x64xf32, strided<[136, 1]>, #hivm.address_space<ub>>
          %base_buffer_35, %offset_36, %sizes_37:4, %strides_38:4 = memref.extract_strided_metadata %96 : memref<4x1x16x8xf32, #hivm.address_space<cbuf>> -> memref<f32, #hivm.address_space<cbuf>>, index, index, index, index, index, index, index, index, index
          %115 = affine.apply #map14()[%41]
          %reinterpret_cast_39 = memref.reinterpret_cast %base_buffer_35 to offset: [%115], sizes: [4, 64], strides: [128, 1] : memref<f32, #hivm.address_space<cbuf>> to memref<4x64xf32, strided<[128, 1], offset: ?>, #hivm.address_space<cbuf>>
          hivm.hir.sync_block_wait[<VECTOR>, <PIPE_MTE1>, <PIPE_MTE3>] flag = %91
          hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE3>, <EVENT_ID0>]
          %cast_40 = memref.cast %reinterpret_cast_34 : memref<4x64xf32, strided<[136, 1]>, #hivm.address_space<ub>> to memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<ub>>
          %cast_41 = memref.cast %reinterpret_cast_39 : memref<4x64xf32, strided<[128, 1], offset: ?>, #hivm.address_space<cbuf>> to memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<cbuf>>
          func.call @copy_ubuf_to_cbuf_2d_float(%cast_40, %cast_41) : (memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<ub>>, memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<cbuf>>) -> ()
          hivm.hir.set_flag[<PIPE_MTE3>, <PIPE_V>, <EVENT_ID0>]
          hivm.hir.sync_block_set[<VECTOR>, <PIPE_MTE3>, <PIPE_MTE1>] flag = 1
          %116 = llvm.add %85, %4 : i64
          memref.store %116, %alloca_0[%31] : memref<1xi64>
          %117 = llvm.urem %116, %29  : i64
          %118 = builtin.unrealized_conversion_cast %117 : i64 to index
          %119 = llvm.trunc %117 : i64 to i1
          %120 = llvm.select %119, %4, %29 : i1, i64
          %121 = affine.apply #map10()[%118]
          %122 = builtin.unrealized_conversion_cast %121 : index to i64
          %123 = llvm.icmp "eq" %117, %4 : i64
          %124 = llvm.select %123, %24, %23 : i1, i64
          %125 = hivm.hir.pointer_cast(%124) : memref<8x32xf32, #hivm.address_space<ub>>
          %126 = llvm.select %123, %22, %0 : i1, i64
          %127 = hivm.hir.pointer_cast(%126) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
          %128 = affine.apply #map15()[%58]
          %base_buffer_42, %offset_43, %sizes_44, %strides_45 = memref.extract_strided_metadata %arg2 : memref<?xf32, #hivm.address_space<gm>> -> memref<f32, #hivm.address_space<gm>>, index, index, index
          %129 = affine.apply #map13()[%128, %41]
          %reinterpret_cast_46 = memref.reinterpret_cast %base_buffer_42 to offset: [%129], sizes: [%112, 32], strides: [128, 1] : memref<f32, #hivm.address_space<gm>> to memref<?x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
          %base_buffer_47, %offset_48, %sizes_49:2, %strides_50:2 = memref.extract_strided_metadata %125 : memref<8x32xf32, #hivm.address_space<ub>> -> memref<f32, #hivm.address_space<ub>>, index, index, index, index, index
          %reinterpret_cast_51 = memref.reinterpret_cast %base_buffer_47 to offset: [0], sizes: [%112, 32], strides: [32, 1] : memref<f32, #hivm.address_space<ub>> to memref<?x32xf32, strided<[32, 1]>, #hivm.address_space<ub>>
          scf.if %106 {
            func.call @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_0(%125) {hivm.vector_function, no_inline} : (memref<8x32xf32, #hivm.address_space<ub>>) -> ()
            hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID0>]
            hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID0>]
          } {hivm.unlikely_condition}
          hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, %120]
          %cast_52 = memref.cast %reinterpret_cast_46 : memref<?x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>> to memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<gm>>
          %cast_53 = memref.cast %reinterpret_cast_51 : memref<?x32xf32, strided<[32, 1]>, #hivm.address_space<ub>> to memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<ub>>
          func.call @load_gm_to_ubuf_2d_float(%cast_52, %cast_53, %3, %13, %31, %10) : (memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<gm>>, memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<ub>>, i32, f32, index, i32) -> ()
          hivm.hir.set_flag[<PIPE_MTE2>, <PIPE_V>, <EVENT_ID0>]
          %130 = hivm.hir.pointer_cast(%25) : memref<4x17x8x1xf32, #hivm.address_space<ub>>
          %base_buffer_54, %offset_55, %sizes_56:4, %strides_57:4 = memref.extract_strided_metadata %130 : memref<4x17x8x1xf32, #hivm.address_space<ub>> -> memref<f32, #hivm.address_space<ub>>, index, index, index, index, index, index, index, index, index
          %reinterpret_cast_58 = memref.reinterpret_cast %base_buffer_54 to offset: [0], sizes: [4, 8, 8], strides: [136, 8, 1] : memref<f32, #hivm.address_space<ub>> to memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>>
          hivm.hir.wait_flag[<PIPE_MTE3>, <PIPE_V>, <EVENT_ID0>]
          hivm.hir.wait_flag[<PIPE_MTE2>, <PIPE_V>, <EVENT_ID0>]
          func.call @n6_pd1972_combination_kernel_mix_aiv_fused_0_outlined_vf_0(%125, %45, %reinterpret_cast_58) {hivm.vector_function, no_inline} : (memref<8x32xf32, #hivm.address_space<ub>>, f32, memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>>) -> ()
          hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE3>, <EVENT_ID0>]
          hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, %120]
          %base_buffer_59, %offset_60, %sizes_61:4, %strides_62:4 = memref.extract_strided_metadata %130 : memref<4x17x8x1xf32, #hivm.address_space<ub>> -> memref<f32, #hivm.address_space<ub>>, index, index, index, index, index, index, index, index, index
          %reinterpret_cast_63 = memref.reinterpret_cast %base_buffer_59 to offset: [0], sizes: [4, 64], strides: [136, 1] : memref<f32, #hivm.address_space<ub>> to memref<4x64xf32, strided<[136, 1]>, #hivm.address_space<ub>>
          %base_buffer_64, %offset_65, %sizes_66:4, %strides_67:4 = memref.extract_strided_metadata %127 : memref<4x1x16x8xf32, #hivm.address_space<cbuf>> -> memref<f32, #hivm.address_space<cbuf>>, index, index, index, index, index, index, index, index, index
          %131 = affine.apply #map14()[%41]
          %reinterpret_cast_68 = memref.reinterpret_cast %base_buffer_64 to offset: [%131], sizes: [4, 64], strides: [128, 1] : memref<f32, #hivm.address_space<cbuf>> to memref<4x64xf32, strided<[128, 1], offset: ?>, #hivm.address_space<cbuf>>
          hivm.hir.sync_block_wait[<VECTOR>, <PIPE_MTE1>, <PIPE_MTE3>] flag = %122
          hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE3>, <EVENT_ID0>]
          %cast_69 = memref.cast %reinterpret_cast_63 : memref<4x64xf32, strided<[136, 1]>, #hivm.address_space<ub>> to memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<ub>>
          %cast_70 = memref.cast %reinterpret_cast_68 : memref<4x64xf32, strided<[128, 1], offset: ?>, #hivm.address_space<cbuf>> to memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<cbuf>>
          func.call @copy_ubuf_to_cbuf_2d_float(%cast_69, %cast_70) : (memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<ub>>, memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<cbuf>>) -> ()
          hivm.hir.set_flag[<PIPE_MTE3>, <PIPE_V>, <EVENT_ID0>]
          hivm.hir.sync_block_set[<VECTOR>, <PIPE_MTE3>, <PIPE_MTE1>] flag = 1
          %132 = llvm.add %85, %29 : i64
          memref.store %132, %alloca_0[%31] : memref<1xi64>
          scf.for %arg15 = %3 to %8 step %7  : i32 {
            %141 = memref.load %alloca_0[%31] {markDCacheInvalidatePatternVisited = 0 : i32} : memref<1xi64>
            %142 = llvm.urem %141, %29  : i64
            %143 = builtin.unrealized_conversion_cast %142 : i64 to index
            %144 = llvm.trunc %142 : i64 to i1
            %145 = llvm.select %144, %4, %29 : i1, i64
            %146 = affine.apply #map10()[%143]
            %147 = builtin.unrealized_conversion_cast %146 : index to i64
            %148 = llvm.icmp "eq" %142, %4 : i64
            %149 = llvm.select %148, %24, %23 : i1, i64
            %150 = hivm.hir.pointer_cast(%149) : memref<8x32xf32, #hivm.address_space<ub>>
            %151 = llvm.select %148, %22, %0 : i1, i64
            %152 = hivm.hir.pointer_cast(%151) : memref<4x1x16x8xf32, #hivm.address_space<cbuf>>
            %153 = llvm.mul %arg15, %12 : i32
            %154 = llvm.sext %153 : i32 to i64
            %155 = builtin.unrealized_conversion_cast %154 : i64 to index
            %156 = affine.apply #map1()[%155, %58]
            %base_buffer_73, %offset_74, %sizes_75, %strides_76 = memref.extract_strided_metadata %arg2 : memref<?xf32, #hivm.address_space<gm>> -> memref<f32, #hivm.address_space<gm>>, index, index, index
            %157 = affine.apply #map13()[%156, %41]
            %reinterpret_cast_77 = memref.reinterpret_cast %base_buffer_73 to offset: [%157], sizes: [%112, 32], strides: [128, 1] : memref<f32, #hivm.address_space<gm>> to memref<?x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>
            %base_buffer_78, %offset_79, %sizes_80:2, %strides_81:2 = memref.extract_strided_metadata %150 : memref<8x32xf32, #hivm.address_space<ub>> -> memref<f32, #hivm.address_space<ub>>, index, index, index, index, index
            %reinterpret_cast_82 = memref.reinterpret_cast %base_buffer_78 to offset: [0], sizes: [%112, 32], strides: [32, 1] : memref<f32, #hivm.address_space<ub>> to memref<?x32xf32, strided<[32, 1]>, #hivm.address_space<ub>>
            scf.if %106 {
              func.call @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_0(%150) {hivm.vector_function, no_inline} : (memref<8x32xf32, #hivm.address_space<ub>>) -> ()
              hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID0>]
              hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID0>]
            } {hivm.unlikely_condition}
            hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, %145]
            %cast_83 = memref.cast %reinterpret_cast_77 : memref<?x32xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>> to memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<gm>>
            %cast_84 = memref.cast %reinterpret_cast_82 : memref<?x32xf32, strided<[32, 1]>, #hivm.address_space<ub>> to memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<ub>>
            func.call @load_gm_to_ubuf_2d_float(%cast_83, %cast_84, %3, %13, %31, %10) : (memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<gm>>, memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<ub>>, i32, f32, index, i32) -> ()
            hivm.hir.set_flag[<PIPE_MTE2>, <PIPE_V>, <EVENT_ID0>]
            %158 = hivm.hir.pointer_cast(%25) : memref<4x17x8x1xf32, #hivm.address_space<ub>>
            %base_buffer_85, %offset_86, %sizes_87:4, %strides_88:4 = memref.extract_strided_metadata %158 : memref<4x17x8x1xf32, #hivm.address_space<ub>> -> memref<f32, #hivm.address_space<ub>>, index, index, index, index, index, index, index, index, index
            %reinterpret_cast_89 = memref.reinterpret_cast %base_buffer_85 to offset: [0], sizes: [4, 8, 8], strides: [136, 8, 1] : memref<f32, #hivm.address_space<ub>> to memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>>
            hivm.hir.wait_flag[<PIPE_MTE3>, <PIPE_V>, <EVENT_ID0>]
            hivm.hir.wait_flag[<PIPE_MTE2>, <PIPE_V>, <EVENT_ID0>]
            func.call @n6_pd1972_combination_kernel_mix_aiv_fused_0_outlined_vf_0(%150, %45, %reinterpret_cast_89) {hivm.vector_function, no_inline} : (memref<8x32xf32, #hivm.address_space<ub>>, f32, memref<4x8x8xf32, strided<[136, 8, 1]>, #hivm.address_space<ub>>) -> ()
            hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE3>, <EVENT_ID0>]
            hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, %145]
            %base_buffer_90, %offset_91, %sizes_92:4, %strides_93:4 = memref.extract_strided_metadata %158 : memref<4x17x8x1xf32, #hivm.address_space<ub>> -> memref<f32, #hivm.address_space<ub>>, index, index, index, index, index, index, index, index, index
            %reinterpret_cast_94 = memref.reinterpret_cast %base_buffer_90 to offset: [0], sizes: [4, 64], strides: [136, 1] : memref<f32, #hivm.address_space<ub>> to memref<4x64xf32, strided<[136, 1]>, #hivm.address_space<ub>>
            %base_buffer_95, %offset_96, %sizes_97:4, %strides_98:4 = memref.extract_strided_metadata %152 : memref<4x1x16x8xf32, #hivm.address_space<cbuf>> -> memref<f32, #hivm.address_space<cbuf>>, index, index, index, index, index, index, index, index, index
            %159 = affine.apply #map14()[%41]
            %reinterpret_cast_99 = memref.reinterpret_cast %base_buffer_95 to offset: [%159], sizes: [4, 64], strides: [128, 1] : memref<f32, #hivm.address_space<cbuf>> to memref<4x64xf32, strided<[128, 1], offset: ?>, #hivm.address_space<cbuf>>
            hivm.hir.sync_block_wait[<VECTOR>, <PIPE_MTE1>, <PIPE_MTE3>] flag = %147
            hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE3>, <EVENT_ID0>]
            %cast_100 = memref.cast %reinterpret_cast_94 : memref<4x64xf32, strided<[136, 1]>, #hivm.address_space<ub>> to memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<ub>>
            %cast_101 = memref.cast %reinterpret_cast_99 : memref<4x64xf32, strided<[128, 1], offset: ?>, #hivm.address_space<cbuf>> to memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<cbuf>>
            func.call @copy_ubuf_to_cbuf_2d_float(%cast_100, %cast_101) : (memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<ub>>, memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<cbuf>>) -> ()
            hivm.hir.set_flag[<PIPE_MTE3>, <PIPE_V>, <EVENT_ID0>]
            hivm.hir.sync_block_set[<VECTOR>, <PIPE_MTE3>, <PIPE_MTE1>] flag = 1
            %162 = llvm.add %141, %4 : i64
            memref.store %162, %alloca_0[%31] : memref<1xi64>
          }
          %133 = memref.load %alloca_0[%31] {markDCacheInvalidatePatternVisited = 0 : i32} : memref<1xi64>
          %136 = llvm.add %133, %29 : i64
          memref.store %136, %alloca_0[%31] : memref<1xi64>
          %137 = hivm.hir.pointer_cast(%26) : memref<8x16xf32, #hivm.address_space<ub>>
          %138 = hivm.hir.pointer_cast(%27) : memref<8x16xf32, #hivm.address_space<ub>>
          hivm.hir.sync_block_wait[<VECTOR>, <PIPE_FIX>, <PIPE_V>] flag = 0
          %cast_71 = memref.cast %137 : memref<8x16xf32, #hivm.address_space<ub>> to memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<ub>>
          %cast_72 = memref.cast %138 : memref<8x16xf32, #hivm.address_space<ub>> to memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<ub>>
          func.call @copy_ubuf_to_ubuf_2d_float(%cast_71, %cast_72) : (memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<ub>>, memref<?x?xf32, strided<[?, ?], offset: ?>, #hivm.address_space<ub>>) -> ()
          hivm.hir.sync_block_set[<VECTOR>, <PIPE_V>, <PIPE_FIX>] flag = 0
          %139 = hivm.hir.pointer_cast(%28) : memref<8xf32, #hivm.address_space<ub>>
          func.call @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_1(%138, %139) {hivm.vector_function, no_inline} : (memref<8x16xf32, #hivm.address_space<ub>>, memref<8xf32, #hivm.address_space<ub>>) -> ()
          %140 = hivm.hir.pointer_cast(%21) : memref<8xf32, #hivm.address_space<ub>>
          func.call @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_2(%arg14, %139, %140) {hivm.vector_function, no_inline} : (memref<8xf32, #hivm.address_space<ub>>, memref<8xf32, #hivm.address_space<ub>>, memref<8xf32, #hivm.address_space<ub>>) -> ()
          scf.yield %140 : memref<8xf32, #hivm.address_space<ub>>
        }
        hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID1>]
        hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID2>]
        hivm.hir.wait_flag[<PIPE_MTE3>, <PIPE_V>, <EVENT_ID0>]
        %65 = llvm.intr.smax(%57, %15)  : (i64, i64) -> i64
        %66 = llvm.intr.smin(%62, %65)  : (i64, i64) -> i64
        %67 = builtin.unrealized_conversion_cast %66 : i64 to index
        %68 = affine.apply #map12()[%67, %58]
        %69 = builtin.unrealized_conversion_cast %68 : index to i64
        %70 = llvm.icmp "slt" %69, %16 : i64
        %71 = llvm.intr.smin(%43, %69)  : (i64, i64) -> i64
        %72 = builtin.unrealized_conversion_cast %71 : i64 to index
        %73 = affine.apply #map16()[%72, %67, %58]
        %74 = builtin.unrealized_conversion_cast %73 : index to i64
        %75 = llvm.intr.smin(%74, %20)  : (i64, i64) -> i64
        %76 = builtin.unrealized_conversion_cast %75 : i64 to index
        %base_buffer, %offset, %sizes, %strides = memref.extract_strided_metadata %arg5 : memref<?xf32, #hivm.address_space<gm>> -> memref<f32, #hivm.address_space<gm>>, index, index, index
        %77 = affine.apply #map17()[%58, %41]
        %reinterpret_cast_2 = memref.reinterpret_cast %base_buffer to offset: [%77], sizes: [%76], strides: [1] : memref<f32, #hivm.address_space<gm>> to memref<?xf32, strided<[1], offset: ?>, #hivm.address_space<gm>>
        %base_buffer_3, %offset_4, %sizes_5, %strides_6 = memref.extract_strided_metadata %50 : memref<8xf32, #hivm.address_space<ub>> -> memref<f32, #hivm.address_space<ub>>, index, index, index
        %reinterpret_cast_7 = memref.reinterpret_cast %base_buffer_3 to offset: [0], sizes: [%76], strides: [1] : memref<f32, #hivm.address_space<ub>> to memref<?xf32, strided<[1]>, #hivm.address_space<ub>>
        scf.if %70 {
          func.call @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_3(%50) {hivm.vector_function, no_inline} : (memref<8xf32, #hivm.address_space<ub>>) -> ()
          hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID0>]
          hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID0>]
        } {hivm.unlikely_condition}
        hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, %52]
        %cast_8 = memref.cast %reinterpret_cast_2 : memref<?xf32, strided<[1], offset: ?>, #hivm.address_space<gm>> to memref<?xf32, strided<[?], offset: ?>, #hivm.address_space<gm>>
        %cast_9 = memref.cast %reinterpret_cast_7 : memref<?xf32, strided<[1]>, #hivm.address_space<ub>> to memref<?xf32, strided<[?], offset: ?>, #hivm.address_space<ub>>
        func.call @load_gm_to_ubuf_1d_float(%cast_8, %cast_9, %3, %13, %31, %10) : (memref<?xf32, strided<[?], offset: ?>, #hivm.address_space<gm>>, memref<?xf32, strided<[?], offset: ?>, #hivm.address_space<ub>>, i32, f32, index, i32) -> ()
        hivm.hir.set_flag[<PIPE_MTE2>, <PIPE_V>, <EVENT_ID0>]
        hivm.hir.wait_flag[<PIPE_MTE2>, <PIPE_V>, <EVENT_ID0>]
        func.call @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_4(%64, %50, %50) {hivm.vector_function, no_inline} : (memref<8xf32, #hivm.address_space<ub>>, memref<8xf32, #hivm.address_space<ub>>, memref<8xf32, #hivm.address_space<ub>>) -> ()
        %78 = llvm.intr.smax(%69, %0)  : (i64, i64) -> i64
        %79 = llvm.intr.smin(%78, %11)  : (i64, i64) -> i64
        %80 = llvm.mul %43, %17 : i64
        %81 = llvm.add %60, %80 : i64
        %82 = llvm.sub %79, %43 : i64
        %83 = llvm.intr.smin(%82, %19)  : (i64, i64) -> i64
        %84 = llvm.intr.smax(%83, %0)  : (i64, i64) -> i64
        %cast_10 = memref.cast %arg6 : memref<?xf32, #hivm.address_space<gm>> to memref<?xf32, strided<[?], offset: ?>, #hivm.address_space<gm>>
        %cast_11 = memref.cast %50 : memref<8xf32, #hivm.address_space<ub>> to memref<?xf32, strided<[?], offset: ?>, #hivm.address_space<ub>>
        func.call @stride_store_1d_float_int64_t(%cast_10, %cast_11, %81, %17, %84) : (memref<?xf32, strided<[?], offset: ?>, #hivm.address_space<gm>>, memref<?xf32, strided<[?], offset: ?>, #hivm.address_space<ub>>, i64, i64, i64) -> ()
        hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, %52]
      }
      hivm.hir.set_ctrl true at ctrl[60]
      %55 = llvm.add %46, %4 : i64
      memref.store %55, %alloca[%31] : memref<1xi64>
    } {autoblockify.subloop}
    hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID3>]
    hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID4>]
    hivm.hir.sync_block_wait[<VECTOR>, <PIPE_MTE1>, <PIPE_MTE3>] flag = 1
    hivm.hir.sync_block_wait[<VECTOR>, <PIPE_MTE1>, <PIPE_MTE3>] flag = 2
    hivm.hir.pipe_barrier[<PIPE_ALL>]
    return
  }
}
