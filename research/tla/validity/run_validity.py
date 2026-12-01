"""Offline validity runner: compile hand-written TLA kernels, dump IR.

Usage: python3 run_validity.py <kernel_module> <out_dir>
Compiles every @tla.jit kernel in the module and dumps each stage of the
generated artifact (asm dict entries) to <out_dir>/<kernel>.<key>.txt.
No device execution anywhere.
"""

import importlib.util
import os
import sys
import tempfile
from pathlib import Path


class _KeepTempDir(tempfile.TemporaryDirectory):
    """Keep the backend tmpdirs (they hold kernel.ttadapter.mlir)."""
    def cleanup(self):
        print(f"KEPT tmpdir: {self.name}", file=sys.stderr)


tempfile.TemporaryDirectory = _KeepTempDir


def main():
    mod_path = Path(sys.argv[1])
    out_dir = Path(sys.argv[2])
    out_dir.mkdir(parents=True, exist_ok=True)

    spec = importlib.util.spec_from_file_location("vk", str(mod_path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    import triton
    from triton.language.extra.tla.jit import TLASTSource

    target = triton.runtime.driver.active.get_current_target()
    print(f"target: {target}")

    fns = [(n, f) for n, f in vars(mod).items()
           if type(f).__name__ == "TLAJITFunction"]
    results = {}
    for name, fn in fns:
        sig = {f"arg{i}": "*fp32" for i in range(4)}
        if name in ("kernel", "k1_roundtrip"):
            # the 12-arg ABI form the lifter emits
            sig = {"arg0": "*i8", "arg1": "*i8", "arg2": "*fp32",
                   "arg3": "*fp32", "arg4": "*fp32", "arg5": "*fp32",
                   "arg6": "i32", "arg7": "i32", "arg8": "i32",
                   "arg9": "i32", "arg10": "i32", "arg11": "i32"}
        if name == "k3_mmad":
            sig = {"arg0": "*fp16", "arg1": "*fp16",
                   "arg2": "*fp32", "arg3": "i32"}
        try:
            src = TLASTSource(fn, sig, constexprs={})
            compiled = triton.compile(src, target=target)
            results[name] = ("OK", "")
            keys = list(getattr(compiled, "asm", {}).keys())
            print(f"{name}: COMPILE OK; asm keys = {keys}")
            meta = getattr(compiled, "metadata", None)
            (out_dir / f"{name}.metadata.txt").write_text(str(meta))
            for key, blob in getattr(compiled, "asm", {}).items():
                blob = blob if isinstance(blob, str) else str(blob)
                (out_dir / f"{name}.{key}.txt").write_text(blob)
                print(f"  {key}: {len(blob)} bytes")
        except Exception as e:
            chain = [f"{type(e).__name__}: {str(e)[:4000]}"]
            cause = e.__cause__
            while cause:
                out = getattr(cause, "output", None)
                err = getattr(cause, "stderr", None)
                if out:
                    chain.append("PROC OUT:\n" + out.decode(errors="replace")
                                 if isinstance(out, bytes)
                                 else "PROC OUT:\n" + str(out))
                if err:
                    chain.append("PROC ERR:\n" + err.decode(errors="replace")
                                 if isinstance(err, bytes)
                                 else "PROC ERR:\n" + str(err))
                chain.append(f"CAUSE {type(cause).__name__}: "
                             f"{str(cause)[:4000]}")
                cause = cause.__cause__
            results[name] = ("FAILED", "\n".join(chain))
            (out_dir / f"{name}.error.txt").write_text("\n".join(chain))
            print(f"{name}: COMPILE FAILED")
            tail = "\n".join(chain)[-1500:]
            print(tail)

    print("\n==== summary ====")
    for name, (st, _) in results.items():
        print(f"{name}: {st}")


if __name__ == "__main__":
    main()
