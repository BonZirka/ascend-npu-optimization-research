"""Recompile k3's round-trip Python and save its ttadapter."""
import importlib.util

spec = importlib.util.spec_from_file_location("k3rt", "k3rt.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

import triton
from triton.language.extra.tla.jit import TLASTSource

fn = mod.kernel
sig = {"arg0": "*i8", "arg1": "*i8", "arg2": "*fp16", "arg3": "*fp16",
       "arg4": "*fp32", "arg5": "i32", "arg6": "i32", "arg7": "i32",
       "arg8": "i32", "arg9": "i32", "arg10": "i32", "arg11": "i32"}
target = triton.runtime.driver.active.get_current_target()
try:
    compiled = triton.compile(TLASTSource(fn, sig, constexprs={}),
                              target=target)
    print("K3RT COMPILE OK; asm keys =",
          list(getattr(compiled, "asm", {}).keys()))
    for key, blob in getattr(compiled, "asm", {}).items():
        blob = blob if isinstance(blob, str) else str(blob)
        open(f"k3rt.{key}", "w").write(blob)
        print(f"  {key}: {len(blob)} bytes")
except Exception as e:
    print("K3RT FAIL:", type(e).__name__, str(e)[:150])
