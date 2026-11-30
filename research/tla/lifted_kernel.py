"""Auto-lifted TLA kernel (lift_ave_to_tla.py, structural mode).
Source: the bishengir state after AVE lowering.
The AIC/AIV schedulers merged into one @tla.jit kernel with
tla.scope.cube()/tla.scope.simd() blocks; the outlined SIMD VF
functions are inlined at their call sites as scope regions.
LIFT-GAP comments mark what the lifter could not translate."""
import triton
import triton.language as tl
import triton.language.extra.tla as tla


@tla.jit
def n6_pd1972_combination_kernel(arg0: tla_ptr, arg1: int, arg2: tla_ptr, arg3: int, arg4: tla_ptr, arg5: int, arg6: tla_ptr, arg7: int, arg8: tla_ptr, arg9: int, arg10: tla_ptr, arg11: int):
    # ===== CUBE side (lifted from @n6_pd1972_combination_kernel_mix_aic) =====
    with tla.scope.cube():
            vc1024_i64 = 1024
            vtrue = True
            vc2_i32 = 2
            vc_1_i64 = -1
            vc1_i64 = 1
            vc16_i32 = 16
            vc16 = 16
            vc32 = 32
            vc128 = 128
            vcst = 0.000000e+00
            vc32_i32 = 32
            vc0_i32 = 0
            vc8_i32 = 8
            vc4_i32 = 4
            vc1_i32 = 1
            vc28_i32 = 28
            vc4096_i64 = 4096
            vc2048_i64 = 2048
            vc6144_i64 = 6144
            vc3232_i64 = 3232
            vc2_i64 = 2
            vc0 = 0
            vc0_i64 = 0
            valloca = tla.alloc_buffer([1xi64], tl.float32)  # was memref.alloca
            tla_scalar_gm_store(vc0_i64, valloca)  # LIFT-GAP[scalar-gm]
            v0 = ?  # pointer_cast
            pass  # annotation.mark
            v1 = ?  # pointer_cast
            pass  # annotation.mark
            valloca_0 = tla.alloc_buffer([1xi64], tl.float32)  # was memref.alloca
            tla_scalar_gm_store(vc0_i64, valloca_0)  # LIFT-GAP[scalar-gm]
            v2 = (varg9 * varg10)
            v3 = (v2 * varg11)
            pass  # annotation.mark
            v4 = 0
            v5 = v4
            tla.sync.barrier(tla.sync.PIPE.S)  # was hivm.hir.sync_block_set
            tla.sync.barrier(tla.sync.PIPE.S)  # was hivm.hir.sync_block_set
            tla.sync.set_flag(tla.sync.PIPE.M, tla.sync.PIPE.MTE1, 0)  # was hivm.hir.set_flag
            tla.sync.set_flag(tla.sync.PIPE.M, tla.sync.PIPE.MTE1, 1)  # was hivm.hir.set_flag
            for varg12 in range(v5, v3 + 1, vc28_i32):
                tla.sync_set_ctrl(...)  # was hivm.hir.set_ctrl: false at ctrl[60]
                tla.sync_set_ctrl(...)  # was hivm.hir.set_ctrl: true at ctrl[48]
                v6 = (varg12 % varg9)
                v7 = (v6 ? varg8)
                if v7:
                    tla.sync.set_flag(tla.sync.PIPE.MTE1, tla.sync.PIPE.MTE2, 1)  # was hivm.hir.set_flag
                    tla.sync.set_flag(tla.sync.PIPE.MTE1, tla.sync.PIPE.MTE2, 2)  # was hivm.hir.set_flag
                    tla.sync.set_flag(tla.sync.PIPE.FIX, tla.sync.PIPE.M, 0)  # was hivm.hir.set_flag
                    tla.sync.set_flag(tla.sync.PIPE.FIX, tla.sync.PIPE.M, 1)  # was hivm.hir.set_flag
                    for varg13 in range(vc0_i32, vc8_i32 + 1, vc1_i32):
                        v8 = tla_scalar_gm_load()  # LIFT-GAP[scalar-gm]
                        v9 = (v8 % vc2_i64)
                        v10 = v9
                        v11 = (v9 ? vc1_i64)
                        v12 = v1 if v11 else v0
                        v13 = v10
                        v14 = (v13 ^ vtrue)
                        v15 = v14
                        v16 = (varg13 * vc16_i32)
                        valloca_1 = tla.alloc_buffer([i32], tl.float32)  # was memref.alloca
                        tla_scalar_gm_store(vc0_i32, valloca_1)  # LIFT-GAP[scalar-gm]
                        tla.sync.wait_flag(tla.sync.PIPE.FIX, tla.sync.PIPE.M, 0)  # was hivm.hir.wait_flag
                        v17 = tla_scalar_gm_load()  # LIFT-GAP[scalar-gm]
                        v18 = (v17 % vc2_i64)
                        v19 = (v18 ? vc1_i64)
                        v20 = vc4096_i64 if v19 else vc0_i64
                        v21 = ?  # pointer_cast
                        v22 = vc0_i64 if v19 else vc4096_i64
                        v23 = ?  # pointer_cast
                        pass  # annotation.mark
                        pass  # annotation.mark
                        pass  # annotation.mark
                        v24 = (v17 + vc1_i64)
                        tla_scalar_gm_store(v24, valloca_0)  # LIFT-GAP[scalar-gm]
                        v25 = (v24 % vc2_i64)
                        v26 = v25
                        v27 = v26
                        v28 = vc1_i64 if v27 else vc2_i64
                        # LIFT-GAP[affine.apply]: %29 = affine.apply #map()[%26]
                        v30 = v29
                        v31 = (v25 ? vc1_i64)
                        v32 = vc6144_i64 if v31 else vc2048_i64
                        v33 = ?  # pointer_cast
                        v34 = vc4096_i64 if v31 else vc0_i64
                        v35 = ?  # pointer_cast
                        v36 = vc0_i64 if v31 else vc4096_i64
                        v37 = ?  # pointer_cast
                        pass  # annotation.mark
                        pass  # annotation.mark
                        pass  # annotation.mark
                        v38 = v16
                        vreinterpret_cast = tla_view_reinterpret_cast(varg4)  # was memref.reinterpret_cast
                        v39 = v38 + 16
                        v40 = max(v38, vc128)
                        v41 = min(v39, v40)
                        v42 = v41 - v38
                        v43 = min(v42, vc16)
                        v44 = max(v43, vc0)
                        v45 = (v44 ? vc16)
                        vsubview = tla_view_subview(vreinterpret_cast, v44)  # was memref.subview
                        vcast = vsubview  # was memref.cast
                        # LIFT-GAP[affine.apply]: %46 = affine.apply #map3(%44)
                        vsubview_2 = tla_view_subview(v33)  # was memref.subview
                        vcast_3 = vsubview_2  # was memref.cast
                        if v45:
                            tla.sync.set_flag(tla.sync.PIPE.MTE1, tla.sync.PIPE.MTE2, 0)  # was hivm.hir.set_flag
                            vcollapse_shape = tla_view_collapse_shape(v33)  # was memref.collapse_shape
                            tla.sync.wait_flag(tla.sync.PIPE.MTE1, tla.sync.PIPE.MTE2, 0)  # was hivm.hir.wait_flag
                            tla.simd.vdup(?)  # was hivm.hir.vbrc
                            tla.sync.barrier(tla.sync.PIPE.MTE2)  # was hivm.hir.pipe_barrier
                        # LIFT-GAP[unparsed]: } {hivm.unlikely_condition}
                        tla.sync.wait_flag(tla.sync.PIPE.MTE1, tla.sync.PIPE.MTE2, 0)  # was hivm.hir.wait_flag
                        tla_layout_nd2nz(vcast, vcast_3)  # layout conversion
                        tla.sync.set_flag(tla.sync.PIPE.MTE2, tla.sync.PIPE.MTE1, 0)  # was hivm.hir.set_flag
                        tla.sync.wait_flag(tla.sync.PIPE.S, tla.sync.PIPE.S, 0)  # was hivm.hir.sync_block_wait
                        tla.cube.mmad(v37, v33, vtrue)  # was hivm.hir.mmadL1 (cube matmul)
                        tla.sync.barrier(tla.sync.PIPE.S)  # was hivm.hir.sync_block_set
                        tla_scalar_gm_store(vc1_i32, valloca_1)  # LIFT-GAP[scalar-gm]
                        v47 = (v17 + vc2_i64)
                        tla_scalar_gm_store(v47, valloca_0)  # LIFT-GAP[scalar-gm]
                        for varg14 in range(vc2_i32, vc4_i32 + 1, vc1_i32):
                            v76 = (varg14 - vc1_i32)
                            v77 = tla_scalar_gm_load()  # LIFT-GAP[scalar-gm]
                            v78 = (v77 % vc2_i64)
                            v79 = v78
                            v80 = v79
                            v81 = vc1_i64 if v80 else vc2_i64
                            # LIFT-GAP[affine.apply]: %82 = affine.apply #map()[%79]
                            v83 = v82
                            v84 = (v78 ? vc1_i64)
                            v85 = vc6144_i64 if v84 else vc2048_i64
                            v86 = ?  # pointer_cast
                            v87 = vc4096_i64 if v84 else vc0_i64
                            v88 = ?  # pointer_cast
                            v89 = vc0_i64 if v84 else vc4096_i64
                            v90 = ?  # pointer_cast
                            pass  # annotation.mark
                            pass  # annotation.mark
                            pass  # annotation.mark
                            v91 = (v76 * vc32_i32)
                            v92 = v91
                            v93 = v92 + 32
                            v94 = max(v92, vc128)
                            v95 = min(v93, v94)
                            v96 = v95 - v92
                            v97 = min(v96, vc32)
                            v98 = max(v97, vc0)
                            v99 = (v98 ? vc32)
                            v100 = v38 + v92 * 128
                            vreinterpret_cast_9 = tla_view_reinterpret_cast(varg4)  # was memref.reinterpret_cast
                            v101 = (v99 | v45)
                            vsubview_10 = tla_view_subview(vreinterpret_cast_9, v44)  # was memref.subview
                            # LIFT-GAP[affine.apply]: %102 = affine.apply #map6(%98)
                            vsubview_11 = tla_view_subview(v86, v102)  # was memref.subview
                            if v101:
                                tla.sync.set_flag(tla.sync.PIPE.MTE1, tla.sync.PIPE.MTE2, 0)  # was hivm.hir.set_flag
                                vcollapse_shape = tla_view_collapse_shape(v86)  # was memref.collapse_shape
                                tla.sync.wait_flag(tla.sync.PIPE.MTE1, tla.sync.PIPE.MTE2, 0)  # was hivm.hir.wait_flag
                                tla.simd.vdup(?)  # was hivm.hir.vbrc
                                tla.sync.barrier(tla.sync.PIPE.MTE2)  # was hivm.hir.pipe_barrier
                            # LIFT-GAP[unparsed]: } {hivm.unlikely_condition}
                            tla.sync.wait_flag(tla.sync.PIPE.MTE1, tla.sync.PIPE.MTE2, 0)  # was hivm.hir.wait_flag
                            tla_layout_nd2nz(vsubview_10, vsubview_11)  # layout conversion
                            tla.sync.set_flag(tla.sync.PIPE.MTE2, tla.sync.PIPE.MTE1, 0)  # was hivm.hir.set_flag
                            v103 = tla_scalar_gm_load()  # LIFT-GAP[scalar-gm]
                            v104 = (v103 ? vc0_i32)
                            tla.sync.wait_flag(tla.sync.PIPE.S, tla.sync.PIPE.S, 0)  # was hivm.hir.sync_block_wait
                            tla.cube.mmad(v90, v86, v104)  # was hivm.hir.mmadL1 (cube matmul)
                            tla.sync.barrier(tla.sync.PIPE.S)  # was hivm.hir.sync_block_set
                            v105 = (v103 + vc1_i32)
                            tla_scalar_gm_store(v105, valloca_1)  # LIFT-GAP[scalar-gm]
                            v106 = (v77 + vc1_i64)
                            tla_scalar_gm_store(v106, valloca_0)  # LIFT-GAP[scalar-gm]
                        v48 = tla_scalar_gm_load()  # LIFT-GAP[scalar-gm]
                        v49 = (v48 % vc2_i64)
                        v50 = v49
                        v51 = v50
                        v52 = vc1_i64 if v51 else vc2_i64
                        # LIFT-GAP[affine.apply]: %53 = affine.apply #map()[%50]
                        v54 = v53
                        v55 = (v49 ? vc1_i64)
                        v56 = vc6144_i64 if v55 else vc2048_i64
                        v57 = ?  # pointer_cast
                        v58 = vc4096_i64 if v55 else vc0_i64
                        v59 = ?  # pointer_cast
                        v60 = vc0_i64 if v55 else vc4096_i64
                        v61 = ?  # pointer_cast
                        pass  # annotation.mark
                        pass  # annotation.mark
                        v62 = v38 + 12288
                        vreinterpret_cast_4 = tla_view_reinterpret_cast(varg4)  # was memref.reinterpret_cast
                        vsubview_5 = tla_view_subview(vreinterpret_cast_4, v44)  # was memref.subview
                        vcast_6 = vsubview_5  # was memref.cast
                        vsubview_7 = tla_view_subview(v57)  # was memref.subview
                        vcast_8 = vsubview_7  # was memref.cast
                        if v45:
                            tla.sync.set_flag(tla.sync.PIPE.MTE1, tla.sync.PIPE.MTE2, 0)  # was hivm.hir.set_flag
                            vcollapse_shape = tla_view_collapse_shape(v57)  # was memref.collapse_shape
                            tla.sync.wait_flag(tla.sync.PIPE.MTE1, tla.sync.PIPE.MTE2, 0)  # was hivm.hir.wait_flag
                            tla.simd.vdup(?)  # was hivm.hir.vbrc
                            tla.sync.barrier(tla.sync.PIPE.MTE2)  # was hivm.hir.pipe_barrier
                        # LIFT-GAP[unparsed]: } {hivm.unlikely_condition}
                        tla.sync.wait_flag(tla.sync.PIPE.MTE1, tla.sync.PIPE.MTE2, 0)  # was hivm.hir.wait_flag
                        tla_layout_nd2nz(vcast_6, vcast_8)  # layout conversion
                        tla.sync.set_flag(tla.sync.PIPE.MTE2, tla.sync.PIPE.MTE1, 0)  # was hivm.hir.set_flag
                        v63 = tla_scalar_gm_load()  # LIFT-GAP[scalar-gm]
                        v64 = (v63 ? vc0_i32)
                        tla.sync.wait_flag(tla.sync.PIPE.S, tla.sync.PIPE.S, 0)  # was hivm.hir.sync_block_wait
                        tla.cube.mmad(v61, v57, v64)  # was hivm.hir.mmadL1 (cube matmul)
                        tla.sync.barrier(tla.sync.PIPE.S)  # was hivm.hir.sync_block_set
                        v65 = (v63 + vc1_i32)
                        tla_scalar_gm_store(v65, valloca_1)  # LIFT-GAP[scalar-gm]
                        v66 = (v48 + vc1_i64)
                        tla_scalar_gm_store(v66, valloca_0)  # LIFT-GAP[scalar-gm]
                        v67 = (v66 % vc2_i64)
                        v68 = (v67 ? vc1_i64)
                        v69 = vc4096_i64 if v68 else vc0_i64
                        v70 = ?  # pointer_cast
                        v71 = vc0_i64 if v68 else vc4096_i64
                        v72 = ?  # pointer_cast
                        pass  # annotation.mark
                        pass  # annotation.mark
                        v73 = (v48 + vc2_i64)
                        tla_scalar_gm_store(v73, valloca_0)  # LIFT-GAP[scalar-gm]
                        tla.sync.set_flag(tla.sync.PIPE.M, tla.sync.PIPE.FIX, 0)  # was hivm.hir.set_flag
                        v74 = ?  # pointer_cast
                        pass  # annotation.mark
                        tla.sync.wait_flag(tla.sync.PIPE.S, tla.sync.PIPE.S, 0)  # was hivm.hir.sync_block_wait
                        tla.sync.wait_flag(tla.sync.PIPE.M, tla.sync.PIPE.FIX, 0)  # was hivm.hir.wait_flag
                        tla.sync.barrier(tla.sync.PIPE.FIX)  # was hivm.hir.pipe_barrier
                        pass  # LIFT-GAP[hivm.hir.fixpipe]: hivm.hir.fixpipe {dma_mode = #hivm.dma_mode<nz2nd>} ins(%12 : memref<1x1x16x16xf32, #hivm.
                        tla.sync.set_flag(tla.sync.PIPE.FIX, tla.sync.PIPE.M, 0)  # was hivm.hir.set_flag
                        tla.sync.barrier(tla.sync.PIPE.S)  # was hivm.hir.sync_block_set
                        v75 = (v8 + vc1_i64)
                        tla_scalar_gm_store(v75, valloca)  # LIFT-GAP[scalar-gm]
                    tla.sync.wait_flag(tla.sync.PIPE.FIX, tla.sync.PIPE.M, 0)  # was hivm.hir.wait_flag
                    tla.sync.wait_flag(tla.sync.PIPE.FIX, tla.sync.PIPE.M, 1)  # was hivm.hir.wait_flag
                    tla.sync.wait_flag(tla.sync.PIPE.MTE1, tla.sync.PIPE.MTE2, 1)  # was hivm.hir.wait_flag
                    tla.sync.wait_flag(tla.sync.PIPE.MTE1, tla.sync.PIPE.MTE2, 2)  # was hivm.hir.wait_flag
                tla.sync_set_ctrl(...)  # was hivm.hir.set_ctrl: true at ctrl[60]
            # LIFT-GAP[unparsed]: } {autoblockify.subloop}
            tla.sync.wait_flag(tla.sync.PIPE.M, tla.sync.PIPE.MTE1, 0)  # was hivm.hir.wait_flag
            tla.sync.wait_flag(tla.sync.PIPE.M, tla.sync.PIPE.MTE1, 1)  # was hivm.hir.wait_flag
            tla.sync.wait_flag(tla.sync.PIPE.S, tla.sync.PIPE.S, 0)  # was hivm.hir.sync_block_wait
            tla.sync.barrier(tla.sync.PIPE.ALL)  # was hivm.hir.pipe_barrier
            return

    # ===== SIMD side (lifted from @n6_pd1972_combination_kernel_mix_aiv) =====
    with tla.scope.simd():
            vc5376_i64 = 5376
            vc4320_i64 = 4320
            vc2_i32 = 2
            vc1_i64 = 1
            vc4_i64 = 4
            vc28_i32 = 28
            vc1_i32 = 1
            vc4_i32 = 4
            vc8_i32 = 8
            vc0_i32 = 0
            vc16_i64 = 16
            vc32_i32 = 32
            vcst = 0.000000e+00
            vc128 = 128
            vc32 = 32
            vc16 = 16
            vc3_i64 = 3
            vc16_i32 = 16
            vc8_i64 = 8
            vc8 = 8
            vc4288_i64 = 4288
            vc4096_i64 = 4096
            vc32_i64 = 32
            vc4352_i64 = 4352
            vc1056_i64 = 1056
            vc3232_i64 = 3232
            vc3744_i64 = 3744
            vc4256_i64 = 4256
            vc2_i64 = 2
            vc0 = 0
            vc0_i64 = 0
            valloca = tla.alloc_buffer([1xi64], tl.float32)  # was memref.alloca
            tla_scalar_gm_store(vc0_i64, valloca)  # LIFT-GAP[scalar-gm]
            v0 = ?  # pointer_cast
            pass  # annotation.mark
            v1 = ?  # pointer_cast
            pass  # annotation.mark
            valloca_0 = tla.alloc_buffer([1xi64], tl.float32)  # was memref.alloca
            tla_scalar_gm_store(vc0_i64, valloca_0)  # LIFT-GAP[scalar-gm]
            v2 = (varg9 * varg10)
            v3 = (v2 * varg11)
            v4 = 0
            v5 = v4
            v6 = 0
            v7 = v6
            v8 = v7 * 8
            pass  # annotation.mark
            v9 = ?  # pointer_cast
            # LIFT-GAP[call]: call @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_5(%9) {hivm.vector_function, no_inline} : (memref<8xf32, #hivm.address_space<ub>>) -> ()
            tla.sync.barrier(tla.sync.PIPE.S)  # was hivm.hir.sync_block_set
            tla.sync.set_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE2, 3)  # was hivm.hir.set_flag
            tla.sync.set_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE2, 4)  # was hivm.hir.set_flag
            for varg12 in range(v5, v3 + 1, vc28_i32):
                v10 = tla_scalar_gm_load()  # LIFT-GAP[scalar-gm]
                v11 = (v10 % vc2_i64)
                v12 = v11
                v13 = (v11 ? vc1_i64)
                v14 = v1 if v13 else v0
                v15 = v12
                v16 = vc3_i64 if v15 else vc4_i64
                tla.sync_set_ctrl(...)  # was hivm.hir.set_ctrl: false at ctrl[60]
                tla.sync_set_ctrl(...)  # was hivm.hir.set_ctrl: true at ctrl[48]
                v17 = (varg12 % varg9)
                v18 = (v17 ? varg8)
                if v18:
                    v20 = (v17 * vc16_i32)
                    v21 = v20
                    v22 = v21 * 3
                    v23 = v21 + 16
                    vreinterpret_cast = tla_view_reinterpret_cast(varg3)  # was memref.reinterpret_cast
                    v24 = tla_scalar_gm_load()  # LIFT-GAP[scalar-gm]
                    v25 = ?  # pointer_cast
                    tla.copy(v9, v25)  # was hivm.hir.copy (DMA)
                    tla.sync.set_flag(tla.sync.PIPE.MTE3, tla.sync.PIPE.V, 0)  # was hivm.hir.set_flag
                    tla.sync.set_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE2, 1)  # was hivm.hir.set_flag
                    tla.sync.set_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE2, 2)  # was hivm.hir.set_flag
                    for varg13 in range(vc0_i32, vc8_i32 + 1, vc1_i32):
                        v44 = (varg13 * vc16_i32)
                        valloca_3 = tla.alloc_buffer([i32], tl.float32)  # was memref.alloca
                        tla_scalar_gm_store(vc0_i32, valloca_3)  # LIFT-GAP[scalar-gm]
                        v45 = tla_scalar_gm_load()  # LIFT-GAP[scalar-gm]
                        v46 = (v45 % vc2_i64)
                        v47 = v46
                        v48 = v47
                        v49 = vc1_i64 if v48 else vc2_i64
                        v50 = v47 + 1
                        v51 = v50
                        v52 = (v46 ? vc1_i64)
                        v53 = vc4352_i64 if v52 else vc32_i64
                        v54 = ?  # pointer_cast
                        v55 = vc4096_i64 if v52 else vc0_i64
                        v56 = ?  # pointer_cast
                        v57 = vc0_i64 if v52 else vc4096_i64
                        v58 = ?  # pointer_cast
                        pass  # annotation.mark
                        pass  # annotation.mark
                        vsubview_4 = tla_view_subview(v56, v8)  # was memref.subview
                        v59 = v21 * 128
                        vreinterpret_cast_5 = tla_view_reinterpret_cast(varg2)  # was memref.reinterpret_cast
                        v60 = max(v21, vc32)
                        v61 = min(v23, v60)
                        v62 = v61 - v21
                        v63 = min(v62, vc16)
                        v64 = max(v63, vc0)
                        v65 = (v64 ? vc16)
                        v66 = min(v8, v64)
                        v67 = v64 - v66
                        v68 = min(v67, vc8)
                        vsubview_6 = tla_view_subview(vreinterpret_cast_5)  # was memref.subview
                        vsubview_7 = tla_view_subview(v54)  # was memref.subview
                        if v65:
                            with tla.scope.simd():  # inline vf_0
                                vc0 = 0
                                vc8 = 8
                                vc1 = 1
                                vcst = 0.000000e+00
                                v0 = tla_mask_all(64)  # was ave.hir.pge
                                v1 = tla.simd.vdup(vcst)
                                # LIFT-GAP[scf.for]: scf.for %arg1 = %c0 to %c8 step %c1 {
                                # LIFT-GAP[memref.subview]: %subview = memref.subview v54[%arg1, 0] [1, 32] [1, 1] : memref<8x32xf32, #hivm.address_space<ub>> to memref<1x32xf32, strided<[32, 1], offset: ?>, #hivm.address_space<ub>>
                                # LIFT-GAP[ave.hir.pge]: %2 = ave.hir.pge <VL32> {mask_op_idx = 0 : i32} : vector<64xi1>
                                pass  # annotation.mark
                                vsubview_0 = tla_view_subview(vsubview)  # was memref.subview
                                tla.simd.vsts(vsubview_0, [vc0], v2, mask=v1)
                                return
                            tla.sync.set_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE2, 0)  # was hivm.hir.set_flag
                            tla.sync.wait_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE2, 0)  # was hivm.hir.wait_flag
                        # LIFT-GAP[unparsed]: } {hivm.unlikely_condition}
                        tla.sync.wait_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE2, 0)  # was hivm.hir.wait_flag
                        tla.copy(vsubview_6, vsubview_7) pad=vcst  # was hivm.hir.load (DMA)
                        tla.sync.set_flag(tla.sync.PIPE.MTE2, tla.sync.PIPE.V, 0)  # was hivm.hir.set_flag
                        v69 = ?  # pointer_cast
                        vsubview_8 = tla_view_subview(v69)  # was memref.subview
                        tla.sync.wait_flag(tla.sync.PIPE.MTE3, tla.sync.PIPE.V, 0)  # was hivm.hir.wait_flag
                        tla.sync.wait_flag(tla.sync.PIPE.MTE2, tla.sync.PIPE.V, 0)  # was hivm.hir.wait_flag
                        with tla.scope.simd():  # inline vf_0
                            vc136 = 136
                            vc1 = 1
                            vc8 = 8
                            vc0 = 0
                            # LIFT-GAP[scf.for]: scf.for %arg3 = %c0 to %c8 step %c1 {
                            vsubview = tla_view_subview(varg2, varg3)  # was memref.subview
                            # LIFT-GAP[memref.subview]: %subview_0 = memref.subview v54[%arg3, 0] [1, 32] [1, 1] : memref<8x32xf32, #hivm.address_space<ub>> to memref<1x32xf32, strided<[32, 1], offset: ?>, #hivm.address_space<ub>>
                            v0 = tla_mask_vl32(64)  # was ave.hir.pge
                            vsubview_1 = tla_view_subview(vsubview_0)  # was memref.subview
                            vres = tla.simd.vlds(v_NORM___subview_1__c0_, None)
                            # LIFT-GAP[ave.hir.scalar_broadcast]: %1 = ave.hir.scalar_broadcast vsubview_8 : f32 -> vector<64xf32>
                            v2 = tla_mask_all(64)  # was ave.hir.pge
                            v3 = tla.simd.vmul(vres, v1, mask=v2)
                            v4 = v0  # was builtin.unrealized_conversion_cast
                            pass  # annotation.mark
                            vsubview_2 = tla_view_subview(vsubview)  # was memref.subview
                            v5 = tla_mask_vl32(64)  # was ave.hir.pge
                            tla.simd.vsstb(v5, vsubview_2__c0, vc0_, mask=vc136)
                            return
                        tla.sync.set_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE3, 0)  # was hivm.hir.set_flag
                        tla.sync.set_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE2, 0)  # was hivm.hir.set_flag
                        vexpand_shape = tla_view_expand_shape(vsubview_8)  # was memref.expand_shape
                        pass  # annotation.mark
                        vcollapse_shape = tla_view_collapse_shape(vexpand_shape)  # was memref.collapse_shape
                        vcollapse_shape_9 = tla_view_collapse_shape(vsubview_4)  # was memref.collapse_shape
                        tla.sync.wait_flag(tla.sync.PIPE.S, tla.sync.PIPE.S, 0)  # was hivm.hir.sync_block_wait
                        tla.sync.wait_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE3, 0)  # was hivm.hir.wait_flag
                        tla.copy(vcollapse_shape, vcollapse_shape_9)  # was hivm.hir.copy (DMA)
                        tla.sync.set_flag(tla.sync.PIPE.MTE3, tla.sync.PIPE.V, 0)  # was hivm.hir.set_flag
                        tla.sync.barrier(tla.sync.PIPE.S)  # was hivm.hir.sync_block_set
                        v70 = (v45 + vc1_i64)
                        tla_scalar_gm_store(v70, valloca_0)  # LIFT-GAP[scalar-gm]
                        v71 = (v70 % vc2_i64)
                        v72 = v71
                        v73 = v72
                        v74 = vc1_i64 if v73 else vc2_i64
                        v75 = v72 + 1
                        v76 = v75
                        v77 = (v71 ? vc1_i64)
                        v78 = vc4352_i64 if v77 else vc32_i64
                        v79 = ?  # pointer_cast
                        v80 = vc4096_i64 if v77 else vc0_i64
                        v81 = ?  # pointer_cast
                        v82 = vc0_i64 if v77 else vc4096_i64
                        v83 = ?  # pointer_cast
                        pass  # annotation.mark
                        pass  # annotation.mark
                        vsubview_10 = tla_view_subview(v81, v8)  # was memref.subview
                        v84 = v21 * 128 + 32
                        vreinterpret_cast_11 = tla_view_reinterpret_cast(varg2)  # was memref.reinterpret_cast
                        vsubview_12 = tla_view_subview(vreinterpret_cast_11)  # was memref.subview
                        vsubview_13 = tla_view_subview(v79)  # was memref.subview
                        if v65:
                            with tla.scope.simd():  # inline vf_0
                                vc0 = 0
                                vc8 = 8
                                vc1 = 1
                                vcst = 0.000000e+00
                                v0 = tla_mask_all(64)  # was ave.hir.pge
                                v1 = tla.simd.vdup(vcst)
                                # LIFT-GAP[scf.for]: scf.for %arg1 = %c0 to %c8 step %c1 {
                                # LIFT-GAP[memref.subview]: %subview = memref.subview v79[%arg1, 0] [1, 32] [1, 1] : memref<8x32xf32, #hivm.address_space<ub>> to memref<1x32xf32, strided<[32, 1], offset: ?>, #hivm.address_space<ub>>
                                # LIFT-GAP[ave.hir.pge]: %2 = ave.hir.pge <VL32> {mask_op_idx = 0 : i32} : vector<64xi1>
                                pass  # annotation.mark
                                vsubview_0 = tla_view_subview(vsubview)  # was memref.subview
                                tla.simd.vsts(vsubview_0, [vc0], v2, mask=v1)
                                return
                            tla.sync.set_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE2, 0)  # was hivm.hir.set_flag
                            tla.sync.wait_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE2, 0)  # was hivm.hir.wait_flag
                        # LIFT-GAP[unparsed]: } {hivm.unlikely_condition}
                        tla.sync.wait_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE2, 0)  # was hivm.hir.wait_flag
                        tla.copy(vsubview_12, vsubview_13) pad=vcst  # was hivm.hir.load (DMA)
                        tla.sync.set_flag(tla.sync.PIPE.MTE2, tla.sync.PIPE.V, 0)  # was hivm.hir.set_flag
                        v85 = ?  # pointer_cast
                        vsubview_14 = tla_view_subview(v85)  # was memref.subview
                        tla.sync.wait_flag(tla.sync.PIPE.MTE3, tla.sync.PIPE.V, 0)  # was hivm.hir.wait_flag
                        tla.sync.wait_flag(tla.sync.PIPE.MTE2, tla.sync.PIPE.V, 0)  # was hivm.hir.wait_flag
                        with tla.scope.simd():  # inline vf_0
                            vc136 = 136
                            vc1 = 1
                            vc8 = 8
                            vc0 = 0
                            # LIFT-GAP[scf.for]: scf.for %arg3 = %c0 to %c8 step %c1 {
                            vsubview = tla_view_subview(varg2, varg3)  # was memref.subview
                            # LIFT-GAP[memref.subview]: %subview_0 = memref.subview v79[%arg3, 0] [1, 32] [1, 1] : memref<8x32xf32, #hivm.address_space<ub>> to memref<1x32xf32, strided<[32, 1], offset: ?>, #hivm.address_space<ub>>
                            v0 = tla_mask_vl32(64)  # was ave.hir.pge
                            vsubview_1 = tla_view_subview(vsubview_0)  # was memref.subview
                            vres = tla.simd.vlds(v_NORM___subview_1__c0_, None)
                            # LIFT-GAP[ave.hir.scalar_broadcast]: %1 = ave.hir.scalar_broadcast vsubview_14 : f32 -> vector<64xf32>
                            v2 = tla_mask_all(64)  # was ave.hir.pge
                            v3 = tla.simd.vmul(vres, v1, mask=v2)
                            v4 = v0  # was builtin.unrealized_conversion_cast
                            pass  # annotation.mark
                            vsubview_2 = tla_view_subview(vsubview)  # was memref.subview
                            v5 = tla_mask_vl32(64)  # was ave.hir.pge
                            tla.simd.vsstb(v5, vsubview_2__c0, vc0_, mask=vc136)
                            return
                        tla.sync.set_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE3, 0)  # was hivm.hir.set_flag
                        tla.sync.set_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE2, 0)  # was hivm.hir.set_flag
                        vexpand_shape_15 = tla_view_expand_shape(vsubview_14)  # was memref.expand_shape
                        pass  # annotation.mark
                        vcollapse_shape_16 = tla_view_collapse_shape(vexpand_shape_15)  # was memref.collapse_shape
                        vcollapse_shape_17 = tla_view_collapse_shape(vsubview_10)  # was memref.collapse_shape
                        tla.sync.wait_flag(tla.sync.PIPE.S, tla.sync.PIPE.S, 0)  # was hivm.hir.sync_block_wait
                        tla.sync.wait_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE3, 0)  # was hivm.hir.wait_flag
                        tla.copy(vcollapse_shape_16, vcollapse_shape_17)  # was hivm.hir.copy (DMA)
                        tla.sync.set_flag(tla.sync.PIPE.MTE3, tla.sync.PIPE.V, 0)  # was hivm.hir.set_flag
                        tla.sync.barrier(tla.sync.PIPE.S)  # was hivm.hir.sync_block_set
                        tla_scalar_gm_store(vc1_i32, valloca_3)  # LIFT-GAP[scalar-gm]
                        v86 = (v45 + vc2_i64)
                        tla_scalar_gm_store(v86, valloca_0)  # LIFT-GAP[scalar-gm]
                        for varg15 in range(vc2_i32, vc4_i32 + 1, vc1_i32):
                            v113 = tla_scalar_gm_load()  # LIFT-GAP[scalar-gm]
                            v114 = (v113 % vc2_i64)
                            v115 = v114
                            v116 = v115
                            v117 = vc1_i64 if v116 else vc2_i64
                            v118 = v115 + 1
                            v119 = v118
                            v120 = (v114 ? vc1_i64)
                            v121 = vc4352_i64 if v120 else vc32_i64
                            v122 = ?  # pointer_cast
                            v123 = vc4096_i64 if v120 else vc0_i64
                            v124 = ?  # pointer_cast
                            v125 = vc0_i64 if v120 else vc4096_i64
                            v126 = ?  # pointer_cast
                            pass  # annotation.mark
                            pass  # annotation.mark
                            vsubview_20 = tla_view_subview(v124, v8)  # was memref.subview
                            v127 = (varg15 * vc32_i32)
                            v128 = v127
                            v129 = v128 + v21 * 128
                            v130 = v128 + 32
                            vreinterpret_cast_21 = tla_view_reinterpret_cast(varg2)  # was memref.reinterpret_cast
                            v131 = max(v128, vc128)
                            v132 = min(v130, v131)
                            v133 = v132 - v128
                            v134 = min(v133, vc32)
                            v135 = max(v134, vc0)
                            v136 = (v135 ? vc32)
                            v137 = (v65 | v136)
                            vsubview_22 = tla_view_subview(vreinterpret_cast_21, v135)  # was memref.subview
                            vsubview_23 = tla_view_subview(v122, v135)  # was memref.subview
                            if v137:
                                with tla.scope.simd():  # inline vf_0
                                    vc0 = 0
                                    vc8 = 8
                                    vc1 = 1
                                    vcst = 0.000000e+00
                                    v0 = tla_mask_all(64)  # was ave.hir.pge
                                    v1 = tla.simd.vdup(vcst)
                                    # LIFT-GAP[scf.for]: scf.for %arg1 = %c0 to %c8 step %c1 {
                                    # LIFT-GAP[memref.subview]: %subview = memref.subview v122[%arg1, 0] [1, 32] [1, 1] : memref<8x32xf32, #hivm.address_space<ub>> to memref<1x32xf32, strided<[32, 1], offset: ?>, #hivm.address_space<ub>>
                                    # LIFT-GAP[ave.hir.pge]: %2 = ave.hir.pge <VL32> {mask_op_idx = 0 : i32} : vector<64xi1>
                                    pass  # annotation.mark
                                    vsubview_0 = tla_view_subview(vsubview)  # was memref.subview
                                    tla.simd.vsts(vsubview_0, [vc0], v2, mask=v1)
                                    return
                                tla.sync.set_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE2, 0)  # was hivm.hir.set_flag
                                tla.sync.wait_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE2, 0)  # was hivm.hir.wait_flag
                            # LIFT-GAP[unparsed]: } {hivm.unlikely_condition}
                            tla.sync.wait_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE2, 0)  # was hivm.hir.wait_flag
                            tla.copy(vsubview_22, vsubview_23) pad=vcst  # was hivm.hir.load (DMA)
                            tla.sync.set_flag(tla.sync.PIPE.MTE2, tla.sync.PIPE.V, 0)  # was hivm.hir.set_flag
                            v138 = ?  # pointer_cast
                            vsubview_24 = tla_view_subview(v138)  # was memref.subview
                            tla.sync.wait_flag(tla.sync.PIPE.MTE3, tla.sync.PIPE.V, 0)  # was hivm.hir.wait_flag
                            tla.sync.wait_flag(tla.sync.PIPE.MTE2, tla.sync.PIPE.V, 0)  # was hivm.hir.wait_flag
                            with tla.scope.simd():  # inline vf_0
                                vc136 = 136
                                vc1 = 1
                                vc8 = 8
                                vc0 = 0
                                # LIFT-GAP[scf.for]: scf.for %arg3 = %c0 to %c8 step %c1 {
                                vsubview = tla_view_subview(varg2, varg3)  # was memref.subview
                                # LIFT-GAP[memref.subview]: %subview_0 = memref.subview v122[%arg3, 0] [1, 32] [1, 1] : memref<8x32xf32, #hivm.address_space<ub>> to memref<1x32xf32, strided<[32, 1], offset: ?>, #hivm.address_space<ub>>
                                v0 = tla_mask_vl32(64)  # was ave.hir.pge
                                vsubview_1 = tla_view_subview(vsubview_0)  # was memref.subview
                                vres = tla.simd.vlds(v_NORM___subview_1__c0_, None)
                                # LIFT-GAP[ave.hir.scalar_broadcast]: %1 = ave.hir.scalar_broadcast vsubview_24 : f32 -> vector<64xf32>
                                v2 = tla_mask_all(64)  # was ave.hir.pge
                                v3 = tla.simd.vmul(vres, v1, mask=v2)
                                v4 = v0  # was builtin.unrealized_conversion_cast
                                pass  # annotation.mark
                                vsubview_2 = tla_view_subview(vsubview)  # was memref.subview
                                v5 = tla_mask_vl32(64)  # was ave.hir.pge
                                tla.simd.vsstb(v5, vsubview_2__c0, vc0_, mask=vc136)
                                return
                            tla.sync.set_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE3, 0)  # was hivm.hir.set_flag
                            tla.sync.set_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE2, 0)  # was hivm.hir.set_flag
                            vexpand_shape_25 = tla_view_expand_shape(vsubview_24)  # was memref.expand_shape
                            pass  # annotation.mark
                            vcollapse_shape_26 = tla_view_collapse_shape(vexpand_shape_25)  # was memref.collapse_shape
                            vcollapse_shape_27 = tla_view_collapse_shape(vsubview_20)  # was memref.collapse_shape
                            tla.sync.wait_flag(tla.sync.PIPE.S, tla.sync.PIPE.S, 0)  # was hivm.hir.sync_block_wait
                            tla.sync.wait_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE3, 0)  # was hivm.hir.wait_flag
                            tla.copy(vcollapse_shape_26, vcollapse_shape_27)  # was hivm.hir.copy (DMA)
                            tla.sync.set_flag(tla.sync.PIPE.MTE3, tla.sync.PIPE.V, 0)  # was hivm.hir.set_flag
                            tla.sync.barrier(tla.sync.PIPE.S)  # was hivm.hir.sync_block_set
                            v139 = tla_scalar_gm_load()  # LIFT-GAP[scalar-gm]
                            v140 = (v139 + vc1_i32)
                            tla_scalar_gm_store(v140, valloca_3)  # LIFT-GAP[scalar-gm]
                            v141 = (v113 + vc1_i64)
                            tla_scalar_gm_store(v141, valloca_0)  # LIFT-GAP[scalar-gm]
                        v87 = tla_scalar_gm_load()  # LIFT-GAP[scalar-gm]
                        v88 = (v87 % vc2_i64)
                        v89 = (v88 ? vc1_i64)
                        v90 = vc4096_i64 if v89 else vc0_i64
                        v91 = ?  # pointer_cast
                        v92 = vc0_i64 if v89 else vc4096_i64
                        v93 = ?  # pointer_cast
                        pass  # annotation.mark
                        pass  # annotation.mark
                        v94 = tla_scalar_gm_load()  # LIFT-GAP[scalar-gm]
                        v95 = (v94 + vc1_i32)
                        tla_scalar_gm_store(v95, valloca_3)  # LIFT-GAP[scalar-gm]
                        v96 = (v87 + vc1_i64)
                        tla_scalar_gm_store(v96, valloca_0)  # LIFT-GAP[scalar-gm]
                        v97 = (v96 % vc2_i64)
                        v98 = (v97 ? vc1_i64)
                        v99 = vc4096_i64 if v98 else vc0_i64
                        v100 = ?  # pointer_cast
                        v101 = vc0_i64 if v98 else vc4096_i64
                        v102 = ?  # pointer_cast
                        pass  # annotation.mark
                        pass  # annotation.mark
                        v103 = (v87 + vc2_i64)
                        tla_scalar_gm_store(v103, valloca_0)  # LIFT-GAP[scalar-gm]
                        v104 = ?  # pointer_cast
                        pass  # annotation.mark
                        v105 = v44
                        v106 = v105 + 16
                        v107 = max(v105, vc128)
                        v108 = min(v106, v107)
                        v109 = v108 - v105
                        vsubview_18 = tla_view_subview(v104, v109)  # was memref.subview
                        v110 = ?  # pointer_cast
                        with tla.scope.simd():  # inline vf_0
                            vc0 = 0
                            vc8 = 8
                            vc1 = 1
                            vcst = 0.000000e+00
                            v0 = tla_mask_all(64)  # was ave.hir.pge
                            v1 = tla.simd.vdup(vcst)
                            # LIFT-GAP[scf.for]: scf.for %arg1 = %c0 to %c8 step %c1 {
                            # LIFT-GAP[memref.subview]: %subview = memref.subview v110[%arg1, 0] [1, 16] [1, 1] : memref<8x16xf32, #hivm.address_space<ub>> to memref<1x16xf32, strided<[16, 1], offset: ?>, #hivm.address_space<ub>>
                            # LIFT-GAP[ave.hir.pge]: %2 = ave.hir.pge <VL16> {mask_op_idx = 0 : i32} : vector<64xi1>
                            pass  # annotation.mark
                            vsubview_0 = tla_view_subview(vsubview)  # was memref.subview
                            tla.simd.vsts(vsubview_0, [vc0], v2, mask=v1)
                            return
                        vsubview_19 = tla_view_subview(v110, v109)  # was memref.subview
                        tla.sync.wait_flag(tla.sync.PIPE.S, tla.sync.PIPE.S, 0)  # was hivm.hir.sync_block_wait
                        tla.copy(vsubview_18, vsubview_19)  # was hivm.hir.copy (DMA)
                        tla.sync.barrier(tla.sync.PIPE.S)  # was hivm.hir.sync_block_set
                        v111 = ?  # pointer_cast
                        with tla.scope.simd():  # inline vf_1
                            vc0 = 0
                            vc8 = 8
                            vc1 = 1
                            vcst = 0.000000e+00
                            v0 = tla_mask_all(64)  # was ave.hir.pge
                            v1 = tla.simd.vdup(vcst)
                            # LIFT-GAP[scf.for]: scf.for %arg2 = %c0 to %c8 step %c1 {
                            vsubview = tla_view_subview(varg1)  # was memref.subview
                            # LIFT-GAP[memref.subview]: %subview_0 = memref.subview v110[%arg2, 0] [1, 16] [1, 1] : memref<8x16xf32, #hivm.address_space<ub>> to memref<1x16xf32, strided<[16, 1], offset: ?>, #hivm.address_space<ub>>
                            v2 = tla_mask_vl16(64)  # was ave.hir.pge
                            vsubview_1 = tla_view_subview(vsubview_0)  # was memref.subview
                            vres = tla.simd.vlds(v_NORM___subview_1__c0_, None)
                            v3 = tla.simd.vsel(v2, vres, v1)
                            v4 = tla_mask_all(64)  # was ave.hir.pge
                            v5 = tla.simd.vadd(v3, v1, mask=v4__reductionOp_)
                            vsubview_2 = tla_view_subview(vsubview)  # was memref.subview
                            v6 = tla_mask_all(64)  # was ave.hir.pge
                            v7 = tla.simd.vreduce(v_add_, kind='sum')
                            v8 = v7  # was builtin.unrealized_conversion_cast
                            v9 = tla_mask_all(1)  # was ave.hir.pge
                            tla.simd.vsts(vsubview_2, [], v9, mask=v8__ave_unaligned_ub_access____ave_unaligned_ub_access__hivm_is_continuous_)
                            return
                        v112 = ?  # pointer_cast
                        with tla.scope.simd():  # inline vf_2
                            vc0 = 0
                            # LIFT-GAP[ave.hir.pge]: %0 = ave.hir.pge <VL8> {mask_op_idx = 0 : i32} : vector<64xi1>
                            pass  # annotation.mark
                            vres = tla.simd.vlds(v_NORM__varg14__c0_, None)
                            pass  # annotation.mark
                            vres_0 = tla.simd.vlds(v_NORM__v112__c0_, None)
                            pass  # annotation.mark
                            v1 = tla.simd.vadd(vres, vres_0, mask=v0)
                            pass  # annotation.mark
                            tla.simd.vsts(varg2, [vc0], v0, mask=v1)
                            return
                        # LIFT-GAP[scf.yield]: scf.yield %112 : memref<8xf32, #hivm.address_space<ub>>
                    tla.sync.wait_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE2, 1)  # was hivm.hir.wait_flag
                    tla.sync.wait_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE2, 2)  # was hivm.hir.wait_flag
                    tla.sync.wait_flag(tla.sync.PIPE.MTE3, tla.sync.PIPE.V, 0)  # was hivm.hir.wait_flag
                    vreinterpret_cast_1 = tla_view_reinterpret_cast(varg5)  # was memref.reinterpret_cast
                    v27 = max(v21, vc32)
                    v28 = min(v23, v27)
                    v29 = v28 - v21
                    v30 = (v29 ? vc16)
                    v31 = min(v8, v29)
                    v32 = -v31 + v28 - v21
                    v33 = min(v32, vc8)
                    vsubview = tla_view_subview(vreinterpret_cast_1)  # was memref.subview
                    vsubview_2 = tla_view_subview(v14)  # was memref.subview
                    if v30:
                        with tla.scope.simd():  # inline vf_3
                            vc0 = 0
                            vcst = 0.000000e+00
                            v0 = tla_mask_all(64)  # was ave.hir.pge
                            v1 = tla.simd.vdup(vcst)
                            # LIFT-GAP[ave.hir.pge]: %2 = ave.hir.pge <VL8> {mask_op_idx = 0 : i32} : vector<64xi1>
                            pass  # annotation.mark
                            tla.simd.vsts(vv14__c0_, None, v2, mask=v1)
                            return
                        tla.sync.set_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE2, 0)  # was hivm.hir.set_flag
                        tla.sync.wait_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE2, 0)  # was hivm.hir.wait_flag
                    # LIFT-GAP[unparsed]: } {hivm.unlikely_condition}
                    tla.sync.wait_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE2, 0)  # was hivm.hir.wait_flag
                    tla.copy(vsubview, vsubview_2) pad=vcst  # was hivm.hir.load (DMA)
                    tla.sync.set_flag(tla.sync.PIPE.MTE2, tla.sync.PIPE.V, 0)  # was hivm.hir.set_flag
                    tla.sync.wait_flag(tla.sync.PIPE.MTE2, tla.sync.PIPE.V, 0)  # was hivm.hir.wait_flag
                    with tla.scope.simd():  # inline vf_4
                        vc0 = 0
                        # LIFT-GAP[ave.hir.pge]: %0 = ave.hir.pge <VL8> {mask_op_idx = 0 : i32} : vector<64xi1>
                        pass  # annotation.mark
                        vres = tla.simd.vlds(v_NORM__v26__c0_, None)
                        pass  # annotation.mark
                        vres_0 = tla.simd.vlds(v_NORM__v14__c0_, None)
                        pass  # annotation.mark
                        v1 = tla.simd.vadd(vres, vres_0, mask=v0)
                        pass  # annotation.mark
                        tla.simd.vsts(varg2, [vc0], v0, mask=v1)
                        return
                    v34 = v22
                    v35 = v29
                    v36 = max(v35, vc0_i64)
                    v37 = min(v36, vc16_i64)
                    v38 = v8
                    v39 = (v38 * vc3_i64)
                    v40 = (v34 + v39)
                    v41 = (v37 - v38)
                    v42 = min(v41, vc8_i64)
                    v43 = max(v42, vc0_i64)
                    tla.simd.vsstb(varg6, v14, 3)  # was hivm.hir.stride_store
                    tla.sync.set_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE2, 0)  # was hivm.hir.set_flag
                tla.sync_set_ctrl(...)  # was hivm.hir.set_ctrl: true at ctrl[60]
                v19 = (v10 + vc1_i64)
                tla_scalar_gm_store(v19, valloca)  # LIFT-GAP[scalar-gm]
            # LIFT-GAP[unparsed]: } {autoblockify.subloop}
            tla.sync.wait_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE2, 3)  # was hivm.hir.wait_flag
            tla.sync.wait_flag(tla.sync.PIPE.V, tla.sync.PIPE.MTE2, 4)  # was hivm.hir.wait_flag
            tla.sync.wait_flag(tla.sync.PIPE.S, tla.sync.PIPE.S, 0)  # was hivm.hir.sync_block_wait
            tla.sync.wait_flag(tla.sync.PIPE.S, tla.sync.PIPE.S, 0)  # was hivm.hir.sync_block_wait
            tla.sync.barrier(tla.sync.PIPE.ALL)  # was hivm.hir.pipe_barrier
            return

