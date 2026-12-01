"""Generate one probe kernel per public tla.simd intrinsic.

Each probe is a minimal @tla.jit kernel calling exactly one intrinsic,
so the frontend's ttadapter for that probe contains exactly the ave.hir
ops that intrinsic lowers to.  Probes that fail to trace are recorded
and skipped (the intrinsic's arg pattern needs refinement).
"""

import inspect
import re


def probe_src(fname, fn):
    """Return the probe-kernel source for one tla.simd function."""
    sig = inspect.signature(fn)
    params = [p for p in sig.parameters if p != "_semantic"]
    # the mask-selects take an i1 vector first: build it via a compare
    if fname in ("psel", "vsel"):
        return ('import triton\nimport triton.language as tl\n'
                'import triton.language.extra.tla as tla\n\n\n'
                '@tla.jit\ndef probe_%s(arg0):\n'
                '    with tla.scope.simd():\n'
                '        buf = tla.alloc_buffer([64], tl.float32, space="ub")\n'
                '        v = tla.simd.vlds(buf, [0])\n'
                '        m1 = tla.simd.vcmps(v, 2.0)\n'
                '        r = tla.simd.%s(m1, v, v)\n'
                '        tla.simd.vsts(buf, [0], r)\n' % (fname, fname), None)
    args = []
    tuple_ret = "tuple" in str(sig.return_annotation)
    i1_ret = False
    for p in params:
        d = sig.parameters[p].default
        if d is not inspect.Parameter.empty:
            continue  # has a default: omit
        n = p.lower()
        if n in ("ptr", "ptr_or_buffer"):
            args.append("buf")
        elif n in ("src", "src0", "lhs", "vector", "acc", "src1", "rhs",
                   "src_", "src2"):
            args.append("v")
        elif n in ("scalar", "value", "alpha"):
            args.append("2" if fname in ("vaddc", "vsubc", "vshls",
                                         "tail_mask") else "2.0")
        elif n in ("index",):
            args.append("uv")
        elif n == "kind":
            args.append('"add"')
        elif n == "stride":
            args.append("1")
        elif n in ("dtype", "elem", "valuedtype"):
            args.append("tl.float32")
        elif n == "target_dtype":
            args.append("tl.float32" if fname == "vextf" else "tl.float16")
        elif n == "dtype_str":
            args.append('"f32"')
        elif n in ("offsets", "offsets_or_val"):
            args.append("[0]" if fname == "vlds" else "v")
        elif n in ("n", "lanes"):
            args.append("64")
        elif n == "scope":
            args.append("tla.sync.PIPE.V")
        elif n == "elem_width":
            args.append("8")
        elif n == "base":
            args.append("0")
        elif n == "regs":
            args.append("(v, v)")
        elif n == "mask":
            args.append("m1")
        else:
            return None, f"unhandled required param {p}"
    if fname in ("pnot",):
        args = ["m1"]
    if fname in ("por", "pxor", "pand"):
        args = ["m1", "m1b"]
    if fname == "psel":
        args = ["m1", "m1b", "m1"]
    if fname == "vsstb":
        args = ["v", "buf2[0, 0]", "1"]
    # decide the result plumbing
    if fname in ("vaddc", "vsubc"):
        sink = "r0, r1 = r\n        tla.simd.vsts(ibuf, [0], r0)"
        body = f"        r = tla.simd.{fname}(iv, iv)"
    elif fname in ("vcmp", "vcmps"):
        sink = ("r2 = tla.simd.vsel(r, v, v)\n"
                "        tla.simd.vsts(buf, [0], r2)")
        i1_ret = True
    elif fname in ("pld", "vlds", "vld"):
        sink = "tla.simd.vsts(buf, [0], r)"
    elif fname in ("pnot", "por", "pxor", "pand", "psel"):
        sink = ("r2 = tla.simd.vsel(r, v, v)\n"
                "        tla.simd.vsts(buf, [0], r2)")
    elif fname in ("vsts", "pst", "vsstb"):
        sink = ""
    else:
        sink = "tla.simd.vsts(buf, [0], r)"
    call = f"tla.simd.{fname}({', '.join(args)})"
    if fname in ("vshls",):
        call = f"tla.simd.{fname}(iv, 2, mask=m1b)"
        sink = "tla.simd.vsts(ibuf, [0], r)"
    body = f"        r = {call}"
    if fname == "vunpack":
        call = "tla.simd.vunpack(iv, tl.int32)"
        sink = "tla.simd.vsts(ibuf, [0], r)"
        body = f"        r = {call}"
    if fname in ("vsts", "pst", "vsstb"):
        body = f"        {call}"
    prelude = ""
    if fname == "vsstb":
        args = ["v", "buf2[0, 0]", "1"]
    src = f'''import triton
import triton.language as tl
import triton.language.extra.tla as tla


@tla.jit
def probe_{fname}(arg0):
    with tla.scope.simd():
        buf = tla.alloc_buffer([64], tl.float32, space="ub")
        ibuf = tla.alloc_buffer([64], tl.int32, space="ub")
        buf2 = tla.alloc_buffer([8, 8], tl.float32, space="ub")
        ubuf = tla.alloc_buffer([64], tl.uint32, space="ub")
        v = tla.simd.vlds(buf, [0])
        iv = tla.simd.vlds(ibuf, [0])
        uv = tla.simd.vlds(ubuf, [0])
        m1 = tla.simd.vcmps(v, 2.0)
        m1b = tla.simd.vcmps(iv, 2)
{prelude}{body}
        {sink}
'''
    return src, None


def main():
    import triton.language.extra.tla as tla
    from triton.language.extra.tla import simd as S

    fns = []
    for name, obj in vars(S).items():
        if name.startswith("_") or not inspect.isfunction(obj):
            continue
        if getattr(obj, "__module__", "") != S.__name__:
            continue
        fns.append((name, obj))
    fns.sort()
    print(f"{len(fns)} public functions in tla.simd")

    import os
    os.makedirs("probes", exist_ok=True)
    ok, skip = [], []
    for name, fn in fns:
        src, err = probe_src(name, fn)
        if src is None:
            skip.append((name, err))
            continue
        with open(f"probes/probe_{name}.py", "w") as f:
            f.write(src)
        ok.append(name)
    print(f"generated {len(ok)} probes; skipped {len(skip)}:")
    for name, err in skip:
        print(f"  {name}: {err}")


if __name__ == "__main__":
    main()
