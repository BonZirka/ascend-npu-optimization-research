"""Self-verify the primitive ttadapter compiler.

For each (ttadapter, kernel) pair: compile the emitted Python with the
triton TLA frontend (the backend is faked by the shim and never runs),
grab the regenerated ttadapter, and diff it against the input.
Byte-identical = the primitive compiler is a faithful inverse.
"""

import glob
import importlib.util
import os
import subprocess
import sys
from pathlib import Path

DECOMP = Path("decomp")

# the user-form sigs matching the emitted (body-referenced) def params
SIGS = {
    "k1": {"arg0": "*fp32", "arg1": "*fp32", "arg2": "*fp32"},
    "k2": {"arg0": "*fp32", "arg1": "*fp32"},
    "k3": {"arg0": "*fp16", "arg1": "*fp16"},
}


def newest_ttadapter():
    files = glob.glob(os.path.expanduser(
        "~/oc-tmp/validity_tmp/decomp/*kernel.ttadapter.mlir"))
    return max(files, key=os.path.getmtime) if files else None


def main():
    import triton
    from triton.language.extra.tla.jit import TLASTSource

    results = []
    for key, sig in SIGS.items():
        src = DECOMP / f"{key}.ttadapter.mlir"
        py = DECOMP / f"{key}.prim.py"
        spec = importlib.util.spec_from_file_location(f"{key}p", str(py))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        fn = getattr(mod, f"{key}_vadd" if key == "k1" else
                     (f"{key}_scale" if key == "k2" else f"{key}_mmad"))
        before = newest_ttadapter()
        try:
            triton.compile(TLASTSource(fn, sig, constexprs={}),
                           target=triton.runtime.driver.active
                           .get_current_target())
            status = "frontend OK (backend faked)"
        except Exception as e:
            status = f"frontend FAIL: {type(e).__name__} {str(e)[:80]}"
        after = newest_ttadapter()
        if after and after != before:
            local = DECOMP / f"{key}.prim.ttadapter.mlir"
            subprocess.run(["scp", "-q", f"A5run:{after}", str(local)],
                           check=False)
            d = subprocess.run(["diff", str(src), str(local)],
                               capture_output=True, text=True)
            same = d.returncode == 0
            results.append((key, status, "BYTE-IDENTICAL" if same
                            else f"DIFFERS ({len(d.stdout)} bytes)"))
        else:
            results.append((key, status, "NO TTADAPTER SAVED"))

    print("\n==== verification ====")
    for key, status, verdict in results:
        print(f"{key}: {status} | {verdict}")


if __name__ == "__main__":
    main()
