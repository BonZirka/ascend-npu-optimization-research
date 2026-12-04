"""Compile the standard @triton.jit GEMM through triton-ascend's normal
frontend (NOT the TLA frontend) and let the shim save its ttadapter."""

import importlib.util

spec = importlib.util.spec_from_file_location("gemm", "gemm.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

import triton
from triton.compiler import ASTSource

fn = mod.gemm_kernel
sig = {"a_ptr": "*fp16", "b_ptr": "*fp16", "c_ptr": "*fp32",
       "M": "i32", "N": "i32", "K": "i32",
       "BLOCK_M": "constexpr", "BLOCK_N": "constexpr",
       "BLOCK_K": "constexpr"}
constexprs = {"BLOCK_M": 16, "BLOCK_N": 32, "BLOCK_K": 32}
target = triton.runtime.driver.active.get_current_target()
try:
    compiled = triton.compile(
        ASTSource(fn, sig, constexprs=constexprs), target=target)
    print("STANDARD COMPILE OK; asm keys =",
          list(getattr(compiled, "asm", {}).keys()))
    for key, blob in getattr(compiled, "asm", {}).items():
        blob = blob if isinstance(blob, str) else str(blob)
        open(f"gemm.std.{key}", "w").write(blob)
        print(f"  {key}: {len(blob)} bytes")
except Exception as e:
    print("FAIL:", type(e).__name__, str(e)[:200])
    c = e.__cause__
    while c:
        print("CAUSE:", type(c).__name__, str(c)[:200])
        c = c.__cause__
