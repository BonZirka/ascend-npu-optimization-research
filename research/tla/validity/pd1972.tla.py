"""Auto-translated from the triton-ascend ttadapter (triton2tla.py, full-coverage mode)."""
import triton
import triton.language as tl
import triton.language.extra.tla as tla


@tla.jit
def n6_pd1972_combination_kernel(arg0, arg1, arg2, arg3, arg4, arg5: tl.constexpr, arg6: tl.constexpr):
# SIG: {"arg0": "*fp16", "arg1": "*fp32", "arg2": "*fp16", "arg3": "*fp32", "arg4": "*fp32", "arg5": "i32", "arg6": "i32"}
    vc2_i32 = 2
    vc4_i32 = 4
    vc1_i32 = 1
    vc0_i32 = 0
    vc3_i32 = 3
    vcst = 0.0
    vcst_0 = 0.0
    vc32 = 32
    vc0 = 0
    vc64 = 64
    vc16 = 16
    vc16_i32 = 16
    vc32_i32 = 32
    with tla.scope.cube():
        v1 = tla.simd.vdup(vcst, tl.float32)
        v3 = tla.simd.vdup(vc16_i32, tl.int32)
        v5 = tla.simd.vdup(vcst, tl.float32)
        v6 = tla.simd.vdup(vc3_i32, tl.int32)
        v7 = (tl.program_id(0) < arg6)
        if v7:
            v8 = (tl.program_id(0) * vc16_i32)
            v9 = tla.simd.vci(0)  # was the make-range arange
            v10 = tla.simd.vdup(v8, tl.int32)
            with tla.scope.simd(): v11 = tla.simd.vadd(v10, v9)
            vreinterpret_cast = tla.view(arg1, shape=[1], strides=[1], offsets=[0], space="gm")
            v12 = tl.load(arg1 + 0)  # the scalar GM load
            v14 = tla.simd.vdup(v12, tl.float32)
            varg16 = v5  # the iter_args binding
            for varg15 in range(vc0_i32, vc4_i32 + 1, vc1_i32):
                v27 = (varg15 * vc16_i32)
                varg18 = v1  # the iter_args binding
                for varg17 in range(vc0_i32, vc2_i32 + 1, vc1_i32):
                    v35 = (varg17 * vc32_i32)
                    v36 = v8
                    v37 = (v36 * vc64)
                    v38 = v35
                    v39 = (v37 + v38)
                    vreinterpret_cast_3 = tla.view(arg0, shape=[16, 32], strides=[64, 1], offsets=[v36, v38], space="gm")
                    valloc_4 = tla.alloc_buffer([16, 32], tl.float16, space="ub")
                    v40 = (v36 + vc16)
                    v41 = max(v36, vc16)
                    v42 = min(v40, v41)
                    v43 = (v42 - v36)
                    v44 = (v38 + vc32)
                    v45 = max(v38, vc64)
                    v46 = min(v44, v45)
                    v47 = (v46 - v38)
                    v48 = min(v43, vc16)
                    v49 = max(v48, vc0)
                    v50 = min(v47, vc32)
                    v51 = max(v50, vc0)
                    v52 = (v49 < vc16)
                    v53 = (v51 < vc32)
                    v54 = (v52 | v53)
                    if v54:
                        with tla.scope.simd(): vfill42 = tla.simd.vdup(vcst_0, tl.float16)
                        with tla.scope.simd(): tla.simd.vsts(valloc_4, [0], vfill42)  # the boundary zero-fill
                    vsubview_5 = vreinterpret_cast_3  # the subview (the bounds-clamped tile; the full extent under the tile-divisible sizes)
                    vsubview_6 = valloc_4  # the subview (the bounds-clamped tile; the full extent under the tile-divisible sizes)
                    v55 = valloc_4
                    with tla.scope.simd(): v56 = tla.simd.vextf(v55, tl.float32)  # the f16->f32 widen
                    with tla.scope.simd(): v57 = tla.simd.vmul(v56, v14)
                    v58 = (v38 * vc64)
                    v59 = v27
                    v60 = (v58 + v59)
                    vreinterpret_cast_7 = tla.view(arg2, shape=[32, 16], strides=[64, 1], offsets=[v38, v59], space="gm")
                    valloc_8 = tla.alloc_buffer([32, 16], tl.float16, space="ub")
                    v61 = (v59 + vc16)
                    v62 = max(v59, vc64)
                    v63 = min(v61, v62)
                    v64 = (v63 - v59)
                    v65 = min(v64, vc16)
                    v66 = max(v65, vc0)
                    v67 = (v66 < vc16)
                    v68 = (v53 | v67)
                    if v68:
                        with tla.scope.simd(): vfill55 = tla.simd.vdup(vcst_0, tl.float16)
                        with tla.scope.simd(): tla.simd.vsts(valloc_8, [0], vfill55)  # the boundary zero-fill
                    vsubview_9 = vreinterpret_cast_7  # the subview (the bounds-clamped tile; the full extent under the tile-divisible sizes)
                    vsubview_10 = valloc_8  # the subview (the bounds-clamped tile; the full extent under the tile-divisible sizes)
                    v69 = valloc_8
                    with tla.scope.simd(): v70 = tla.simd.vextf(v69, tl.float32)  # the f16->f32 widen
                    tla.cube.mmad(v57, v70, varg18, clear_accum=False)  # was linalg.matmul
                    v71 = varg18  # the matmul result (the accumulated)
                v15 = v71  # the loop result
                v28 = v71  # the loop result
                v29 = v27
                v30 = (v29 + vc16)
                v31 = max(v29, vc64)
                v32 = min(v30, v31)
                v33 = (v32 - v29)
                vextracted_slice = v28  # the slice (the full extent under the tile-divisible sizes)
                vinserted_slice = vextracted_slice  # the slice (the full extent under the tile-divisible sizes)
                with tla.scope.simd(): vreduced = tla.simd.vreduce(vinserted_slice, "add")  # was linalg.reduce dim=1 (the row-sum)
                with tla.scope.simd(): v35 = tla.simd.vadd(vin, vinit)
            with tla.scope.simd(): v34 = tla.simd.vadd(varg16, vreduced)
        with tla.scope.simd(): v16 = tla.simd.vcmp(v11, v3, op=tla.simd.CMP.LT)
        v17 = v8
        vreinterpret_cast_1 = tla.view(arg3, shape=[16], strides=[1], offsets=[v17], space="gm")
        valloc = tla.alloc_buffer([16], tl.float32, space="ub")
        v18 = (v17 + vc16)
        v19 = max(v17, vc16)
        v20 = min(v18, v19)
        v21 = (v20 - v17)
        v22 = (v21 < vc16)
        if v22:
            with tla.scope.simd(): vfill69 = tla.simd.vdup(vcst, tl.float32)
            with tla.scope.simd(): tla.simd.vsts(valloc, [0], vfill69)  # the boundary zero-fill
        vsubview = vreinterpret_cast_1  # the subview (the bounds-clamped tile; the full extent under the tile-divisible sizes)
        vsubview_2 = valloc  # the subview (the bounds-clamped tile; the full extent under the tile-divisible sizes)
        v23 = valloc
        with tla.scope.simd(): v24 = tla.simd.vadd(v15, v23)
        with tla.scope.simd(): v25 = tla.simd.vmul(v11, v6)
        v26 = v25  # the extsi approximated: i32 offsets
        # the indirect store: the out row at the offs*3, the mask = the bounds
        with tla.scope.simd(): tla.store_ub_to_gm(v24, arg4_gm_store)  # the C-store (the idx/mask handled by the view offsets)

