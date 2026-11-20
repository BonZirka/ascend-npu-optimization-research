module attributes {dlti.target_system_spec = #dlti.target_system_spec<"NPU" : #hacc.target_device_spec<#dlti.dl_entry<"AI_CORE_COUNT", 28 : i32>, #dlti.dl_entry<"CUBE_CORE_COUNT", 28 : i32>, #dlti.dl_entry<"VECTOR_CORE_COUNT", 56 : i32>, #dlti.dl_entry<"UB_SIZE", 2031616 : i32>, #dlti.dl_entry<"L1_SIZE", 4194304 : i32>, #dlti.dl_entry<"L0A_SIZE", 524288 : i32>, #dlti.dl_entry<"L0B_SIZE", 524288 : i32>, #dlti.dl_entry<"L0C_SIZE", 2097152 : i32>, #dlti.dl_entry<"UB_ALIGN_SIZE", 256 : i32>, #dlti.dl_entry<"L1_ALIGN_SIZE", 256 : i32>, #dlti.dl_entry<"L0C_ALIGN_SIZE", 4096 : i32>, #dlti.dl_entry<"MINIMAL_D_CACHE_SIZE", 262144 : i32>, #dlti.dl_entry<"MAXIMUM_D_CACHE_SIZE", 983040 : i32>, #dlti.dl_entry<"ARCH", "dav-c310">>>, hacc.target = #hacc.target<"Ascend950PR_9579">, hivm.module_core_type = #hivm.module_core_type<AIV>, ssbuffer.insertionOptimization} {
  func.func @scale_shift_kernel_fused_0_outlined_vf_0(%arg0: memref<1024xf32, strided<[?], offset: ?>>, %arg1: f32, %arg2: memref<1024xf32, strided<[?], offset: ?>>) -> memref<1024xf32> attributes {hivm.func_core_type = #hivm.func_core_type<AIV>, hivm.vector_function, no_inline} {
    %0 = llvm.mlir.constant(64 : i32) : i32
    %1 = llvm.mlir.constant(1024 : i32) : i32
    %2 = llvm.mlir.constant(0 : i32) : i32
    %3 = llvm.mlir.constant(0.000000e+00 : f32) : f32
    %4 = llvm.mlir.constant(0 : index) : i64
    %5 = builtin.unrealized_conversion_cast %4 : i64 to index
    %6 = vector.broadcast %arg1 : f32 to vector<64xf32>
    %alloc = memref.alloc() {alignment = 64 : i64} : memref<1024xf32>
    %base_buffer, %offset, %sizes, %strides = memref.extract_strided_metadata %arg2 : memref<1024xf32, strided<[?], offset: ?>> -> memref<f32>, index, index, index
    %reinterpret_cast = memref.reinterpret_cast %base_buffer to offset: [%offset], sizes: [1024, 1], strides: [%strides, 1] : memref<f32> to memref<1024x1xf32, strided<[?, 1], offset: ?>>
    %reinterpret_cast_0 = memref.reinterpret_cast %alloc to offset: [0], sizes: [1024, 1], strides: [1, 1] : memref<1024xf32> to memref<1024x1xf32, strided<[1, 1]>>
    hivm.hir.copy ins(%reinterpret_cast : memref<1024x1xf32, strided<[?, 1], offset: ?>>) outs(%reinterpret_cast_0 : memref<1024x1xf32, strided<[1, 1]>>) {hivm.tcore_type = #hivm.tcore_type<VECTOR>}
    cf.br ^bb1(%2 : i32)
  ^bb1(%7: i32):  // 2 preds: ^bb0, ^bb2
    %8 = llvm.icmp "slt" %7, %1 : i32
    cf.cond_br %8, ^bb2, ^bb3
  ^bb2:  // pred: ^bb1
    %9 = llvm.sext %7 : i32 to i64
    %10 = builtin.unrealized_conversion_cast %9 : i64 to index
    %base_buffer_1, %offset_2, %sizes_3, %strides_4 = memref.extract_strided_metadata %arg0 : memref<1024xf32, strided<[?], offset: ?>> -> memref<f32>, index, index, index
    %11 = builtin.unrealized_conversion_cast %offset_2 : index to i64
    %12 = builtin.unrealized_conversion_cast %strides_4 : index to i64
    %13 = llvm.mul %9, %12 : i64
    %14 = llvm.add %11, %13 : i64
    %15 = builtin.unrealized_conversion_cast %14 : i64 to index
    %reinterpret_cast_5 = memref.reinterpret_cast %base_buffer_1 to offset: [%15], sizes: [64], strides: [%strides_4] : memref<f32> to memref<64xf32, strided<[?], offset: ?>>
    %reinterpret_cast_6 = memref.reinterpret_cast %alloc to offset: [%10], sizes: [64], strides: [1] : memref<1024xf32> to memref<64xf32, strided<[1], offset: ?>>
    %16 = vector.transfer_read %reinterpret_cast_5[%5], %3 {in_bounds = [true]} : memref<64xf32, strided<[?], offset: ?>>, vector<64xf32>
    %17 = "hivm_regbaseintrins.intr.hivm.pge.b32"(%2, %2) {mask_bit_width = 32 : i32} : (i32, i32) -> vector<256xi1>
    %18 = "hivm_regbaseintrins.intr.hivm.vmul.s.x"(%16, %6, %17) : (vector<64xf32>, vector<64xf32>, vector<256xi1>) -> vector<64xf32>
    %19 = "hivm_regbaseintrins.intr.hivm.vmul.s.x"(%18, %6, %17) : (vector<64xf32>, vector<64xf32>, vector<256xi1>) -> vector<64xf32>
    %20 = "hivm_regbaseintrins.intr.hivm.vmul.s.x"(%19, %6, %17) : (vector<64xf32>, vector<64xf32>, vector<256xi1>) -> vector<64xf32>
    %21 = "hivm_regbaseintrins.intr.hivm.vadd.s.x"(%20, %16, %17) : (vector<64xf32>, vector<64xf32>, vector<256xi1>) -> vector<64xf32>
    vector.transfer_write %21, %reinterpret_cast_6[%5] {in_bounds = [true]} : vector<64xf32>, memref<64xf32, strided<[1], offset: ?>>
    %reinterpret_cast_7 = memref.reinterpret_cast %alloc to offset: [%10], sizes: [64], strides: [1] : memref<1024xf32> to memref<64xf32, strided<[1], offset: ?>>
    hivm.hir.copy ins(%reinterpret_cast_6 : memref<64xf32, strided<[1], offset: ?>>) outs(%reinterpret_cast_7 : memref<64xf32, strided<[1], offset: ?>>) {hivm.tcore_type = #hivm.tcore_type<VECTOR>}
    %22 = llvm.add %7, %0 overflow<nsw> : i32
    cf.br ^bb1(%22 : i32)
  ^bb3:  // pred: ^bb1
    return %alloc : memref<1024xf32>
  }
  func.func @scale_shift_kernel_outlined_vf_0(%arg0: memref<1024xf32>) attributes {hfusion.has_fill, hivm.func_core_type = #hivm.func_core_type<AIV>, hivm.vector_function, no_inline} {
    %0 = llvm.mlir.constant(1 : i32) : i32
    %1 = llvm.mlir.constant(0.000000e+00 : f32) : f32
    %2 = llvm.mlir.constant(64 : i32) : i32
    %3 = llvm.mlir.constant(1024 : i32) : i32
    %4 = llvm.mlir.constant(0 : i32) : i32
    %5 = llvm.mlir.constant(0 : index) : i64
    %6 = builtin.unrealized_conversion_cast %5 : i64 to index
    %7 = "hivm_regbaseintrins.intr.hivm.pge.b32"(%4, %4) {mask_bit_width = 32 : i32} : (i32, i32) -> vector<256xi1>
    %8 = "hivm_regbaseintrins.intr.hivm.vdups.z"(%1, %7, %0) : (f32, vector<256xi1>, i32) -> vector<64xf32>
    cf.br ^bb1(%4 : i32)
  ^bb1(%9: i32):  // 2 preds: ^bb0, ^bb2
    %10 = llvm.icmp "slt" %9, %3 : i32
    cf.cond_br %10, ^bb2, ^bb3
  ^bb2:  // pred: ^bb1
    %11 = llvm.sext %9 : i32 to i64
    %12 = builtin.unrealized_conversion_cast %11 : i64 to index
    %base_buffer, %offset, %sizes, %strides = memref.extract_strided_metadata %arg0 : memref<1024xf32> -> memref<f32>, index, index, index
    %reinterpret_cast = memref.reinterpret_cast %base_buffer to offset: [%12], sizes: [64], strides: [1] : memref<f32> to memref<64xf32, strided<[1], offset: ?>>
    vector.transfer_write %8, %reinterpret_cast[%6] {in_bounds = [true]} : vector<64xf32>, memref<64xf32, strided<[1], offset: ?>>
    %13 = llvm.add %9, %2 overflow<nsw> : i32
    cf.br ^bb1(%13 : i32)
  ^bb3:  // pred: ^bb1
    return
  }
  func.func @scale_shift_kernel(%arg0: memref<?xi8> {hacc.arg_type = #hacc.arg_type<sync_block_lock>}, %arg1: memref<?xi8> {hacc.arg_type = #hacc.arg_type<workspace>}, %arg2: memref<?xf32> {tt.tensor_kind = 0 : i32}, %arg3: memref<?xf32> {tt.tensor_kind = 1 : i32}, %arg4: i32, %arg5: f32, %arg6: i32, %arg7: i32, %arg8: i32) attributes {SyncBlockLockArgIdx = 0 : i64, WorkspaceArgIdx = 1 : i64, func_dyn_memref_args = dense<[true, true, true, true, false, false, false, false, false]> : vector<9xi1>, hacc.entry, hacc.function_kind = #hacc.function_kind<DEVICE>, hivm.func_core_type = #hivm.func_core_type<AIV>, hivm.vf_mode = #hivm.vf_mode<SIMD>, hivm_regbaseintrins.target = #hivm_regbaseintrins.target<"dav-c310">, mix_mode = "aiv", parallel_mode = "simd"} {
    %0 = llvm.mlir.constant(-1 : index) : i64
    %1 = llvm.mlir.constant(1024 : i32) : i32
    %2 = llvm.mlir.constant(1024 : index) : i64
    %3 = llvm.mlir.constant(0.000000e+00 : f32) : f32
    %4 = llvm.mlir.constant(56 : i32) : i32
    %5 = llvm.mul %arg6, %arg7 : i32
    %6 = llvm.mul %5, %arg8 : i32
    %7 = hivm.hir.get_block_idx -> i64
    %8 = llvm.trunc %7 : i64 to i32
    %9 = llvm.sext %arg4 : i32 to i64
    hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID1>]
    cf.br ^bb1(%8 : i32)
  ^bb1(%10: i32):  // 2 preds: ^bb0, ^bb4
    %11 = llvm.icmp "slt" %10, %6 : i32
    cf.cond_br %11, ^bb2, ^bb5
  ^bb2:  // pred: ^bb1
    hivm.hir.set_ctrl false at ctrl[60]
    hivm.hir.set_ctrl true at ctrl[48]
    %12 = llvm.srem %10, %arg6  : i32
    %13 = llvm.mul %12, %1 : i32
    %14 = llvm.sext %13 : i32 to i64
    %15 = builtin.unrealized_conversion_cast %14 : i64 to index
    %alloc = memref.alloc() : memref<1024xf32>
    %16 = llvm.add %14, %2 : i64
    %17 = llvm.intr.smax(%14, %9)  : (i64, i64) -> i64
    %18 = llvm.intr.smin(%16, %17)  : (i64, i64) -> i64
    %19 = llvm.mul %14, %0 : i64
    %20 = llvm.add %18, %19 : i64
    %21 = builtin.unrealized_conversion_cast %20 : i64 to index
    %22 = llvm.icmp "slt" %20, %2 : i64
    cf.cond_br %22, ^bb3, ^bb4
  ^bb3:  // pred: ^bb2
    call @scale_shift_kernel_outlined_vf_0(%alloc) {hivm.vector_function, no_inline} : (memref<1024xf32>) -> ()
    hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID0>]
    hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID0>]
    cf.br ^bb4
  ^bb4:  // 2 preds: ^bb2, ^bb3
    %base_buffer, %offset, %sizes, %strides = memref.extract_strided_metadata %arg2 : memref<?xf32> -> memref<f32>, index, index, index
    %reinterpret_cast = memref.reinterpret_cast %base_buffer to offset: [%15], sizes: [%21], strides: [1] : memref<f32> to memref<?xf32, strided<[1], offset: ?>>
    %reinterpret_cast_0 = memref.reinterpret_cast %alloc to offset: [0], sizes: [%21], strides: [1] : memref<1024xf32> to memref<?xf32, strided<[1]>>
    hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID1>]
    hivm.hir.load ins(%reinterpret_cast : memref<?xf32, strided<[1], offset: ?>>) outs(%reinterpret_cast_0 : memref<?xf32, strided<[1]>>) {hivm.tcore_type = #hivm.tcore_type<VECTOR>} pad_mode = <PadValue> pad_value = %3 : f32 eviction_policy = <EvictFirst> core_type = <VECTOR>
    hivm.hir.set_flag[<PIPE_MTE2>, <PIPE_V>, <EVENT_ID0>]
    %alloc_1 = memref.alloc() {alignment = 64 : i64} : memref<1024xf32>
    %cast = memref.cast %alloc : memref<1024xf32> to memref<1024xf32, strided<[?], offset: ?>>
    %cast_2 = memref.cast %alloc_1 : memref<1024xf32> to memref<1024xf32, strided<[?], offset: ?>>
    hivm.hir.wait_flag[<PIPE_MTE2>, <PIPE_V>, <EVENT_ID0>]
    %23 = call @scale_shift_kernel_fused_0_outlined_vf_0(%cast, %arg5, %cast_2) {hivm.vector_function, no_inline} : (memref<1024xf32, strided<[?], offset: ?>>, f32, memref<1024xf32, strided<[?], offset: ?>>) -> memref<1024xf32>
    hivm.hir.set_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID1>]
    %base_buffer_3, %offset_4, %sizes_5, %strides_6 = memref.extract_strided_metadata %23 : memref<1024xf32> -> memref<f32>, index, index, index
    %reinterpret_cast_7 = memref.reinterpret_cast %base_buffer_3 to offset: [0], sizes: [%21], strides: [1] : memref<f32> to memref<?xf32, strided<[1]>>
    %base_buffer_8, %offset_9, %sizes_10, %strides_11 = memref.extract_strided_metadata %arg3 : memref<?xf32> -> memref<f32>, index, index, index
    %reinterpret_cast_12 = memref.reinterpret_cast %base_buffer_8 to offset: [%15], sizes: [%21], strides: [1] : memref<f32> to memref<?xf32, strided<[1], offset: ?>>
    hivm.hir.store ins(%reinterpret_cast_7 : memref<?xf32, strided<[1]>>) outs(%reinterpret_cast_12 : memref<?xf32, strided<[1], offset: ?>>) {autoblockify.dma, hivm.tcore_type = #hivm.tcore_type<VECTOR>}
    hivm.hir.set_ctrl true at ctrl[60]
    %24 = llvm.add %10, %4 overflow<nsw> : i32
    cf.br ^bb1(%24 : i32)
  ^bb5:  // pred: ^bb1
    hivm.hir.wait_flag[<PIPE_V>, <PIPE_MTE2>, <EVENT_ID1>]
    hivm.hir.pipe_barrier[<PIPE_ALL>]
    return
  }
}

