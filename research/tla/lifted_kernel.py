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
def n6_pd1972_combination_kernel(arg0, arg1, arg2, arg3, arg4, arg5, arg6, arg7, arg8, arg9, arg10, arg11):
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
            valloca = vc0_i64  # scalar bookkeeping (was memref.alloca)
            valloca = vc0_i64
            v0 = tla.alloc_buffer([1, 1, 16, 16], tl.float32, space="l0c")  # pointer_cast(vc0_i64; offset-view approximated)
            pass  # annotation.mark
            v1 = tla.alloc_buffer([1, 1, 16, 16], tl.float32, space="l0c")  # pointer_cast(vc1024_i64; offset-view approximated)
            pass  # annotation.mark
            valloca_0 = vc0_i64  # scalar bookkeeping (was memref.alloca)
            valloca_0 = vc0_i64
            v2 = (arg9 * arg10)
            v3 = (v2 * arg11)
            pass  # annotation.mark
            v4 = 0
            v5 = v4
            tla.sync.barrier(tla.sync.PIPE.S)  # was hivm.hir.sync_block_set
            tla.sync.barrier(tla.sync.PIPE.S)  # was hivm.hir.sync_block_set
            tla.sync.set_flag(tla.sync.PIPE.PIPE_M, tla.sync.PIPE.PIPE_MTE1, 0)  # was hivm.hir.set_flag
            tla.sync.set_flag(tla.sync.PIPE.PIPE_M, tla.sync.PIPE.PIPE_MTE1, 1)  # was hivm.hir.set_flag
            for arg12 in range(v5, v3 + 1, vc28_i32):
                pass  # was hivm.hir.set_ctrl: false at ctrl[60]
                pass  # was hivm.hir.set_ctrl: true at ctrl[48]
                v6 = (arg12 % arg9)
                v7 = (v6 < arg8)
                if v7:
                    tla.sync.set_flag(tla.sync.PIPE.PIPE_MTE1, tla.sync.PIPE.PIPE_MTE2, 1)  # was hivm.hir.set_flag
                    tla.sync.set_flag(tla.sync.PIPE.PIPE_MTE1, tla.sync.PIPE.PIPE_MTE2, 2)  # was hivm.hir.set_flag
                    tla.sync.set_flag(tla.sync.PIPE.PIPE_FIX, tla.sync.PIPE.PIPE_M, 0)  # was hivm.hir.set_flag
                    tla.sync.set_flag(tla.sync.PIPE.PIPE_FIX, tla.sync.PIPE.PIPE_M, 1)  # was hivm.hir.set_flag
                    for arg13 in range(vc0_i32, vc8_i32 + 1, vc1_i32):
                        v8 = valloca
                        v9 = (v8 % vc2_i64)
                        v10 = v9
                        v11 = (v9 < vc1_i64)
                        v12 = v1  # buffer select (static choice of v1/v0)
                        v13 = v10
                        v14 = (v13 ^ vtrue)
                        v15 = v14
                        v16 = (arg13 * vc16_i32)
                        valloca_1 = vc0_i32  # scalar bookkeeping (was memref.alloca)
                        valloca_1 = vc0_i32
                        tla.sync.wait_flag(tla.sync.PIPE.PIPE_FIX, tla.sync.PIPE.PIPE_M, 0)  # was hivm.hir.wait_flag
                        v17 = valloca_0
                        v18 = (v17 % vc2_i64)
                        v19 = (v18 < vc1_i64)
                        v20 = vc4096_i64 if v19 else vc0_i64
                        v21 = tla.alloc_buffer([4, 1, 16, 8], tl.float32, space="l1")  # pointer_cast(v20; offset-view approximated)
                        v22 = vc0_i64 if v19 else vc4096_i64
                        v23 = tla.alloc_buffer([4, 1, 16, 8], tl.float32, space="l1")  # pointer_cast(v22; offset-view approximated)
                        pass  # annotation.mark
                        pass  # annotation.mark
                        pass  # annotation.mark
                        v24 = (v17 + vc1_i64)
                        valloca_0 = v24
                        v25 = (v24 % vc2_i64)
                        v26 = v25
                        v27 = v26
                        v28 = vc1_i64 if v27 else vc2_i64
                        v29 = ((v26 - ((v26 + 1) // 2) * 2 + 2))
                        v30 = v29
                        v31 = (v25 < vc1_i64)
                        v32 = vc6144_i64 if v31 else vc2048_i64
                        v33 = tla.alloc_buffer([2, 2, 16, 8], tl.float32, space="l1")  # pointer_cast(v32; offset-view approximated)
                        v34 = vc4096_i64 if v31 else vc0_i64
                        v35 = tla.alloc_buffer([4, 1, 16, 8], tl.float32, space="l1")  # pointer_cast(v34; offset-view approximated)
                        v36 = vc0_i64 if v31 else vc4096_i64
                        v37 = tla.alloc_buffer([4, 1, 16, 8], tl.float32, space="l1")  # pointer_cast(v36; offset-view approximated)
                        pass  # annotation.mark
                        pass  # annotation.mark
                        pass  # annotation.mark
                        v38 = v16
                        vreinterpret_cast = tla.view(arg4, shape=[32, 16], strides=[128, 1], offsets=[0, v38], space="gm")
                        v39 = ((v38 + 16))
                        v40 = max(v38, vc128)
                        v41 = min(v39, v40)
                        v42 = ((v41 - v38))
                        v43 = min(v42, vc16)
                        v44 = max(v43, vc0)
                        v45 = (v44 < vc16)
                        vsubview = tla.subview(vreinterpret_cast, offsets=[0, 0], sizes=[32, 16])
                        vcast = vsubview  # was memref.cast
                        v46 = ((v44 // 8))
                        vsubview_2 = tla.subview(v33, offsets=[0, 0, 0, 0], sizes=[2, 2, 16, 8])
                        vcast_3 = vsubview_2  # was memref.cast
                        if v45:
                            tla.sync.set_flag(tla.sync.PIPE.PIPE_MTE1, tla.sync.PIPE.PIPE_MTE2, 0)  # was hivm.hir.set_flag
                            vcollapse_shape = tla.reshape(v33, shape=[512])  # was memref.collapse_shape (contiguous re-interpretation)
                            tla.sync.wait_flag(tla.sync.PIPE.PIPE_MTE1, tla.sync.PIPE.PIPE_MTE2, 0)  # was hivm.hir.wait_flag
                            tla.simd.vdup(vcst, tl.float32)  # was hivm.hir.vbrc
                            tla.sync.barrier(tla.sync.PIPE.PIPE_MTE2)  # was hivm.hir.pipe_barrier
                        # LIFT-GAP[unparsed]: } {hivm.unlikely_condition}
                        tla.sync.wait_flag(tla.sync.PIPE.PIPE_MTE1, tla.sync.PIPE.PIPE_MTE2, 0)  # was hivm.hir.wait_flag
                        tla.copy(vcast, vcast_3)  # was hivm.hir.nd2nz (nd2nz)
                        tla.sync.set_flag(tla.sync.PIPE.PIPE_MTE2, tla.sync.PIPE.PIPE_MTE1, 0)  # was hivm.hir.set_flag
                        tla.sync.wait_flag(tla.sync.PIPE.S, tla.sync.PIPE.S, 0)  # was hivm.hir.sync_block_wait
                        tla.cube.mmad(v37, v33, v12, clear_accum=vtrue)  # was hivm.hir.mmadL1 (cube matmul)
                        tla.sync.barrier(tla.sync.PIPE.S)  # was hivm.hir.sync_block_set
                        valloca_1 = vc1_i32
                        v47 = (v17 + vc2_i64)
                        valloca_0 = v47
                        for arg14 in range(vc2_i32, vc4_i32 + 1, vc1_i32):
                            v76 = (arg14 - vc1_i32)
                            v77 = valloca_0
                            v78 = (v77 % vc2_i64)
                            v79 = v78
                            v80 = v79
                            v81 = vc1_i64 if v80 else vc2_i64
                            v82 = ((v79 - ((v79 + 1) // 2) * 2 + 2))
                            v83 = v82
                            v84 = (v78 < vc1_i64)
                            v85 = vc6144_i64 if v84 else vc2048_i64
                            v86 = tla.alloc_buffer([2, 2, 16, 8], tl.float32, space="l1")  # pointer_cast(v85; offset-view approximated)
                            v87 = vc4096_i64 if v84 else vc0_i64
                            v88 = tla.alloc_buffer([4, 1, 16, 8], tl.float32, space="l1")  # pointer_cast(v87; offset-view approximated)
                            v89 = vc0_i64 if v84 else vc4096_i64
                            v90 = tla.alloc_buffer([4, 1, 16, 8], tl.float32, space="l1")  # pointer_cast(v89; offset-view approximated)
                            pass  # annotation.mark
                            pass  # annotation.mark
                            pass  # annotation.mark
                            v91 = (v76 * vc32_i32)
                            v92 = v91
                            v93 = ((v92 + 32))
                            v94 = max(v92, vc128)
                            v95 = min(v93, v94)
                            v96 = ((v95 - v92))
                            v97 = min(v96, vc32)
                            v98 = max(v97, vc0)
                            v99 = (v98 < vc32)
                            v100 = ((v38 + v92 * 128))
                            vreinterpret_cast_9 = tla.view(arg4, shape=[32, 16], strides=[128, 1], offsets=[0, v100], space="gm")
                            v101 = (v99 | v45)
                            vsubview_10 = tla.subview(vreinterpret_cast_9, offsets=[0, 0], sizes=[32, 16])
                            v102 = ((v98 // 16))
                            vsubview_11 = tla.subview(v86, offsets=[0, 0, 0, 0], sizes=[2, 2, 16, 8])
                            if v101:
                                tla.sync.set_flag(tla.sync.PIPE.PIPE_MTE1, tla.sync.PIPE.PIPE_MTE2, 0)  # was hivm.hir.set_flag
                                vcollapse_shape = tla.reshape(v86, shape=[512])  # was memref.collapse_shape (contiguous re-interpretation)
                                tla.sync.wait_flag(tla.sync.PIPE.PIPE_MTE1, tla.sync.PIPE.PIPE_MTE2, 0)  # was hivm.hir.wait_flag
                                tla.simd.vdup(vcst, tl.float32)  # was hivm.hir.vbrc
                                tla.sync.barrier(tla.sync.PIPE.PIPE_MTE2)  # was hivm.hir.pipe_barrier
                            # LIFT-GAP[unparsed]: } {hivm.unlikely_condition}
                            tla.sync.wait_flag(tla.sync.PIPE.PIPE_MTE1, tla.sync.PIPE.PIPE_MTE2, 0)  # was hivm.hir.wait_flag
                            tla.copy(vsubview_10, vsubview_11)  # was hivm.hir.nd2nz (nd2nz)
                            tla.sync.set_flag(tla.sync.PIPE.PIPE_MTE2, tla.sync.PIPE.PIPE_MTE1, 0)  # was hivm.hir.set_flag
                            v103 = valloca_1
                            v104 = (v103 < vc0_i32)
                            tla.sync.wait_flag(tla.sync.PIPE.S, tla.sync.PIPE.S, 0)  # was hivm.hir.sync_block_wait
                            tla.cube.mmad(v90, v86, v12, clear_accum=v104)  # was hivm.hir.mmadL1 (cube matmul)
                            tla.sync.barrier(tla.sync.PIPE.S)  # was hivm.hir.sync_block_set
                            v105 = (v103 + vc1_i32)
                            valloca_1 = v105
                            v106 = (v77 + vc1_i64)
                            valloca_0 = v106
                        v48 = valloca_0
                        v49 = (v48 % vc2_i64)
                        v50 = v49
                        v51 = v50
                        v52 = vc1_i64 if v51 else vc2_i64
                        v53 = ((v50 - ((v50 + 1) // 2) * 2 + 2))
                        v54 = v53
                        v55 = (v49 < vc1_i64)
                        v56 = vc6144_i64 if v55 else vc2048_i64
                        v57 = tla.alloc_buffer([2, 2, 16, 8], tl.float32, space="l1")  # pointer_cast(v56; offset-view approximated)
                        v58 = vc4096_i64 if v55 else vc0_i64
                        v59 = tla.alloc_buffer([4, 1, 16, 8], tl.float32, space="l1")  # pointer_cast(v58; offset-view approximated)
                        v60 = vc0_i64 if v55 else vc4096_i64
                        v61 = tla.alloc_buffer([4, 1, 16, 8], tl.float32, space="l1")  # pointer_cast(v60; offset-view approximated)
                        pass  # annotation.mark
                        pass  # annotation.mark
                        v62 = ((v38 + 12288))
                        vreinterpret_cast_4 = tla.view(arg4, shape=[32, 16], strides=[128, 1], offsets=[0, v62], space="gm")
                        vsubview_5 = tla.subview(vreinterpret_cast_4, offsets=[0, 0], sizes=[32, 16])
                        vcast_6 = vsubview_5  # was memref.cast
                        vsubview_7 = tla.subview(v57, offsets=[0, 0, 0, 0], sizes=[2, 2, 16, 8])
                        vcast_8 = vsubview_7  # was memref.cast
                        if v45:
                            tla.sync.set_flag(tla.sync.PIPE.PIPE_MTE1, tla.sync.PIPE.PIPE_MTE2, 0)  # was hivm.hir.set_flag
                            vcollapse_shape = tla.reshape(v57, shape=[512])  # was memref.collapse_shape (contiguous re-interpretation)
                            tla.sync.wait_flag(tla.sync.PIPE.PIPE_MTE1, tla.sync.PIPE.PIPE_MTE2, 0)  # was hivm.hir.wait_flag
                            tla.simd.vdup(vcst, tl.float32)  # was hivm.hir.vbrc
                            tla.sync.barrier(tla.sync.PIPE.PIPE_MTE2)  # was hivm.hir.pipe_barrier
                        # LIFT-GAP[unparsed]: } {hivm.unlikely_condition}
                        tla.sync.wait_flag(tla.sync.PIPE.PIPE_MTE1, tla.sync.PIPE.PIPE_MTE2, 0)  # was hivm.hir.wait_flag
                        tla.copy(vcast_6, vcast_8)  # was hivm.hir.nd2nz (nd2nz)
                        tla.sync.set_flag(tla.sync.PIPE.PIPE_MTE2, tla.sync.PIPE.PIPE_MTE1, 0)  # was hivm.hir.set_flag
                        v63 = valloca_1
                        v64 = (v63 < vc0_i32)
                        tla.sync.wait_flag(tla.sync.PIPE.S, tla.sync.PIPE.S, 0)  # was hivm.hir.sync_block_wait
                        tla.cube.mmad(v61, v57, v12, clear_accum=v64)  # was hivm.hir.mmadL1 (cube matmul)
                        tla.sync.barrier(tla.sync.PIPE.S)  # was hivm.hir.sync_block_set
                        v65 = (v63 + vc1_i32)
                        valloca_1 = v65
                        v66 = (v48 + vc1_i64)
                        valloca_0 = v66
                        v67 = (v66 % vc2_i64)
                        v68 = (v67 < vc1_i64)
                        v69 = vc4096_i64 if v68 else vc0_i64
                        v70 = tla.alloc_buffer([4, 1, 16, 8], tl.float32, space="l1")  # pointer_cast(v69; offset-view approximated)
                        v71 = vc0_i64 if v68 else vc4096_i64
                        v72 = tla.alloc_buffer([4, 1, 16, 8], tl.float32, space="l1")  # pointer_cast(v71; offset-view approximated)
                        pass  # annotation.mark
                        pass  # annotation.mark
                        v73 = (v48 + vc2_i64)
                        valloca_0 = v73
                        tla.sync.set_flag(tla.sync.PIPE.PIPE_M, tla.sync.PIPE.PIPE_FIX, 0)  # was hivm.hir.set_flag
                        v74 = tla.alloc_buffer([8, 16], tl.float32, space="ub")  # pointer_cast(vc3232_i64; offset-view approximated)
                        pass  # annotation.mark
                        tla.sync.wait_flag(tla.sync.PIPE.S, tla.sync.PIPE.S, 0)  # was hivm.hir.sync_block_wait
                        tla.sync.wait_flag(tla.sync.PIPE.PIPE_M, tla.sync.PIPE.PIPE_FIX, 0)  # was hivm.hir.wait_flag
                        tla.sync.barrier(tla.sync.PIPE.PIPE_FIX)  # was hivm.hir.pipe_barrier
                        pass  # LIFT-GAP[hivm.hir.fixpipe]: hivm.hir.fixpipe {dma_mode = #hivm.dma_mode<nz2nd>} ins(%12 : memref<1x1x16x16xf32, #hivm.
                        tla.sync.set_flag(tla.sync.PIPE.PIPE_FIX, tla.sync.PIPE.PIPE_M, 0)  # was hivm.hir.set_flag
                        tla.sync.barrier(tla.sync.PIPE.S)  # was hivm.hir.sync_block_set
                        v75 = (v8 + vc1_i64)
                        valloca = v75
                    tla.sync.wait_flag(tla.sync.PIPE.PIPE_FIX, tla.sync.PIPE.PIPE_M, 0)  # was hivm.hir.wait_flag
                    tla.sync.wait_flag(tla.sync.PIPE.PIPE_FIX, tla.sync.PIPE.PIPE_M, 1)  # was hivm.hir.wait_flag
                    tla.sync.wait_flag(tla.sync.PIPE.PIPE_MTE1, tla.sync.PIPE.PIPE_MTE2, 1)  # was hivm.hir.wait_flag
                    tla.sync.wait_flag(tla.sync.PIPE.PIPE_MTE1, tla.sync.PIPE.PIPE_MTE2, 2)  # was hivm.hir.wait_flag
                pass  # was hivm.hir.set_ctrl: true at ctrl[60]
            # LIFT-GAP[unparsed]: } {autoblockify.subloop}
            tla.sync.wait_flag(tla.sync.PIPE.PIPE_M, tla.sync.PIPE.PIPE_MTE1, 0)  # was hivm.hir.wait_flag
            tla.sync.wait_flag(tla.sync.PIPE.PIPE_M, tla.sync.PIPE.PIPE_MTE1, 1)  # was hivm.hir.wait_flag
            tla.sync.wait_flag(tla.sync.PIPE.S, tla.sync.PIPE.S, 0)  # was hivm.hir.sync_block_wait
            tla.sync.barrier(tla.sync.PIPE.PIPE_ALL)  # was hivm.hir.pipe_barrier
            pass  # early return elided (triton constraint)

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
            valloca = vc0_i64  # scalar bookkeeping (was memref.alloca)
            valloca = vc0_i64
            v0 = tla.alloc_buffer([8], tl.float32, space="ub")  # pointer_cast(vc4320_i64; offset-view approximated)
            pass  # annotation.mark
            v1 = tla.alloc_buffer([8], tl.float32, space="ub")  # pointer_cast(vc5376_i64; offset-view approximated)
            pass  # annotation.mark
            valloca_0 = vc0_i64  # scalar bookkeeping (was memref.alloca)
            valloca_0 = vc0_i64
            v2 = (arg9 * arg10)
            v3 = (v2 * arg11)
            v4 = 0
            v5 = v4
            v6 = 0
            v7 = v6
            v8 = ((v7 * 8))
            pass  # annotation.mark
            v9 = tla.alloc_buffer([8], tl.float32, space="ub")  # pointer_cast(vc0_i64; offset-view approximated)
            # LIFT-GAP[call]: call @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_5(%9) {hivm.vector_function, no_inline} : (memref<8xf32, #hivm.address_space<ub>>) -> ()
            tla.sync.barrier(tla.sync.PIPE.S)  # was hivm.hir.sync_block_set
            tla.sync.set_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE2, 3)  # was hivm.hir.set_flag
            tla.sync.set_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE2, 4)  # was hivm.hir.set_flag
            for arg12 in range(v5, v3 + 1, vc28_i32):
                v10 = valloca
                v11 = (v10 % vc2_i64)
                v12 = v11
                v13 = (v11 < vc1_i64)
                v14 = v1  # buffer select (static choice of v1/v0)
                v15 = v12
                v16 = vc3_i64 if v15 else vc4_i64
                pass  # was hivm.hir.set_ctrl: false at ctrl[60]
                pass  # was hivm.hir.set_ctrl: true at ctrl[48]
                v17 = (arg12 % arg9)
                v18 = (v17 < arg8)
                if v18:
                    v20 = (v17 * vc16_i32)
                    v21 = v20
                    v22 = ((v21 * 3))
                    v23 = ((v21 + 16))
                    vreinterpret_cast = tla.view(arg3, shape=[1], strides=[1], offsets=[0], space="gm")
                    v24 = tla.simd.vlds(vreinterpret_cast[0])
                    v25 = tla.alloc_buffer([8], tl.float32, space="ub")  # pointer_cast(vc4288_i64; offset-view approximated)
                    vtmp1 = tla.simd.vlds(v9[0])
                    tla.simd.vsts(v25[0], vtmp1)  # pad-note; was hivm.hir.copy (UB copy)
                    tla.sync.set_flag(tla.sync.PIPE.PIPE_MTE3, tla.sync.PIPE.PIPE_V, 0)  # was hivm.hir.set_flag
                    tla.sync.set_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE2, 1)  # was hivm.hir.set_flag
                    tla.sync.set_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE2, 2)  # was hivm.hir.set_flag
                    arg14 = 25
                    for arg13 in range(vc0_i32, vc8_i32 + 1, vc1_i32):
                        v44 = (arg13 * vc16_i32)
                        valloca_3 = vc0_i32  # scalar bookkeeping (was memref.alloca)
                        valloca_3 = vc0_i32
                        v45 = valloca_0
                        v46 = (v45 % vc2_i64)
                        v47 = v46
                        v48 = v47
                        v49 = vc1_i64 if v48 else vc2_i64
                        v50 = ((v47 + 1))
                        v51 = v50
                        v52 = (v46 < vc1_i64)
                        v53 = vc4352_i64 if v52 else vc32_i64
                        v54 = tla.alloc_buffer([8, 32], tl.float32, space="ub")  # pointer_cast(v53; offset-view approximated)
                        v55 = vc4096_i64 if v52 else vc0_i64
                        v56 = tla.alloc_buffer([4, 1, 16, 8], tl.float32, space="l1")  # pointer_cast(v55; offset-view approximated)
                        v57 = vc0_i64 if v52 else vc4096_i64
                        v58 = tla.alloc_buffer([4, 1, 16, 8], tl.float32, space="l1")  # pointer_cast(v57; offset-view approximated)
                        pass  # annotation.mark
                        pass  # annotation.mark
                        vsubview_4 = tla.subview(v56, offsets=[0, 0, v8, 0], sizes=[4, 1, 8, 8])
                        v59 = ((v21 * 128))
                        vreinterpret_cast_5 = tla.view(arg2, shape=[16, 32], strides=[128, 1], offsets=[0, v59], space="gm")
                        v60 = max(v21, vc32)
                        v61 = min(v23, v60)
                        v62 = ((v61 - v21))
                        v63 = min(v62, vc16)
                        v64 = max(v63, vc0)
                        v65 = (v64 < vc16)
                        v66 = min(v8, v64)
                        v67 = ((v64 - v66))
                        v68 = min(v67, vc8)
                        vsubview_6 = tla.subview(vreinterpret_cast_5, offsets=[v8, 0], sizes=[8, 32])
                        vsubview_7 = tla.subview(v54, offsets=[0, 0], sizes=[8, 32])
                        if v65:
                            with tla.scope.simd():  # inline vf_0
                                vvf1_c0 = 0
                                vvf1_c8 = 8
                                vvf1_c1 = 1
                                vvf1_cst = 0.000000e+00
                                vvf1_0 = None  # was ave.hir.pge <ALL> over 64 lanes
                                vvf1_1 = tla.simd.vdup(vvf1_cst, tl.float32)
                                for vvf1_arg1 in range(vvf1_c0, vvf1_c8 + 1, vvf1_c1):
                                    vvf1_subview = tla.subview(v54, offsets=[vvf1_arg1, 0], sizes=[1, 32])
                                    vvf1_2 = None  # was ave.hir.pge <VL32> over 64 lanes
                                    pass  # annotation.mark
                                    vtmp2 = tla.subview(vvf1_subview, offsets=[0, 0], sizes=[1, 32])
                                    vvf1_subview_0 = tla.reshape(vtmp2, shape=[32])  # was memref.subview (rank drop)
                                    tla.simd.vsts(vvf1_subview_0, [vvf1_c0], vvf1_1, mask=vvf1_2)
                                pass  # early return elided (triton constraint)
                            tla.sync.set_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE2, 0)  # was hivm.hir.set_flag
                            tla.sync.wait_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE2, 0)  # was hivm.hir.wait_flag
                        # LIFT-GAP[unparsed]: } {hivm.unlikely_condition}
                        tla.sync.wait_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE2, 0)  # was hivm.hir.wait_flag
                        tla.copy(vsubview_6, vsubview_7)  # pad-note pad=vcst; was hivm.hir.load (DMA)
                        tla.sync.set_flag(tla.sync.PIPE.PIPE_MTE2, tla.sync.PIPE.PIPE_V, 0)  # was hivm.hir.set_flag
                        v69 = tla.alloc_buffer([4, 17, 8, 1], tl.float32, space="ub")  # pointer_cast(vc1056_i64; offset-view approximated)
                        vtmp3 = tla.subview(v69, offsets=[0, 0, 0, 0], sizes=[4, 8, 8, 1])
                        vsubview_8 = tla.reshape(vtmp3, shape=[4, 8, 8])  # was memref.subview (rank drop)
                        tla.sync.wait_flag(tla.sync.PIPE.PIPE_MTE3, tla.sync.PIPE.PIPE_V, 0)  # was hivm.hir.wait_flag
                        tla.sync.wait_flag(tla.sync.PIPE.PIPE_MTE2, tla.sync.PIPE.PIPE_V, 0)  # was hivm.hir.wait_flag
                        with tla.scope.simd():  # inline vf_0
                            vvf2_c136 = 136
                            vvf2_c1 = 1
                            vvf2_c8 = 8
                            vvf2_c0 = 0
                            for vvf2_arg3 in range(vvf2_c0, vvf2_c8 + 1, vvf2_c1):
                                vvf2_subview = tla.subview(vsubview_8, offsets=[0, vvf2_arg3, 0], sizes=[4, 1, 8])
                                vvf2_subview_0 = tla.subview(v54, offsets=[vvf2_arg3, 0], sizes=[1, 32])
                                vvf2_0 = None  # was ave.hir.pge <VL32> over 64 lanes
                                vtmp4 = tla.subview(vvf2_subview_0, offsets=[0, 0], sizes=[1, 32])
                                vvf2_subview_1 = tla.reshape(vtmp4, shape=[32])  # was memref.subview (rank drop)
                                vvf2_res = tla.simd.vlds(v_NORM___vf2_subview_1__vf2_c0_, None)
                                # LIFT-GAP[ave.hir.scalar_broadcast]: %vf2_1 = ave.hir.scalar_broadcast v24 : f32 -> vector<64xf32>
                                vvf2_2 = None  # was ave.hir.pge <ALL> over 64 lanes
                                vvf2_3 = tla.simd.vmul(vvf2_res, vvf2_1, mask=vvf2_2)
                                vvf2_4 = vvf2_0  # was builtin.unrealized_conversion_cast
                                pass  # annotation.mark
                                vtmp5 = tla.subview(vvf2_subview, offsets=[0, 0, 0], sizes=[4, 1, 8])
                                vvf2_subview_2 = tla.reshape(vtmp5, shape=[4, 8])  # was memref.subview (rank drop)
                                vvf2_5 = None  # was ave.hir.pge <VL32> over 64 lanes
                                tla.simd.vsstb(vvf2_5, vvf2_subview_2__vf2_c0, vvf2_c0_, mask=vvf2_c136)
                            pass  # early return elided (triton constraint)
                        tla.sync.set_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE3, 0)  # was hivm.hir.set_flag
                        tla.sync.set_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE2, 0)  # was hivm.hir.set_flag
                        vexpand_shape = tla.reshape(vsubview_8, shape=[4, 1, 8, 8])  # was memref.expand_shape (contiguous re-interpretation)
                        pass  # annotation.mark
                        vcollapse_shape = tla.reshape(vexpand_shape, shape=[4, 64])  # was memref.collapse_shape (contiguous re-interpretation)
                        vcollapse_shape_9 = tla.reshape(vsubview_4, shape=[4, 64])  # was memref.collapse_shape (contiguous re-interpretation)
                        tla.sync.wait_flag(tla.sync.PIPE.S, tla.sync.PIPE.S, 0)  # was hivm.hir.sync_block_wait
                        tla.sync.wait_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE3, 0)  # was hivm.hir.wait_flag
                        tla.copy(vcollapse_shape, vcollapse_shape_9)  # pad-note; was hivm.hir.copy (DMA)
                        tla.sync.set_flag(tla.sync.PIPE.PIPE_MTE3, tla.sync.PIPE.PIPE_V, 0)  # was hivm.hir.set_flag
                        tla.sync.barrier(tla.sync.PIPE.S)  # was hivm.hir.sync_block_set
                        v70 = (v45 + vc1_i64)
                        valloca_0 = v70
                        v71 = (v70 % vc2_i64)
                        v72 = v71
                        v73 = v72
                        v74 = vc1_i64 if v73 else vc2_i64
                        v75 = ((v72 + 1))
                        v76 = v75
                        v77 = (v71 < vc1_i64)
                        v78 = vc4352_i64 if v77 else vc32_i64
                        v79 = tla.alloc_buffer([8, 32], tl.float32, space="ub")  # pointer_cast(v78; offset-view approximated)
                        v80 = vc4096_i64 if v77 else vc0_i64
                        v81 = tla.alloc_buffer([4, 1, 16, 8], tl.float32, space="l1")  # pointer_cast(v80; offset-view approximated)
                        v82 = vc0_i64 if v77 else vc4096_i64
                        v83 = tla.alloc_buffer([4, 1, 16, 8], tl.float32, space="l1")  # pointer_cast(v82; offset-view approximated)
                        pass  # annotation.mark
                        pass  # annotation.mark
                        vsubview_10 = tla.subview(v81, offsets=[0, 0, v8, 0], sizes=[4, 1, 8, 8])
                        v84 = ((v21 * 128 + 32))
                        vreinterpret_cast_11 = tla.view(arg2, shape=[16, 32], strides=[128, 1], offsets=[0, v84], space="gm")
                        vsubview_12 = tla.subview(vreinterpret_cast_11, offsets=[v8, 0], sizes=[8, 32])
                        vsubview_13 = tla.subview(v79, offsets=[0, 0], sizes=[8, 32])
                        if v65:
                            with tla.scope.simd():  # inline vf_0
                                vvf3_c0 = 0
                                vvf3_c8 = 8
                                vvf3_c1 = 1
                                vvf3_cst = 0.000000e+00
                                vvf3_0 = None  # was ave.hir.pge <ALL> over 64 lanes
                                vvf3_1 = tla.simd.vdup(vvf3_cst, tl.float32)
                                for vvf3_arg1 in range(vvf3_c0, vvf3_c8 + 1, vvf3_c1):
                                    vvf3_subview = tla.subview(v79, offsets=[vvf3_arg1, 0], sizes=[1, 32])
                                    vvf3_2 = None  # was ave.hir.pge <VL32> over 64 lanes
                                    pass  # annotation.mark
                                    vtmp6 = tla.subview(vvf3_subview, offsets=[0, 0], sizes=[1, 32])
                                    vvf3_subview_0 = tla.reshape(vtmp6, shape=[32])  # was memref.subview (rank drop)
                                    tla.simd.vsts(vvf3_subview_0, [vvf3_c0], vvf3_1, mask=vvf3_2)
                                pass  # early return elided (triton constraint)
                            tla.sync.set_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE2, 0)  # was hivm.hir.set_flag
                            tla.sync.wait_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE2, 0)  # was hivm.hir.wait_flag
                        # LIFT-GAP[unparsed]: } {hivm.unlikely_condition}
                        tla.sync.wait_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE2, 0)  # was hivm.hir.wait_flag
                        tla.copy(vsubview_12, vsubview_13)  # pad-note pad=vcst; was hivm.hir.load (DMA)
                        tla.sync.set_flag(tla.sync.PIPE.PIPE_MTE2, tla.sync.PIPE.PIPE_V, 0)  # was hivm.hir.set_flag
                        v85 = tla.alloc_buffer([4, 17, 8, 1], tl.float32, space="ub")  # pointer_cast(vc1056_i64; offset-view approximated)
                        vtmp7 = tla.subview(v85, offsets=[0, 0, 0, 0], sizes=[4, 8, 8, 1])
                        vsubview_14 = tla.reshape(vtmp7, shape=[4, 8, 8])  # was memref.subview (rank drop)
                        tla.sync.wait_flag(tla.sync.PIPE.PIPE_MTE3, tla.sync.PIPE.PIPE_V, 0)  # was hivm.hir.wait_flag
                        tla.sync.wait_flag(tla.sync.PIPE.PIPE_MTE2, tla.sync.PIPE.PIPE_V, 0)  # was hivm.hir.wait_flag
                        with tla.scope.simd():  # inline vf_0
                            vvf4_c136 = 136
                            vvf4_c1 = 1
                            vvf4_c8 = 8
                            vvf4_c0 = 0
                            for vvf4_arg3 in range(vvf4_c0, vvf4_c8 + 1, vvf4_c1):
                                vvf4_subview = tla.subview(vsubview_14, offsets=[0, vvf4_arg3, 0], sizes=[4, 1, 8])
                                vvf4_subview_0 = tla.subview(v79, offsets=[vvf4_arg3, 0], sizes=[1, 32])
                                vvf4_0 = None  # was ave.hir.pge <VL32> over 64 lanes
                                vtmp8 = tla.subview(vvf4_subview_0, offsets=[0, 0], sizes=[1, 32])
                                vvf4_subview_1 = tla.reshape(vtmp8, shape=[32])  # was memref.subview (rank drop)
                                vvf4_res = tla.simd.vlds(v_NORM___vf4_subview_1__vf4_c0_, None)
                                # LIFT-GAP[ave.hir.scalar_broadcast]: %vf4_1 = ave.hir.scalar_broadcast v24 : f32 -> vector<64xf32>
                                vvf4_2 = None  # was ave.hir.pge <ALL> over 64 lanes
                                vvf4_3 = tla.simd.vmul(vvf4_res, vvf4_1, mask=vvf4_2)
                                vvf4_4 = vvf4_0  # was builtin.unrealized_conversion_cast
                                pass  # annotation.mark
                                vtmp9 = tla.subview(vvf4_subview, offsets=[0, 0, 0], sizes=[4, 1, 8])
                                vvf4_subview_2 = tla.reshape(vtmp9, shape=[4, 8])  # was memref.subview (rank drop)
                                vvf4_5 = None  # was ave.hir.pge <VL32> over 64 lanes
                                tla.simd.vsstb(vvf4_5, vvf4_subview_2__vf4_c0, vvf4_c0_, mask=vvf4_c136)
                            pass  # early return elided (triton constraint)
                        tla.sync.set_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE3, 0)  # was hivm.hir.set_flag
                        tla.sync.set_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE2, 0)  # was hivm.hir.set_flag
                        vexpand_shape_15 = tla.reshape(vsubview_14, shape=[4, 1, 8, 8])  # was memref.expand_shape (contiguous re-interpretation)
                        pass  # annotation.mark
                        vcollapse_shape_16 = tla.reshape(vexpand_shape_15, shape=[4, 64])  # was memref.collapse_shape (contiguous re-interpretation)
                        vcollapse_shape_17 = tla.reshape(vsubview_10, shape=[4, 64])  # was memref.collapse_shape (contiguous re-interpretation)
                        tla.sync.wait_flag(tla.sync.PIPE.S, tla.sync.PIPE.S, 0)  # was hivm.hir.sync_block_wait
                        tla.sync.wait_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE3, 0)  # was hivm.hir.wait_flag
                        tla.copy(vcollapse_shape_16, vcollapse_shape_17)  # pad-note; was hivm.hir.copy (DMA)
                        tla.sync.set_flag(tla.sync.PIPE.PIPE_MTE3, tla.sync.PIPE.PIPE_V, 0)  # was hivm.hir.set_flag
                        tla.sync.barrier(tla.sync.PIPE.S)  # was hivm.hir.sync_block_set
                        valloca_3 = vc1_i32
                        v86 = (v45 + vc2_i64)
                        valloca_0 = v86
                        for arg15 in range(vc2_i32, vc4_i32 + 1, vc1_i32):
                            v113 = valloca_0
                            v114 = (v113 % vc2_i64)
                            v115 = v114
                            v116 = v115
                            v117 = vc1_i64 if v116 else vc2_i64
                            v118 = ((v115 + 1))
                            v119 = v118
                            v120 = (v114 < vc1_i64)
                            v121 = vc4352_i64 if v120 else vc32_i64
                            v122 = tla.alloc_buffer([8, 32], tl.float32, space="ub")  # pointer_cast(v121; offset-view approximated)
                            v123 = vc4096_i64 if v120 else vc0_i64
                            v124 = tla.alloc_buffer([4, 1, 16, 8], tl.float32, space="l1")  # pointer_cast(v123; offset-view approximated)
                            v125 = vc0_i64 if v120 else vc4096_i64
                            v126 = tla.alloc_buffer([4, 1, 16, 8], tl.float32, space="l1")  # pointer_cast(v125; offset-view approximated)
                            pass  # annotation.mark
                            pass  # annotation.mark
                            vsubview_20 = tla.subview(v124, offsets=[0, 0, v8, 0], sizes=[4, 1, 8, 8])
                            v127 = (arg15 * vc32_i32)
                            v128 = v127
                            v129 = ((v128 + v21 * 128))
                            v130 = ((v128 + 32))
                            vreinterpret_cast_21 = tla.view(arg2, shape=[16, 32], strides=[128, 1], offsets=[0, v129], space="gm")
                            v131 = max(v128, vc128)
                            v132 = min(v130, v131)
                            v133 = ((v132 - v128))
                            v134 = min(v133, vc32)
                            v135 = max(v134, vc0)
                            v136 = (v135 < vc32)
                            v137 = (v65 | v136)
                            vsubview_22 = tla.subview(vreinterpret_cast_21, offsets=[v8, 0], sizes=[8, 32])
                            vsubview_23 = tla.subview(v122, offsets=[0, 0], sizes=[8, 32])
                            if v137:
                                with tla.scope.simd():  # inline vf_0
                                    vvf5_c0 = 0
                                    vvf5_c8 = 8
                                    vvf5_c1 = 1
                                    vvf5_cst = 0.000000e+00
                                    vvf5_0 = None  # was ave.hir.pge <ALL> over 64 lanes
                                    vvf5_1 = tla.simd.vdup(vvf5_cst, tl.float32)
                                    for vvf5_arg1 in range(vvf5_c0, vvf5_c8 + 1, vvf5_c1):
                                        vvf5_subview = tla.subview(v122, offsets=[vvf5_arg1, 0], sizes=[1, 32])
                                        vvf5_2 = None  # was ave.hir.pge <VL32> over 64 lanes
                                        pass  # annotation.mark
                                        vtmp10 = tla.subview(vvf5_subview, offsets=[0, 0], sizes=[1, 32])
                                        vvf5_subview_0 = tla.reshape(vtmp10, shape=[32])  # was memref.subview (rank drop)
                                        tla.simd.vsts(vvf5_subview_0, [vvf5_c0], vvf5_1, mask=vvf5_2)
                                    pass  # early return elided (triton constraint)
                                tla.sync.set_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE2, 0)  # was hivm.hir.set_flag
                                tla.sync.wait_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE2, 0)  # was hivm.hir.wait_flag
                            # LIFT-GAP[unparsed]: } {hivm.unlikely_condition}
                            tla.sync.wait_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE2, 0)  # was hivm.hir.wait_flag
                            tla.copy(vsubview_22, vsubview_23)  # pad-note pad=vcst; was hivm.hir.load (DMA)
                            tla.sync.set_flag(tla.sync.PIPE.PIPE_MTE2, tla.sync.PIPE.PIPE_V, 0)  # was hivm.hir.set_flag
                            v138 = tla.alloc_buffer([4, 17, 8, 1], tl.float32, space="ub")  # pointer_cast(vc1056_i64; offset-view approximated)
                            vtmp11 = tla.subview(v138, offsets=[0, 0, 0, 0], sizes=[4, 8, 8, 1])
                            vsubview_24 = tla.reshape(vtmp11, shape=[4, 8, 8])  # was memref.subview (rank drop)
                            tla.sync.wait_flag(tla.sync.PIPE.PIPE_MTE3, tla.sync.PIPE.PIPE_V, 0)  # was hivm.hir.wait_flag
                            tla.sync.wait_flag(tla.sync.PIPE.PIPE_MTE2, tla.sync.PIPE.PIPE_V, 0)  # was hivm.hir.wait_flag
                            with tla.scope.simd():  # inline vf_0
                                vvf6_c136 = 136
                                vvf6_c1 = 1
                                vvf6_c8 = 8
                                vvf6_c0 = 0
                                for vvf6_arg3 in range(vvf6_c0, vvf6_c8 + 1, vvf6_c1):
                                    vvf6_subview = tla.subview(vsubview_24, offsets=[0, vvf6_arg3, 0], sizes=[4, 1, 8])
                                    vvf6_subview_0 = tla.subview(v122, offsets=[vvf6_arg3, 0], sizes=[1, 32])
                                    vvf6_0 = None  # was ave.hir.pge <VL32> over 64 lanes
                                    vtmp12 = tla.subview(vvf6_subview_0, offsets=[0, 0], sizes=[1, 32])
                                    vvf6_subview_1 = tla.reshape(vtmp12, shape=[32])  # was memref.subview (rank drop)
                                    vvf6_res = tla.simd.vlds(v_NORM___vf6_subview_1__vf6_c0_, None)
                                    # LIFT-GAP[ave.hir.scalar_broadcast]: %vf6_1 = ave.hir.scalar_broadcast v24 : f32 -> vector<64xf32>
                                    vvf6_2 = None  # was ave.hir.pge <ALL> over 64 lanes
                                    vvf6_3 = tla.simd.vmul(vvf6_res, vvf6_1, mask=vvf6_2)
                                    vvf6_4 = vvf6_0  # was builtin.unrealized_conversion_cast
                                    pass  # annotation.mark
                                    vtmp13 = tla.subview(vvf6_subview, offsets=[0, 0, 0], sizes=[4, 1, 8])
                                    vvf6_subview_2 = tla.reshape(vtmp13, shape=[4, 8])  # was memref.subview (rank drop)
                                    vvf6_5 = None  # was ave.hir.pge <VL32> over 64 lanes
                                    tla.simd.vsstb(vvf6_5, vvf6_subview_2__vf6_c0, vvf6_c0_, mask=vvf6_c136)
                                pass  # early return elided (triton constraint)
                            tla.sync.set_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE3, 0)  # was hivm.hir.set_flag
                            tla.sync.set_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE2, 0)  # was hivm.hir.set_flag
                            vexpand_shape_25 = tla.reshape(vsubview_24, shape=[4, 1, 8, 8])  # was memref.expand_shape (contiguous re-interpretation)
                            pass  # annotation.mark
                            vcollapse_shape_26 = tla.reshape(vexpand_shape_25, shape=[4, 64])  # was memref.collapse_shape (contiguous re-interpretation)
                            vcollapse_shape_27 = tla.reshape(vsubview_20, shape=[4, 64])  # was memref.collapse_shape (contiguous re-interpretation)
                            tla.sync.wait_flag(tla.sync.PIPE.S, tla.sync.PIPE.S, 0)  # was hivm.hir.sync_block_wait
                            tla.sync.wait_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE3, 0)  # was hivm.hir.wait_flag
                            tla.copy(vcollapse_shape_26, vcollapse_shape_27)  # pad-note; was hivm.hir.copy (DMA)
                            tla.sync.set_flag(tla.sync.PIPE.PIPE_MTE3, tla.sync.PIPE.PIPE_V, 0)  # was hivm.hir.set_flag
                            tla.sync.barrier(tla.sync.PIPE.S)  # was hivm.hir.sync_block_set
                            v139 = valloca_3
                            v140 = (v139 + vc1_i32)
                            valloca_3 = v140
                            v141 = (v113 + vc1_i64)
                            valloca_0 = v141
                        v87 = valloca_0
                        v88 = (v87 % vc2_i64)
                        v89 = (v88 < vc1_i64)
                        v90 = vc4096_i64 if v89 else vc0_i64
                        v91 = tla.alloc_buffer([4, 1, 16, 8], tl.float32, space="l1")  # pointer_cast(v90; offset-view approximated)
                        v92 = vc0_i64 if v89 else vc4096_i64
                        v93 = tla.alloc_buffer([4, 1, 16, 8], tl.float32, space="l1")  # pointer_cast(v92; offset-view approximated)
                        pass  # annotation.mark
                        pass  # annotation.mark
                        v94 = valloca_3
                        v95 = (v94 + vc1_i32)
                        valloca_3 = v95
                        v96 = (v87 + vc1_i64)
                        valloca_0 = v96
                        v97 = (v96 % vc2_i64)
                        v98 = (v97 < vc1_i64)
                        v99 = vc4096_i64 if v98 else vc0_i64
                        v100 = tla.alloc_buffer([4, 1, 16, 8], tl.float32, space="l1")  # pointer_cast(v99; offset-view approximated)
                        v101 = vc0_i64 if v98 else vc4096_i64
                        v102 = tla.alloc_buffer([4, 1, 16, 8], tl.float32, space="l1")  # pointer_cast(v101; offset-view approximated)
                        pass  # annotation.mark
                        pass  # annotation.mark
                        v103 = (v87 + vc2_i64)
                        valloca_0 = v103
                        v104 = tla.alloc_buffer([8, 16], tl.float32, space="ub")  # pointer_cast(vc3232_i64; offset-view approximated)
                        pass  # annotation.mark
                        v105 = v44
                        v106 = ((v105 + 16))
                        v107 = max(v105, vc128)
                        v108 = min(v106, v107)
                        v109 = ((v108 - v105))
                        vsubview_18 = tla.subview(v104, offsets=[0, 0], sizes=[8, 16])
                        v110 = tla.alloc_buffer([8, 16], tl.float32, space="ub")  # pointer_cast(vc3744_i64; offset-view approximated)
                        with tla.scope.simd():  # inline vf_0
                            vvf7_c0 = 0
                            vvf7_c8 = 8
                            vvf7_c1 = 1
                            vvf7_cst = 0.000000e+00
                            vvf7_0 = None  # was ave.hir.pge <ALL> over 64 lanes
                            vvf7_1 = tla.simd.vdup(vvf7_cst, tl.float32)
                            for vvf7_arg1 in range(vvf7_c0, vvf7_c8 + 1, vvf7_c1):
                                vvf7_subview = tla.subview(v110, offsets=[vvf7_arg1, 0], sizes=[1, 16])
                                vvf7_2 = None  # was ave.hir.pge <VL16> over 64 lanes
                                pass  # annotation.mark
                                vtmp14 = tla.subview(vvf7_subview, offsets=[0, 0], sizes=[1, 16])
                                vvf7_subview_0 = tla.reshape(vtmp14, shape=[16])  # was memref.subview (rank drop)
                                tla.simd.vsts(vvf7_subview_0, [vvf7_c0], vvf7_1, mask=vvf7_2)
                            pass  # early return elided (triton constraint)
                        vsubview_19 = tla.subview(v110, offsets=[0, 0], sizes=[8, 16])
                        tla.sync.wait_flag(tla.sync.PIPE.S, tla.sync.PIPE.S, 0)  # was hivm.hir.sync_block_wait
                        tla.copy(vsubview_18, vsubview_19)  # pad-note; was hivm.hir.copy (DMA)
                        tla.sync.barrier(tla.sync.PIPE.S)  # was hivm.hir.sync_block_set
                        v111 = tla.alloc_buffer([8], tl.float32, space="ub")  # pointer_cast(vc4256_i64; offset-view approximated)
                        with tla.scope.simd():  # inline vf_1
                            vvf8_c0 = 0
                            vvf8_c8 = 8
                            vvf8_c1 = 1
                            vvf8_cst = 0.000000e+00
                            vvf8_0 = None  # was ave.hir.pge <ALL> over 64 lanes
                            vvf8_1 = tla.simd.vdup(vvf8_cst, tl.float32)
                            for vvf8_arg2 in range(vvf8_c0, vvf8_c8 + 1, vvf8_c1):
                                vvf8_subview = tla.subview(v111, offsets=[vvf8_arg2], sizes=[1])
                                vvf8_subview_0 = tla.subview(v110, offsets=[vvf8_arg2, 0], sizes=[1, 16])
                                vvf8_2 = None  # was ave.hir.pge <VL16> over 64 lanes
                                vtmp15 = tla.subview(vvf8_subview_0, offsets=[0, 0], sizes=[1, 16])
                                vvf8_subview_1 = tla.reshape(vtmp15, shape=[16])  # was memref.subview (rank drop)
                                vvf8_res = tla.simd.vlds(v_NORM___vf8_subview_1__vf8_c0_, None)
                                vvf8_3 = tla.simd.vsel(vvf8_2, vvf8_res, vvf8_1)
                                vvf8_4 = None  # was ave.hir.pge <ALL> over 64 lanes
                                vvf8_5 = tla.simd.vadd(vvf8_3, vvf8_1, mask=vvf8_4__reductionOp_)
                                vvf8_subview_2 = tla.subview(vvf8_subview, offsets=[0], sizes=[1])
                                vvf8_6 = None  # was ave.hir.pge <ALL> over 64 lanes
                                vvf8_7 = tla.simd.vreduce(v_add_, kind='sum')
                                vvf8_8 = vvf8_7  # was builtin.unrealized_conversion_cast
                                vvf8_9 = None  # was ave.hir.pge <ALL> over 1 lanes
                                tla.simd.vsts(vvf8_subview_2, [], vvf8_8__ave_unaligned_ub_access____ave_unaligned_ub_access__hivm_is_continuous_, mask=vvf8_9)
                            pass  # early return elided (triton constraint)
                        v112 = tla.alloc_buffer([8], tl.float32, space="ub")  # pointer_cast(vc4288_i64; offset-view approximated)
                        with tla.scope.simd():  # inline vf_2
                            vvf9_c0 = 0
                            vvf9_0 = None  # was ave.hir.pge <VL8> over 64 lanes
                            pass  # annotation.mark
                            vvf9_res = tla.simd.vlds(v_NORM__arg14__vf9_c0_, None)
                            pass  # annotation.mark
                            vvf9_res_0 = tla.simd.vlds(v_NORM__v111__vf9_c0_, None)
                            pass  # annotation.mark
                            vvf9_1 = tla.simd.vadd(vvf9_res, vvf9_res_0, mask=vvf9_0)
                            pass  # annotation.mark
                            tla.simd.vsts(vv112__vf9_c0_, None, vvf9_1, mask=vvf9_0)
                            pass  # early return elided (triton constraint)
                    tla.sync.wait_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE2, 1)  # was hivm.hir.wait_flag
                    tla.sync.wait_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE2, 2)  # was hivm.hir.wait_flag
                    tla.sync.wait_flag(tla.sync.PIPE.PIPE_MTE3, tla.sync.PIPE.PIPE_V, 0)  # was hivm.hir.wait_flag
                    vreinterpret_cast_1 = tla.view(arg5, shape=[16], strides=[1], offsets=[v21], space="gm")
                    v27 = max(v21, vc32)
                    v28 = min(v23, v27)
                    v29 = ((v28 - v21))
                    v30 = (v29 < vc16)
                    v31 = min(v8, v29)
                    v32 = ((-v31 + v28 - v21))
                    v33 = min(v32, vc8)
                    vsubview = tla.subview(vreinterpret_cast_1, offsets=[v8], sizes=[8])
                    vsubview_2 = tla.subview(v14, offsets=[0], sizes=[8])
                    if v30:
                        with tla.scope.simd():  # inline vf_3
                            vvf10_c0 = 0
                            vvf10_cst = 0.000000e+00
                            vvf10_0 = None  # was ave.hir.pge <ALL> over 64 lanes
                            vvf10_1 = tla.simd.vdup(vvf10_cst, tl.float32)
                            vvf10_2 = None  # was ave.hir.pge <VL8> over 64 lanes
                            pass  # annotation.mark
                            tla.simd.vsts(vv14__vf10_c0_, None, vvf10_1, mask=vvf10_2)
                            pass  # early return elided (triton constraint)
                        tla.sync.set_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE2, 0)  # was hivm.hir.set_flag
                        tla.sync.wait_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE2, 0)  # was hivm.hir.wait_flag
                    # LIFT-GAP[unparsed]: } {hivm.unlikely_condition}
                    tla.sync.wait_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE2, 0)  # was hivm.hir.wait_flag
                    tla.copy(vsubview, vsubview_2)  # pad-note pad=vcst; was hivm.hir.load (DMA)
                    tla.sync.set_flag(tla.sync.PIPE.PIPE_MTE2, tla.sync.PIPE.PIPE_V, 0)  # was hivm.hir.set_flag
                    tla.sync.wait_flag(tla.sync.PIPE.PIPE_MTE2, tla.sync.PIPE.PIPE_V, 0)  # was hivm.hir.wait_flag
                    with tla.scope.simd():  # inline vf_4
                        vvf11_c0 = 0
                        vvf11_0 = None  # was ave.hir.pge <VL8> over 64 lanes
                        pass  # annotation.mark
                        vvf11_res = tla.simd.vlds(v_NORM__v26__vf11_c0_, None)
                        pass  # annotation.mark
                        vvf11_res_0 = tla.simd.vlds(v_NORM__v14__vf11_c0_, None)
                        pass  # annotation.mark
                        vvf11_1 = tla.simd.vadd(vvf11_res, vvf11_res_0, mask=vvf11_0)
                        pass  # annotation.mark
                        tla.simd.vsts(vv14__vf11_c0_, None, vvf11_1, mask=vvf11_0)
                        pass  # early return elided (triton constraint)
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
                    tla.simd.vsstb(arg6, v14, 3)  # was hivm.hir.stride_store
                    tla.sync.set_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE2, 0)  # was hivm.hir.set_flag
                v26 = arg14
                pass  # was hivm.hir.set_ctrl: true at ctrl[60]
                v19 = (v10 + vc1_i64)
                valloca = v19
            # LIFT-GAP[unparsed]: } {autoblockify.subloop}
            tla.sync.wait_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE2, 3)  # was hivm.hir.wait_flag
            tla.sync.wait_flag(tla.sync.PIPE.PIPE_V, tla.sync.PIPE.PIPE_MTE2, 4)  # was hivm.hir.wait_flag
            tla.sync.wait_flag(tla.sync.PIPE.S, tla.sync.PIPE.S, 0)  # was hivm.hir.sync_block_wait
            tla.sync.wait_flag(tla.sync.PIPE.S, tla.sync.PIPE.S, 0)  # was hivm.hir.sync_block_wait
            tla.sync.barrier(tla.sync.PIPE.PIPE_ALL)  # was hivm.hir.pipe_barrier
            pass  # early return elided (triton constraint)

