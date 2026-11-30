#!/usr/bin/env python3
"""Offline compile gate for the lifted @tla.jit kernel: builds the
TLASTSource with the kernel's signature and runs triton.compile — no
kernel launch, no device execution (compile-only)."""
import importlib.util
import sys
from pathlib import Path

kernel_path = Path(sys.argv[1] if len(sys.argv) > 1 else "lifted_kernel.py")

spec = importlib.util.spec_from_file_location("lifted_kernel", kernel_path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

import triton
from triton.language.extra.tla.jit import TLASTSource

fn = next(f for f in (getattr(mod, n) for n in dir(mod))
          if hasattr(f, "fn") or type(f).__name__ == "TLAJITFunction")
arg_names = fn.arg_names if hasattr(fn, "arg_names") else fn.__wrapped__.arg_names

# the signature: the pointer args (*fp32 / *i8) vs the int args (i32)
sig = {}
for i, name in enumerate(arg_names):
    sig[name] = "i32" if i % 2 else "*fp32"  # refined below
# the PD-1972 arg layout: arg0/arg1 = the i8 workspaces, arg2..arg6 = the
# f32 tensors, arg7..arg11 = the i32 scalars
sig = {"arg0": "*i8", "arg1": "*i8", "arg2": "*fp32", "arg3": "*fp32",
       "arg4": "*fp32", "arg5": "*fp32", "arg6": "*fp32",
       "arg7": "i32", "arg8": "i32", "arg9": "i32", "arg10": "i32",
       "arg11": "i32"}

target = triton.runtime.driver.active.get_current_target()
print("target:", target)
src = TLASTSource(fn, sig, constexprs={})
try:
    compiled = triton.compile(src, target=target)
    print("COMPILE OK")
    print("asm keys:", list(compiled.asm.keys()) if hasattr(compiled, "asm") else "?")
except Exception as e:
    print(f"COMPILE FAILED: {type(e).__name__}: {str(e)[:200]}")
    if e.__cause__:
        print(f"CAUSE: {type(e.__cause__).__name__}: {str(e.__cause__)[:300]}")
    sys.exit(1)
