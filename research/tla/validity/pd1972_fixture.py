"""PD-1972 single-case launch fixture for the aof framework.

Fused kernel: ScalarLoad -> ElemWiseMul -> blocked tl.dot(ieee) ->
ReductionSum -> bias add -> stride-3 masked store, wrapped in scf.if.
One float32 case per run; M scales via AOF_M (K=N=128 fixed).
AOF_BENCH=1 runs the warmup/timed bench loop and prints ms/iter.
"""
import os
import sys
import time

import torch
import triton
import triton.language as tl


@triton.jit
def n6_pd1972_combination_kernel(
    a_ptr, scalar_ptr, b_ptr, bias_ptr, out_ptr,
    n_elements,
    num_progs,
    M: tl.constexpr, N: tl.constexpr, K: tl.constexpr,
    BLOCK_SIZE_M: tl.constexpr, BLOCK_SIZE_N: tl.constexpr, BLOCK_SIZE_K: tl.constexpr
):
    pid = tl.program_id(0)

    if pid < num_progs:
        pid_m = pid
        offs_m = pid_m * BLOCK_SIZE_M + tl.arange(0, BLOCK_SIZE_M)

        scalar_val = tl.load(scalar_ptr).to(tl.float32)

        row_sum_acc = tl.zeros((BLOCK_SIZE_M,), dtype=tl.float32)

        for bn in range(0, tl.cdiv(N, BLOCK_SIZE_N)):
            offs_n = bn * BLOCK_SIZE_N + tl.arange(0, BLOCK_SIZE_N)
            acc_block = tl.zeros((BLOCK_SIZE_M, BLOCK_SIZE_N), dtype=tl.float32)

            for bk in range(0, tl.cdiv(K, BLOCK_SIZE_K)):
                offs_k_curr = bk * BLOCK_SIZE_K + tl.arange(0, BLOCK_SIZE_K)

                a_ptrs = a_ptr + (offs_m[:, None] * K + offs_k_curr[None, :])
                mask_a = (offs_m[:, None] < M) & (offs_k_curr[None, :] < K)

                raw_a = tl.load(a_ptrs, mask=mask_a, other=0.0).to(tl.float32)

                a_scaled = raw_a * scalar_val

                b_ptrs = b_ptr + (offs_k_curr[:, None] * N + offs_n[None, :])
                mask_b = (offs_k_curr[:, None] < K) & (offs_n[None, :] < N)
                b = tl.load(b_ptrs, mask=mask_b, other=0.0).to(tl.float32)

                acc_block = tl.dot(a_scaled, b, acc=acc_block, input_precision="ieee")

            mask_block_n = offs_n < N
            acc_block_masked = tl.where(mask_block_n[None, :], acc_block, 0.0)
            row_sum_acc += tl.sum(acc_block_masked, axis=1)

        bias_val = tl.load(bias_ptr + offs_m, mask=offs_m < M, other=0.0).to(tl.float32)

        final_res = row_sum_acc + bias_val

        out_ty = out_ptr.dtype.element_ty
        out_ptrs = out_ptr + offs_m * 3
        tl.store(out_ptrs, final_res.to(out_ty), mask=offs_m < M)


def launch_pd1972_kernel(a, scalar, b, bias):
    assert a.is_contiguous() and scalar.is_contiguous() and b.is_contiguous() and bias.is_contiguous()

    M, K = a.shape[0], a.shape[1]
    N = b.shape[1]

    out = torch.zeros((M * 3,), device=a.device, dtype=a.dtype)

    BLOCK_SIZE_M = 16
    BLOCK_SIZE_N = 16
    BLOCK_SIZE_K = 32

    num_progs_m = (M + BLOCK_SIZE_M - 1) // BLOCK_SIZE_M
    num_progs = num_progs_m

    grid = (num_progs,)
    n6_pd1972_combination_kernel[grid](
        a, scalar, b, bias, out,
        out.numel(),
        num_progs,
        M, N, K,
        BLOCK_SIZE_M, BLOCK_SIZE_N, BLOCK_SIZE_K
    )
    return out


def ref_pd1972(a, scalar, b, bias):
    a_f = a.to(torch.float32)
    s_f = scalar.to(torch.float32)
    b_f = b.to(torch.float32)
    bias_f = bias.to(torch.float32)

    a_scaled = a_f * s_f
    gemm_res = torch.matmul(a_scaled, b_f)
    red_sum = torch.sum(gemm_res, dim=1)
    final_res = red_sum + bias_f

    M = a.shape[0]
    out = torch.zeros((M * 3,), device=a.device, dtype=a.dtype)
    out[::3] = final_res.to(a.dtype)
    return out


def main():
    M = int(os.environ.get("AOF_M", "32"))
    K, N = 128, 128
    device = "npu"
    torch.manual_seed(7)
    a = torch.empty((M, K), device=device, dtype=torch.float32).uniform_(-10, 10)
    scalar = torch.empty((1,), device=device, dtype=torch.float32).uniform_(-10, 10)
    b = torch.empty((K, N), device=device, dtype=torch.float32).uniform_(-10, 10)
    bias = torch.empty((M,), device=device, dtype=torch.float32).uniform_(-10, 10)

    out = launch_pd1972_kernel(a, scalar, b, bias)
    ref = ref_pd1972(a, scalar, b, bias)
    ok = torch.isclose(out.to(torch.float32), ref.to(torch.float32), atol=1e-3, rtol=1e-3)
    mismatches = int((~ok).sum().item())
    if mismatches == 0:
        print("VALIDATION: PASS")
    else:
        print(f"VALIDATION: FAIL ({mismatches}/{ref.numel()} mismatched)")
        sys.exit(1)

    if os.environ.get("AOF_BENCH") == "1":
        for _ in range(5):
            launch_pd1972_kernel(a, scalar, b, bias)
        torch.npu.synchronize()
        t0 = time.perf_counter()
        iters = 30
        for _ in range(iters):
            launch_pd1972_kernel(a, scalar, b, bias)
        torch.npu.synchronize()
        print(f"AOF_BENCH: {(time.perf_counter() - t0) / iters * 1000:.4f} ms/iter")


if __name__ == "__main__":
    main()
