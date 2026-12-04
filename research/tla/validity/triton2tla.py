"""triton2tla.py — translate the triton-ascend ttadapter (standard @triton.jit
compile) into an @tla.jit kernel.

Pipeline:  @triton.jit --(triton-ascend, normal frontend)--> ttadapter.mlir
           --(this script)--> @tla.jit Python --(TLA frontend)--> ttadapter'

Recognized ttadapter forms (the GEMM archetype):
  tensor.empty + linalg.fill(0)          -> tla.alloc_buffer(..., space="l0c")
  memref.reinterpret_cast + memref.copy  -> tla.view(gm tile) +
                                            tla.load_gm_to_l1
  linalg.matmul ins(...) outs(acc)       -> tla.cube.mmad(a, b, acc,
                                            clear_accum=False)
  arith.* index math                     -> verbatim Python
  scf.for ... iter_args                  -> Python for-loop
  bufferization.materialize_in_destination -> tla.store_l0c_to_gm
  %argN (N>=11) grid/pid args            -> tl.program_id(k)
"""

import argparse
import re


def var(ssa):
    name = re.sub(r"[^0-9a-zA-Z_]", "_", ssa.strip().lstrip("%"))
    m = re.fullmatch(r"arg(\d+)", name)
    if m:
        n = int(m.group(1))
        return f"arg{n - 2}" if n < N_PARAMS else "v" + name
    return "v" + name


N_PARAMS = 14  # set per-function in translate()


def num(tok):
    tok = tok.strip()
    if tok.startswith("%"):
        return var(tok)
    return tok


ET = {"i32": "tl.int32", "i16": "tl.float16", "f32": "tl.float32",
      "f16": "tl.float16", "i8": "tl.int8"}
SP = {"cc": "l0c", "cbuf": "l1"}


def translate(text):
    out = []
    out.append('"""Auto-translated from the triton-ascend ttadapter'
               ' (triton2tla.py)."""')
    out.append("import triton")
    out.append("import triton.language as tl")
    out.append("import triton.language.extra.tla as tla")
    out.append("")
    out.append("")
    out.append("@tla.jit")

    kname = None
    in_func = False
    n_params = 0
    n_user = 0
    param_types = []
    acc_var = None
    matmul_count = 0
    inside_for = False
    first_phase = True
    grid_used = {}
    ssa_defs = {}      # var -> ("muli"|"addi"|"other", op-a, op-b)
    for_def_order = []

    for raw in text.splitlines():
        line = raw.rstrip()
        st = line.strip()

        fm = re.match(r"func\.func\s+@([\w.]+)\(", st)
        if fm:
            kname = fm.group(1)
            params = re.findall(r"%arg(\d+)\s*:\s*([^,}]+)", st)
            n_params = len(params)
            global N_PARAMS
            N_PARAMS = n_params
            n_user = max(n_params - 8, 0)
            # the runtime scalars become tl.constexpr: TLA views need
            # static (specialized) strides
            plist = []
            for i, (an, at) in enumerate(params[2:2 + n_user]):
                mt = re.match(r"memref<\?x(\w+)>", at.strip())
                if mt:
                    plist.append(f"arg{i}")
                else:
                    plist.append(f"arg{i}: tl.constexpr")
            out.append("def %s(%s):" % (kname, ", ".join(plist)))
            # the user arg types (after the 2 system args)
            sig = []
            for i, (an, at) in enumerate(params[2:2 + n_user]):
                mt = re.match(r"memref<\?x(\w+)>", at.strip())
                t = ("*" + {"f32": "fp32", "f16": "fp16",
                            "i8": "i8"}.get(mt.group(1), mt.group(1))
                     if mt else at.strip())
                sig.append(f'"arg{i}": "{t}"')
            out.append("# SIG: {" + ", ".join(sig) + "}")
            in_func = True
            continue
        if not in_func:
            continue

        # constants
        m = re.match(r"(%[\w.-]+)\s*=\s*arith\.constant\s+(\S+)\s*:", st)
        if m:
            val = m.group(2)
            if val == "true":
                val = "True"
            elif val == "false":
                val = "False"
            elif "e" in val or "." in val:
                val = str(float(val))
            out.append(f"    {var(m.group(1))} = {val}")
            continue

        # grid/pid args: the i32 args beyond the user scalars = the grid
        # (the frontend hoists tl.program_id into ABI args; we re-derive)
        # handled by the pid-detection below (the muli by BLOCK sizes)

        # tensor.empty + linalg.fill -> the l0c accumulator
        m = re.match(r"(%[\w.-]+)\s*=\s*tensor\.empty.*tensor<([^>]+)>", st)
        if m:
            continue
        m = re.match(r"(%[\w.-]+)\s*=\s*linalg\.fill\s+ins\((%[\w.-]+)"
                     r"\s*:\s*\w+\)\s+outs\((%[\w.-]+)\s*:\s*tensor<([^>]+)>",
                     st)
        if m:
            shape = [x for x in m.group(4).split("x")[:-1]]
            acc_var = m.group(1)
            out.append("    with tla.scope.cube():")
            out.append(f"        {var(m.group(1))} = tla.alloc_buffer("
                       f"[{', '.join(shape)}], tl.float32, space=\"l0c\")  "
                       f"# acc init (was linalg.fill)")
            inside_for = False
            first_phase = False
            continue

        # the K-loop: scf.for ... iter_args(%acc = %init)
        m = re.match(r"(%[\w.-]+)\s*=\s*scf\.for\s+(%[\w.-]+)\s*=\s*"
                     r"(%[\w.-]+)\s+to\s+(%[\w.-]+)\s+step\s+"
                     r"(%[\w.-]+)\s+iter_args\((%[\w.-]+)\s*=\s*"
                     r"(%[\w.-]+)\)", st)
        if m:
            iv = var(m.group(2))
            lo, hi, step = num(m.group(3)), num(m.group(4)), num(m.group(5))
            acc_v = var(m.group(6))
            init_v = var(m.group(7))
            out.append(f"        {acc_v} = {init_v}  # iter_args binding")
            out.append(f"        for {iv} in range({lo}, {hi} + 1, {step}):")
            for_result = var(m.group(1))
            inside_for = True
            continue
        m = re.match(r"scf\.yield\s+(%[\w.-]+)", st)
        if m:
            y = var(m.group(1))
            if for_result and y != for_result:
                out.append(f"        {for_result} = {y}  # the loop result")
            inside_for = False
            continue
        if st.startswith("}"):
            continue
        ind = "            " if inside_for else "        "

        # the tile staging: reinterpret_cast + alloc + copy -> view + load
        m = re.match(r"(%[\w.-]+)\s*=\s*memref\.reinterpret_cast\s+(%arg\d+)"
                     r"\s+to\s+offset:\s*\[([^\]]*)\],\s*sizes:\s*\[([^\]]*)\]"
                     r",\s*strides:\s*\[([^\]]*)\]", st)
        if m:
            offs = [num(x) for x in m.group(3).split(",") if x.strip()]
            sizes = [num(x) for x in m.group(4).split(",") if x.strip()]
            strides = [num(x) for x in m.group(5).split(",") if x.strip()]
            # the flat element offset -> the per-dim: the flat = the
            # addi(row-part, col-part) where the row-part = the muli
            if len(offs) == 1 and len(sizes) == 2 and offs[0] in ssa_defs:
                dop, a, b = ssa_defs[offs[0]]
                if dop == "addi" and a in ssa_defs \
                        and ssa_defs[a][0] == "muli":
                    offs = [ssa_defs[a][1], b]
            et = "tl.float32"
            src = var(m.group(2))
            # the pid args (beyond the user scalars) -> tl.program_id
            offs2 = []
            for o in offs:
                m2 = re.match(r"arg(\d+)", o)
                if m2 and int(m2.group(1)) >= 2 + n_user and \
                        var(o) not in ("",):
                    # the grid args: the index among the extras
                    gi = int(m2.group(1)) - (2 + n_user)
                    offs2.append(f"tl.program_id({gi})")
                else:
                    offs2.append(o)
            out.append(f"{ind}{var(m.group(1))}_gm = tla.view({src}, "
                       f"shape=[{', '.join(sizes)}], "
                       f"strides=[{', '.join(strides)}], "
                       f"offsets=[{', '.join(offs2)}], space=\"gm\")")
            continue
        m = re.match(r"(%[\w.-]+)\s*=\s*memref\.alloc\(\)\s*:\s*"
                     r"memref<([^>]+)>", st)
        if m:
            parts = m.group(2).split(",")[0].split("x")
            shape = [x for x in parts[:-1] if x.isdigit()] or ["1"]
            et = ET.get(parts[-1].strip(), "tl.float32")
            out.append(f"{ind}{var(m.group(1))} = tla.alloc_buffer("
                       f"[{', '.join(shape)}], {et}, space=\"l1\")")
            continue
        if st.startswith("memref.copy"):
            ins = re.search(r"ins\((%[\w.-]+)", st)
            outs = re.search(r"outs\((%[\w.-]+)", st)
            if ins and outs:
                src, dst = var(ins.group(1)), var(outs.group(1))
                out.append(f"{ind}tla.load_gm_to_l1({src}_gm, {dst})  "
                           f"# was memref.copy (the gm tile staging)")
            continue
        m = re.match(r"(%[\w.-]+)\s*=\s*bufferization\.to_tensor\s+(%[\w.-]+)",
                     st)
        if m:
            out.append(f"{ind}{var(m.group(1))} = {var(m.group(2))}")
            continue
        if st.startswith("memref.copy"):
            continue

        # linalg.matmul -> mmad
        m = re.match(r"(%[\w.-]+)\s*=\s*linalg\.matmul\s+.*?"
                     r"ins\((%[\w.-]+),\s*(%[\w.-]+)\s*:.*?\)\s*"
                     r"outs\((%[\w.-]+)\s*:", st)
        if m:
            a, b = var(m.group(2)), var(m.group(3))
            acc_v = var(m.group(4))
            matmul_count += 1
            out.append(f"{ind}tla.cube.mmad({a}, {b}, {acc_v}, "
                       f"clear_accum=False)  # was linalg.matmul")
            continue

        # the materialize (the C-store)
        m = re.match(r"scf\.yield\s+(%[\w.-]+)", st)
        if m:
            y = var(m.group(1))
            if for_result and y != for_result:
                out.append(f"        {for_result} = {y}  # the loop result")
            inside_for = False
            continue
        m = re.match(r"bufferization\.materialize_in_destination\s+(%[\w.-]+)"
                     r"\s+in\s+writable\s+(%[\w.-]+)", st)
        if m:
            out.append(f"        tla.store_l0c_to_gm({var(m.group(1))}, "
                       f"{var(m.group(2))}_gm)  # was the C-store")
            continue
        if st.startswith("bufferization."):
            continue

        m = re.match(r"(%[\w.-]+)\s*=\s*arith\.addf\s+(%[\w.-]+),\s*"
                     r"(%[\w.-]+)", st)
        if m:
            # the acc += the matmul is already inside the mmad (clear_accum=
            # False); the addf result aliases the accumulator
            out.append(f"{ind}{var(m.group(1))} = {var(m.group(2))}  "
                       f"# the addf folded into the mmad")
            continue

        # the grid args: the IR's argN (N >= 2 + n_user) = the hoisted
        # tl.program_id values; map by the usage order
        gm = re.match(r"(%[\w.-]+)\s*=\s*arith\.\w+\s+.*?(%arg(\d+))", st)
        if gm and int(gm.group(3)) >= 2 + n_user \
                and int(gm.group(3)) < n_params:
            gi = grid_used.setdefault(int(gm.group(3)), len(grid_used))
            out.append(f"        {var(gm.group(1))} = tl.program_id({gi}) "
                       f"  # was %arg{gm.group(3)} (the hoisted grid arg)")
            continue

        m = re.match(r"(%[\w.-]+)\s*=\s*arith\.(muli|addi)\s+(.*)", st)
        if m:
            m2 = re.match(r"(%[\w.-]+),\s*(%[\w.-]+|\d+)\s*:", m.group(3))
            if m2:
                ssa_defs[var(m.group(1))] = (m.group(2), var(m2.group(1))
                                             if m2.group(1).startswith("%")
                                             else num(m2.group(1)),
                                             var(m2.group(2))
                                             if m2.group(2).startswith("%")
                                             else num(m2.group(2)))

        # the arith index math -> the verbatim python
        m = re.match(r"(%[\w.-]+)\s*=\s*arith\.(muli|addi|index_cast|subi"
                     r"|divsi|extsi)\s+(.*)", st)
        if m:
            dst, _, rest = m.group(1), m.group(2), m.group(3)
            # the index_cast: %x : i32 to index -> %x
            m2 = re.match(r"(%[\w.-]+)\s*:\s*\w+\s+to\s+\w+", rest)
            if m2:
                out.append(f"{ind if not first_phase else '    '}"
                           f"{var(dst)} = {var(m2.group(1))}")
                continue
            m2 = re.match(r"(%[\w.-]+),\s*(%[\w.-]+|\d+)\s*:", rest)
            if m2:
                a, b = var(m2.group(1)), num(m2.group(2))
                opmap = {"muli": "*", "addi": "+", "subi": "-",
                         "divsi": "//", "extsi": "+"}
                out.append(f"{ind if not first_phase else '    '}"
                           f"{var(dst)} = ({a} {opmap[m.group(2)]} {b})")
                continue
        out.append(f"{ind}# SKIP: {st[:70]}")

    out.append("")
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("-o", "--out", required=True)
    args = ap.parse_args()
    text = open(args.input).read()
    open(args.out, "w").write(translate(text))
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
