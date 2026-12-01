"""Compile all probe kernels; record the trace results and save ttadapters."""

import glob
import importlib.util
import json
import os

import triton
from triton.language.extra.tla.jit import TLASTSource

target = triton.runtime.driver.active.get_current_target()
results = {}
for path in sorted(glob.glob("probes/probe_*.py")):
    name = os.path.basename(path)[6:-3]
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        fn = getattr(mod, "probe_" + name)
        triton.compile(TLASTSource(fn, {"arg0": "*fp32"}, constexprs={}),
                       target=target)
        results[name] = "OK"
    except Exception as e:
        cause = ""
        c = e.__cause__
        while c:
            cause = f"{type(c).__name__}: {str(c)[:120]}"
            c = c.__cause__
        results[name] = f"FAIL {type(e).__name__} {cause}"

with open("probe_results.json", "w") as f:
    json.dump(results, f, indent=1)
ok = [k for k, v in results.items() if v == "OK"]
print(f"OK: {len(ok)}/{len(results)}")
for k, v in results.items():
    if v != "OK":
        print(f"  {k}: {v}")
