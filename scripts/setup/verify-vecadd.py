#!/usr/bin/env python3
"""Device-host verification: compile, launch and validate one vecadd kernel.

Self-contained smoke for device-host.sh — exercises the exact path the
framework's fixtures use: torch_npu tensors, a @triton.jit kernel, the
Triton-Ascend compile front-end, the cache, and the result compared against
a torch reference.  Prints "VALIDATION: PASS" on success.
"""
import os
import pathlib
import sys

work = pathlib.Path(os.environ.get("AOF_VERIFY_DIR", "/tmp/aof-verify"))
work.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("TRITON_ALWAYS_COMPILE", "0")
os.environ["TRITON_CACHE_DIR"] = str(work / "cache")
os.environ["TRITON_DEBUG"] = "1"

import torch
import torch_npu  # noqa: F401  (registers the NPU device)
import triton
import triton.language as tl


@triton.jit
def vecadd(x_ptr, y_ptr, o_ptr, n, BLOCK: tl.constexpr):
    pid = tl.program_id(0)
    offs = pid * BLOCK + tl.arange(0, BLOCK)
    mask = offs < n
    x = tl.load(x_ptr + offs, mask=mask)
    y = tl.load(y_ptr + offs, mask=mask)
    tl.store(o_ptr + offs, x + y, mask=mask)


def main() -> int:
    n = 4096
    x = torch.randn(n, device="npu", dtype=torch.float32)
    y = torch.randn(n, device="npu", dtype=torch.float32)
    o = torch.empty_like(x)
    grid = (triton.cdiv(n, 1024),)
    vecadd[grid](x, y, o, n, BLOCK=1024)
    torch.npu.synchronize()
    ref = (x.cpu() + y.cpu())
    if not torch.allclose(o.cpu(), ref, atol=1e-5, rtol=1e-5):
        print("VALIDATION: FAIL (numeric mismatch)", file=sys.stderr)
        return 1
    print("VALIDATION: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
