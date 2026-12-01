"""Primitive ttadapter -> @tla.jit compiler.

VERY primitive by design: line-regex, single pass, no def-tracking, no
state analysis.  Every ttadapter op maps 1:1 onto its tla API call (the
ave intrinsics: tla.simd.vlds/vsts/vadd/... , tla.sync.*, tla.cube.mmad).
bishengir-compile is never invoked; validation = recompile the emitted
Python with the triton TLA frontend and diff the regenerated ttadapter
against the input (byte-identical = the compiler is a faithful inverse).

Usage: ttadapter_to_tla.py <input.mlir> -o <out.py>
"""

import argparse
import re


def var(ssa):
    name = re.sub(r"[^0-9a-zA-Z_]", "_", ssa.strip().lstrip("%"))
    m = re.fullmatch(r"arg(\d+)", name)
    if m:
        n = int(m.group(1))
        # the IR's arg0/1 = the system args; argN (N>=2) = the user arg(N-2)
        return f"arg{n - 2}" if n >= 2 else name
    return "v" + name


ET = {"i64": "tl.int64", "i32": "tl.int32", "i16": "tl.float16",
      "i8": "tl.int8", "f32": "tl.float32", "f16": "tl.float16",
      "bf16": "tl.bfloat16"}
SP = {"cc": "l0c", "cbuf": "l1", "ca": "l0a", "cb": "l0b"}

BIN_AVE = {"ave.hir.vadd": "vadd", "ave.hir.vsub": "vsub",
           "ave.hir.vmul": "vmul", "ave.hir.vsel": "vsel",
           "ave.hir.vmin": "vmin", "ave.hir.vmax": "vmax",
           "ave.hir.vand": "vand", "ave.hir.vor": "vor",
           "ave.hir.vxor": "vxor"}


def num(tok):
    """'%c16' -> 'vc16'; '16' -> '16'; the f-literals pass through."""
    tok = tok.strip()
    if tok.startswith("%"):
        return var(tok)
    return tok


def compile_ttadapter(text, user_args=None):
    out = []
    out.append('"""Auto-generated from ttadapter MLIR (ttadapter_to_tla.py)."""')
    out.append("import triton")
    out.append("import triton.language as tl")
    out.append("import triton.language.extra.tla as tla")
    out.append("")
    out.append("")
    out.append("@tla.jit")

    kname = None
    in_func = False
    scope_type = None   # 'CUBE' / 'VECTOR' — decided by a region pre-scan
    region = None       # collected region lines

    def flush_region():
        """Emit the collected scope.region with its with-header."""
        nonlocal region, scope_type
        if region is None:
            return
        body = region
        close = (body[-1].strip() if body
                 and body[-1].strip().startswith("}") else "")
        t = "CUBE" if "CUBE" in close else "VECTOR"
        with_ = "tla.scope.cube()" if t == "CUBE" else "tla.scope.simd()"
        out.append(f"    with {with_}:")
        for raw in body[:-1] if close else body:
            line = emit_op(raw, indent="        ")
            if line:
                out.append(line)
        region = None

    def emit_op(line, indent):
        """Map one ttadapter op line onto its tla call."""
        ind = indent
        st = line.strip()
        if not st or st == "}":
            return None
        if st.startswith("scope.return"):
            return None
        if st == "return":
            return None
        if st.startswith("scope.scope"):
            return None  # the region header (the body is flushed directly)

        m = re.match(r"(?:%([\w.-]+)\s*=\s*)?([a-z][\w]*(?:\.[\w.]+)?)\s*(.*)",
                     st)
        if not m:
            return f"{ind}# SKIP: {st[:80]}"
        dst, op, rest = m.group(1), m.group(2), m.group(3)
        d = f"{var(dst)} = " if dst else ""

        # ---- constants ----
        if op == "arith.constant":
            val = rest.split(":")[0].strip()
            if val == "true":
                val = "True"
            elif val == "false":
                val = "False"
            elif "e" in val or "." in val:
                val = str(float(val))
            return f"{ind}{var(dst)} = {val}"

        # ---- views ----
        if op == "memref.reinterpret_cast":
            src = re.match(r"\s*%([\w.-]+)", rest).group(1)
            offs = re.search(r"offset:\s*\[([^\]]*)\]", rest)
            sizes = re.search(r"sizes:\s*\[([^\]]*)\]", rest)
            strides = re.search(r"strides:\s*\[([^\]]*)\]", rest)
            offs_v = [num(x) for x in (offs.group(1).split(",")
                                       if offs else ["0"]) if x.strip()]
            sizes_v = [x.strip() for x in sizes.group(1).split(",")]
            strides_v = [x.strip() for x in strides.group(1).split(",")]
            # pad the flat offsets to the shape rank (leading zeros)
            while len(offs_v) < len(sizes_v):
                offs_v.insert(0, "0")
            return (f"{ind}{d}tla.view({var('%' + src)}, "
                    f"shape=[{', '.join(sizes_v)}], "
                    f"strides=[{', '.join(strides_v)}], "
                    f"offsets=[{', '.join(offs_v)}])")

        # ---- allocations ----
        if op == "memref.alloc":
            mt = re.search(r"memref<([^,>]+)", rest)
            parts = mt.group(1).split("x")
            shape = [x for x in parts[:-1] if x.isdigit()] or ["1"]
            sp = re.search(r"#hivm\.address_space<(\w+)>", rest)
            spname = SP.get(sp.group(1).lower(),
                            sp.group(1).lower()) if sp else "ub"
            et = ET.get(parts[-1].strip(), "tl.float32")
            return (f"{ind}{d}tla.alloc_buffer([{', '.join(shape)}], {et}, "
                    f'space="{spname}")')

        # ---- DMA ----
        if op in ("hivm.hir.load", "hivm.hir.store", "hivm.hir.copy",
                  "hivm.hir.nd2nz"):
            ins = re.search(r"ins\((%[\w.-]+)", rest)
            outs = re.search(r"outs\((%[\w.-]+)", rest)
            src = var(ins.group(1)) if ins else "None"
            dst2 = var(outs.group(1)) if outs else "None"
            note = "" if op == "hivm.hir.copy" else f"  # was {op}"
            return f"{ind}tla.copy({src}, {dst2}){note}"

        # ---- sync ----
        if op in ("hivm.hir.set_flag", "hivm.hir.wait_flag"):
            toks = re.findall(r"<(PIPE_\w+|EVENT_ID\w+)>", rest)
            pipes = [t for t in toks if t.startswith("PIPE")]
            ev = next((int(t.replace("EVENT_ID", "")) for t in toks
                       if t.startswith("EVENT_ID")), 0)
            fn = "set_flag" if op.endswith("set_flag") else "wait_flag"
            args = ", ".join(f"tla.sync.PIPE.{p}" for p in pipes)
            return f"{ind}tla.sync.{fn}({args}, {ev})"

        # ---- ave intrinsics ----
        if op == "ave.hir.vload":
            body = re.sub(r"^<[^>]*>\s*", "",
                          re.sub(r"\s*:.*$", "", rest)).strip()
            mb = re.match(r"%([\w.-]+)\[([^\]]*)\]", body)
            base = var("%" + mb.group(1))
            idx = mb.group(2).strip()
            return f"{ind}{d}tla.simd.vlds({base}, [{num(idx)}])"

        if op == "ave.hir.masked_store":
            body = re.sub(r"\{[^{}]*\}", "",
                          re.sub(r"^<[^>]*>\s*", "",
                                 re.sub(r"\s*:.*$", "", rest))).strip()
            toks = [t.strip() for t in re.split(r",(?=\s*%)", body)]
            mb = re.match(r"%([\w.-]+)\[([^\]]*)\]", toks[0])
            base = var("%" + mb.group(1))
            idx = mb.group(2).strip()
            mask = var(toks[1])
            val = var(toks[2])
            return (f"{ind}tla.simd.vsts({base}, [{num(idx)}], {val}, "
                    f"mask={mask})")

        if op == "ave.hir.pge":
            return f"{ind}{d}None  # was {op} <ALL>"

        if op == "ave.hir.broadcast":
            # broadcast %scalar, %mask : f32, vector<Nxi1> -> vector<Nxf32>
            body = re.sub(r"\s*:.*$", "", rest).strip()
            toks = [t.strip() for t in body.split(",") if t.strip()]
            scalar = num(toks[0])
            mask = var(toks[1])
            et = re.search(r"->\s*vector<\d+x(\w+)>", rest)
            etname = ET.get(et.group(1) if et else "f32", "tl.float32")
            return (f"{ind}{d}tla.simd.vdup({scalar}, {etname}, "
                    f"mask={mask})")

        if op == "ave.hir.scalar_broadcast":
            body = re.sub(r"\s*:.*$", "", rest).strip()
            toks = [t.strip() for t in body.split(",") if t.strip()]
            scalar = num(toks[0])
            et = re.search(r"->\s*vector<\d+x(\w+)>", rest)
            etname = ET.get(et.group(1) if et else "f32", "tl.float32")
            return f"{ind}{d}tla.simd.vdup({scalar}, {etname})"

        if op in BIN_AVE:
            body = re.sub(r"\s*:.*$", "", rest).strip()
            toks = [t.strip() for t in body.split(",") if t.strip()]
            a, b = var(toks[0]), var(toks[1])
            mask = var(toks[2]) if len(toks) > 2 else "None"
            return f"{ind}{d}tla.simd.{BIN_AVE[op]}({a}, {b}, mask={mask})"

        # ---- cube ----
        if op == "hivm.hir.mmadL1":
            ins = re.search(r"ins\(([^)]*)\)", rest).group(1)
            outs = re.search(r"outs\((%[\w.-]+)", rest)
            itoks = [t.strip() for t in ins.split(",") if t.strip()]
            a, b, flag = (var(itoks[0]), var(itoks[1]), var(itoks[2]))
            acc = var(outs.group(1))
            return (f"{ind}tla.cube.mmad({a}, {b}, {acc}, "
                    f"clear_accum={flag})")

        return f"{ind}# SKIP: {st[:80]}"

    # ---- main pass ----
    for raw in text.splitlines():
        line = raw.rstrip()
        st = line.strip()

        fm = re.match(r"func\.func\s+@([\w.]+)\(", st)
        if fm:
            kname = fm.group(1)
            # the def = the user args: --user-args N for the exact ABI, else
            # the body-referenced ones (the frontend adds the 2 system args
            # and the i32 padding itself)
            if user_args:
                out.append("def %s(%s):" % (kname, ", ".join(
                    f"arg{i}" for i in range(user_args))))
            else:
                body_start = text.index(line)
                after = text.index("\n", body_start) + 1
                used = sorted({int(n) for n in
                               re.findall(r"%arg(\d+)", text[after:])
                           if int(n) >= 2})
                out.append(f"def {kname}({', '.join(
                    f'arg{n - 2}' for n in used)}):")
            in_func = True
            continue
        if not in_func:
            continue
        if st.startswith("} {") and "func_core_type" in st:
            in_func = False
            flush_region()
            out.append("")
            continue

        if st.startswith("scope.scope"):
            region = []
            continue
        if region is not None:
            region.append(line)
            if st.startswith("}"):
                flush_region()
            continue
        emitted = emit_op(line, indent="    ")
        if emitted:
            out.append(emitted)

    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--user-args", type=int, default=None,
                    help="emit exactly N user args (the exact-ABI mode)")
    args = ap.parse_args()
    text = open(args.input).read()
    open(args.out, "w").write(compile_ttadapter(text, args.user_args))
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
