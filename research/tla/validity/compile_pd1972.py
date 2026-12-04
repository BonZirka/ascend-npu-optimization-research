"""Compile the real PD-1972 fixture kernel through triton-ascend's normal
frontend and let the shim save its ttadapter."""

import importlib.util

spec = importlib.util.spec_from_file_location("pd", "pd1972_fixture.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

import triton
from triton.compiler import ASTSource

fn = mod.n6_pd1972_combination_kernel
sig = {"a_ptr": "*fp16", "scalar_ptr": "*fp32", "b_ptr": "*fp16",
       "bias_ptr": "*fp32", "out_ptr": "*fp32",
       "n_elements": "i32", "num_progs": "i32",
       "M": "constexpr", "N": "constexpr", "K": "constexpr",
       "BLOCK_SIZE_M": "constexpr", "BLOCK_SIZE_N": "constexpr",
       "BLOCK_SIZE_K": "constexpr"}
constexprs = {"M": 16, "N": 64, "K": 64, "BLOCK_SIZE_M": 16,
              "BLOCK_SIZE_N": 16, "BLOCK_SIZE_K": 32}
target = triton.runtime.driver.active.get_current_target()
try:
    triton.compile(ASTSource(fn, sig, constexprs=constexprs), target=target)
    print("PD1972 STANDARD COMPILE: reached backend stage (ttadapter saved)")
except Exception as e:
    print("backend-stage exception (expected):", type(e).__name__)
