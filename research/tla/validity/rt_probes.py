"""Round-trip all corpus prim.py kernels: recompile, save ttadapter, label."""

import glob
import importlib.util
import os

import triton
from triton.language.extra.tla.jit import TLASTSource

target = triton.runtime.driver.active.get_current_target()
saved = []
for path in sorted(glob.glob("prim_out/probe_*.py")):
    n = os.path.basename(path).split(".")[0]
    os.system("rm -f ~/oc-tmp/validity_tmp/decomp/*kernel.ttadapter.mlir")
    try:
        src = open(path).read()
        sig_line = next((l for l in src.splitlines()
                         if l.startswith("# SIG: ")), None)
        sig = eval(sig_line[7:]) if sig_line else {}
        spec = importlib.util.spec_from_file_location("p" + n, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        fns = [v for v in vars(mod).values()
               if type(v).__name__ == "TLAJITFunction"]
        triton.compile(TLASTSource(fns[0], sig, constexprs={}),
                       target=target)
    except Exception as e:
        pass
    files = glob.glob(os.path.expanduser(
        "~/oc-tmp/validity_tmp/decomp/*kernel.ttadapter.mlir"))
    if files:
        newest = files[0]
        os.system(f"cp {newest} ~/oc-tmp/validity_tmp/rt/{n}.ttadapter.mlir")
        saved.append(n)
print(f"saved {len(saved)} round-trip ttadapters")
