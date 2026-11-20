import os
import sys

import torch
import torch_npu
import triton
import triton.language as tl


@triton.jit
def twin_store_kernel(x_ptr, y_ptr, out_ptr, out2_ptr, n, BLOCK: tl.constexpr):
    pid = tl.program_id(0)
    offs = pid * BLOCK + tl.arange(0, BLOCK)
    mask = offs < n
    x = tl.load(x_ptr + offs, mask=mask)
    y = tl.load(y_ptr + offs, mask=mask)
    v = x * y
    tl.store(out_ptr + offs, v, mask=mask)
    tl.store(out2_ptr + offs, v, mask=mask)


def main():
    n = int(os.environ.get("AOF_BENCH_N", os.environ.get("AOF_N", "4096")))
    out_path = os.environ.get("AOF_OUT")
    torch.manual_seed(2)
    dev = torch.device("npu:0")
    torch.npu.set_device(dev)
    x = torch.randn(n, device=dev)
    y = torch.randn(n, device=dev)
    out = torch.empty_like(x)
    out2 = torch.empty_like(x)
    grid = (triton.cdiv(n, 1024),)
    if os.environ.get("AOF_BENCH"):
        import time
        for _ in range(5):
            twin_store_kernel[grid](x, y, out, out2, n, BLOCK=1024)
        torch.npu.synchronize()
        t0 = time.perf_counter()
        for _ in range(30):
            twin_store_kernel[grid](x, y, out, out2, n, BLOCK=1024)
        torch.npu.synchronize()
        print(f"AOF_BENCH: {(time.perf_counter() - t0) / 30 * 1000:.4f} ms/iter")
        return 0
    twin_store_kernel[grid](x, y, out, out2, n, BLOCK=1024)
    ref = x * y
    ok = torch.allclose(out.cpu(), ref.cpu()) and torch.allclose(out2.cpu(), ref.cpu())
    print(f"AOF_N={n}")
    print(f"VALIDATION: {'PASS' if ok else 'FAIL'}")
    if out_path:
        torch.save({"n": n, "out": out.cpu(), "out2": out2.cpu()}, out_path)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
