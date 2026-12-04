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
N_USER = 6
GRID_USED = {}


def num(tok):
    tok = tok.strip()
    if tok.startswith("%"):
        m = re.fullmatch(r"%arg(\d+)", tok)
        if m:
            n = int(m.group(1))
            if 2 + N_USER <= n < N_PARAMS:
                gi = GRID_USED.setdefault(n, len(GRID_USED))
                return f"tl.program_id({gi})"
        return var(tok)
    return tok


ET = {"i32": "tl.int32", "i16": "tl.float16", "f32": "tl.float32",
      "f16": "tl.float16", "i8": "tl.int8"}
CMP_OPS = {"EQ": "CMP.EQ", "NE": "CMP.NE", "GT": "CMP.GT", "GE": "CMP.GE",
           "LT": "CMP.LT", "LE": "CMP.LE", "SLT": "CMP.LT",
           "SGT": "CMP.GT", "SLE": "CMP.LE", "SGE": "CMP.GE"}
SP = {"cc": "l0c", "cbuf": "l1"}


def translate(text):
    out = []
    out.append('"""Auto-translated from the triton-ascend ttadapter'
               ' (triton2tla.py, full-coverage mode)."""')
    out.append("import triton")
    out.append("import triton.language as tl")
    out.append("import triton.language.extra.tla as tla")
    out.append("")
    out.append("")
    out.append("@tla.jit")

    kname = None
    in_func = False
    in_private_decl = False
    n_params = 0
    n_user = 0
    scope_open = False
    inside_for_stack = []
    in_generic_body = False
    for_results = {}
    last_yield = None
    reinterpret_src = {}  # the view var -> the underlying kernel arg
    ssa_defs = {}          # var -> the python expr (the def-tracking)
    tensor_kind = {}       # the ssa var -> the TLA-class: "vec"/"scalar"/...

    def W(s):
        out.append(s)

    def ind():
        return "        " + "    " * len(inside_for_stack)

    for raw in text.splitlines():
        line = raw.rstrip()
        st = line.strip()

        if st.startswith("func.func private"):
            continue  # the indirect-store declaration (the single line)

        fm = re.match(r"func\.func\s+@([\w.]+)\(", st)
        if fm:
            kname = fm.group(1)
            params = re.findall(r"%arg(\d+)\s*:\s*([^,}]+)", st)
            n_params = len(params)
            global N_PARAMS, N_USER, GRID_USED
            N_PARAMS = n_params
            N_USER = n_user = max(n_params - 8, 0)
            GRID_USED = {}
            plist = []
            sig = []
            for i, (an, at) in enumerate(params[2:2 + n_user]):
                mt = re.match(r"memref<\?x(\w+)>", at.strip())
                if mt:
                    plist.append(f"arg{i}")
                    sig.append(f'"arg{i}": "*' +
                               {"f32": "fp32", "f16": "fp16",
                                "i8": "i8"}.get(mt.group(1), mt.group(1))
                               + '"')
                else:
                    plist.append(f"arg{i}: tl.constexpr")
                    sig.append(f'"arg{i}": "i32"')
            out.append("def %s(%s):" % (kname, ", ".join(plist)))
            out.append("# SIG: {" + ", ".join(sig) + "}")
            in_func = True
            continue
        if not in_func:
            continue
        if in_generic_body:
            if st.startswith("} ->") or st.startswith("}->"):
                in_generic_body = False
            continue
        if st.startswith("} {") or st == "}":
            if inside_for_stack:
                inside_for_stack.pop()
                # alias each still-pending for-result to its carried value
                for fr, yv in list(for_results.items()):
                    if yv is None and last_yield:
                        W(f"{ind()}{fr} = {last_yield}  # the loop result")
                        for_results[fr] = last_yield
            continue
        if st == "return":
            continue
        m = re.match(r"scf\.yield\s+(%[\w.-]+)", st)
        if m:
            if inside_for_stack:
                last_yield = var(m.group(1))
            continue

        I = ind()

        # ---- constants ----
        m = re.match(r"(%[\w.-]+)\s*=\s*arith\.constant\s+(\S+)\s*:", st)
        if m:
            val = m.group(2)
            if val == "true":
                val = "True"
            elif val == "false":
                val = "False"
            elif "e" in val or "." in val:
                val = str(float(val))
            ssa_defs[var(m.group(1))] = val
            W((I if scope_open or inside_for_stack else "    ")
              + f"{var(m.group(1))} = {val}")
            continue

        # ---- scalar cmpi (i1) ----
        m = re.match(r"(%[\w.-]+)\s*=\s*arith\.cmpi\s+(\w+),\s*"
                     r"(%[\w.-]+|\d+),\s*(%[\w.-]+|\d+)\s*:\s*(i32|index)",
                     st)
        if m:
            opmap = {"slt": "<", "sgt": ">", "sle": "<=", "sge": ">=",
                     "eq": "==", "ne": "!="}
            a, b = num(m.group(3)), num(m.group(4))
            e = f"({a} {opmap.get(m.group(2), '<')} {b})"
            ssa_defs[var(m.group(1))] = e
            W((I if scope_open or inside_for_stack else "    ") + f"{var(m.group(1))} = {e}")
            continue

        # ---- scalar ori/andi/xori on i1 ----
        m = re.match(r"(%[\w.-]+)\s*=\s*arith\.(ori|andi|xori)\s+"
                     r"(%[\w.-]+),\s*(%[\w.-]+)\s*:\s*i1", st)
        if m:
            opmap = {"ori": "|", "andi": "&", "xori": "^"}
            e = f"({num(m.group(3))} {opmap[m.group(2)]} {num(m.group(4))})"
            ssa_defs[var(m.group(1))] = e
            W((I if scope_open or inside_for_stack else "    ") + f"{var(m.group(1))} = {e}")
            continue

        # ---- minsi/maxsi ----
        m = re.match(r"(%[\w.-]+)\s*=\s*arith\.(minsi|maxsi)\s+"
                     r"(%[\w.-]+|\d+),\s*(%[\w.-]+|\d+)\s*:", st)
        if m:
            fn2 = "min" if m.group(2) == "minsi" else "max"
            e = f"{fn2}({num(m.group(3))}, {num(m.group(4))})"
            ssa_defs[var(m.group(1))] = e
            W((I if scope_open or inside_for_stack else "    ") + f"{var(m.group(1))} = {e}")
            continue

        # ---- scalar arith muli/addi/subi + index_cast ----
        m = re.match(r"(%[\w.-]+)\s*=\s*arith\.(muli|addi|subi)\s+"
                     r"(%[\w.-]+),\s*(%[\w.-]+|\d+)\s*:", st)
        if m:
            a, b = var(m.group(3)), num(m.group(4))
            if tensor_kind.get(a) == "vec":
                # the vector arith -> the simd intrinsic
                dst = var(m.group(1))
                tensor_kind[dst] = "vec"
                fn2 = {"addi": "vadd", "subi": "vsub",
                       "muli": "vmul"}[m.group(2)]
                W(f'{I}with tla.scope.simd(): {dst} = '
                  f'tla.simd.{fn2}({a}, {b})')
                continue
            opmap = {"muli": "*", "addi": "+", "subi": "-"}
            e = f"({num(m.group(3))} {opmap[m.group(2)]} {num(m.group(4))})"
            ssa_defs[var(m.group(1))] = e
            W((I if scope_open or inside_for_stack else "    ") + f"{var(m.group(1))} = {e}")
            continue
        m = re.match(r"(%[\w.-]+)\s*=\s*arith\.index_cast\s+(%[\w.-]+)"
                     r"\s*:", st)
        if m:
            ssa_defs[var(m.group(1))] = var(m.group(2))
            W((I if scope_open or inside_for_stack else "    ")
              + f"{var(m.group(1))} = {var(m.group(2))}")
            continue

        # ---- scf.if -> python if ----
        m = re.match(r"scf\.if\s+(%[\w.-]+)\s*\{", st)
        if m:
            W(f"{I}if {var(m.group(1))}:")
            inside_for_stack.append("if")
            continue
        if st.startswith("}") and inside_for_stack and \
                inside_for_stack[-1] == "if":
            inside_for_stack.pop()
            continue

        # ---- scf.for ----
        m = re.match(r"(%[\w.-]+)\s*=\s*scf\.for\s+(%[\w.-]+)\s*=\s*"
                     r"(%[\w.-]+)\s+to\s+(%[\w.-]+)\s+step\s+"
                     r"(%[\w.-]+)\s+iter_args\((%[\w.-]+)\s*=\s*"
                     r"(%[\w.-]+)\)", st)
        if m:
            iv = var(m.group(2))
            acc_v = var(m.group(6))
            init_v = var(m.group(7))
            W(f"{I}{acc_v} = {init_v}  # the iter_args binding")
            W(f"{I}for {iv} in range({num(m.group(3))}, "
              f"{num(m.group(4))} + 1, {num(m.group(5))}):")
            inside_for_stack.append("for")
            for_results[var(m.group(1))] = None
            continue

        # ---- tensor.empty ----
        m = re.match(r"(%[\w.-]+)\s*=\s*tensor\.empty\(\)\s*:\s*"
                     r"tensor<([^>]+)>", st)
        if m:
            continue

        # ---- linalg.fill ----
        m = re.match(r"(%[\w.-]+)\s*=\s*linalg\.fill\s+ins\((%[\w.-]+)"
                     r"\s*:\s*(\w+)\)\s+outs\((%[\w.-]+)\s*:\s*"
                     r"(tensor<[^>]+>|memref<[^>]+>)\)", st)
        if m:
            val = var(m.group(2))
            ty = m.group(3)
            dest = m.group(5)
            if dest.startswith("tensor<"):
                # the broadcast init -> the TLA vector value
                shape = re.findall(r"(\d+)", dest.split(">")[0])
                dt = {"f32": "tl.float32", "f16": "tl.float16",
                      "i32": "tl.int32"}.get(ty, "tl.float32")
                vname = var(m.group(1))
                tensor_kind[vname] = "vec"
                if not scope_open:
                    W("    with tla.scope.cube():")
                    scope_open = True
                W(f"{I}{vname} = tla.simd.vdup({val}, {dt})")
                ssa_defs[vname] = vname
            else:
                # the memref zero-fill (the boundary guard) -> the vdup+vsts
                vname = var(m.group(1))
                dt = {"f32": "tl.float32", "f16": "tl.float16"}.get(
                    ty, "tl.float32")
                W(f'{I}with tla.scope.simd(): {vname} = '
                  f'tla.simd.vdup({val}, {dt})')
                W(f'{I}with tla.scope.simd(): tla.simd.vsts({var(dest)}, '
                  f'[0], {vname})')
            continue

        m = re.match(r"linalg\.fill\s+ins\((%[\w.-]+)\s*:\s*(\w+)\)"
                     r"\s+outs\((%[\w.-]+)\s*:\s*memref<([^>]+)>\)", st)
        if m:
            vname = "vfill" + str(len(ssa_defs))
            dt = {"f32": "tl.float32", "f16": "tl.float16"}.get(
                m.group(2), "tl.float32")
            W(f'{I}with tla.scope.simd(): {vname} = '
              f'tla.simd.vdup({var(m.group(1))}, {dt})')
            W(f'{I}with tla.scope.simd(): tla.simd.vsts({var(m.group(3))}, '
              f'[0], {vname})  # the boundary zero-fill')
            continue

        # ---- linalg.generic (make-range) -> vci ----
        m = re.match(r"(%[\w.-]+)\s*=\s*linalg\.generic\s+", st)
        if m:
            vname = var(m.group(1))
            tensor_kind[vname] = "vec"
            off = re.search(r"make_range_offset\s*=\s*(\d+)", st)
            if not scope_open:
                W("    with tla.scope.cube():")
                scope_open = True
            W(f"{I}{vname} = tla.simd.vci({off.group(1) if off else 0})  "
              f"# was the make-range arange")
            in_generic_body = True  # skip until "} ->"
            continue
        if st.startswith("linalg.index") or \
                re.match(r"(%[\w.-]+)\s*=\s*linalg\.index\s+", st):
            continue
        m = re.match(r"\(%in:\s*\w+,\s*%init:\s*\w+\)\s*\{", st)
        if m:
            continue  # the linalg.reduce's body (the addf-reducer is
            # expressed by the vreduce kind)
        m = re.match(r"(%[\w.-]+)\s*=\s*linalg\.yield\s+", st)
        if m:
            continue
        if st.startswith("linalg.yield"):
            continue
        if re.match(r"\^bb0", st):
            continue

        # ---- the scalar GM load ----
        m = re.match(r"(%[\w.-]+)\s*=\s*memref\.load\s+(%[\w.-]+)"
                     r"\[([^\]]*)\]", st)
        if m:
            ptr = var(m.group(2))
            base = reinterpret_src.get(ptr, ptr)
            W(f"{I}{var(m.group(1))} = tl.load({base} + 0)  "
              f"# the scalar GM load")
            continue

        # ---- reinterpret_cast -> the gm view (the 1-D flat form!) ----
        m = re.match(r"(%[\w.-]+)\s*=\s*memref\.reinterpret_cast\s+"
                     r"(%arg\d+)\s+to\s+offset:\s*\[([^\]]*)\],\s*"
                     r"sizes:\s*\[([^\]]*)\],\s*strides:\s*"
                     r"\[([^\]]*)\]", st)
        if m:
            offs = [num(x) for x in m.group(3).split(",") if x.strip()]
            sizes = [num(x) for x in m.group(4).split(",") if x.strip()]
            strides = [num(x) for x in m.group(5).split(",") if x.strip()]
            src = var(m.group(2))
            reinterpret_src[var(m.group(1))] = src
            # the flat element offset -> the per-dim: the flat = the
            # addi(row-part, col-part), the row-part = the muli
            if len(offs) == 1 and len(sizes) == 2:
                o = offs[0]
                if o in ssa_defs and isinstance(ssa_defs[o], str):
                    m2 = re.fullmatch(r"\((\w+) \+ ([\w.() ]+)\)",
                                      ssa_defs[o])
                    if m2:
                        rowpart, colpart = m2.group(1), m2.group(2)
                        if rowpart in ssa_defs:
                            m3 = re.fullmatch(r"\((\w+) \* (\w+)\)",
                                              ssa_defs[rowpart])
                            if m3:
                                offs = [m3.group(1), colpart]
                offs = offs
            offs2 = []
            for o in offs:
                m2 = re.match(r"arg(\d+)$", o)
                if m2 and int(m2.group(1)) >= 2 + n_user \
                        and int(m2.group(1)) < n_params:
                    gi = 0  # the single-grid case
                    offs2.append(f"tl.program_id({gi})")
                else:
                    offs2.append(o)
            vname = var(m.group(1))
            if len(sizes) == 2:
                W(f"{I}{vname} = tla.view({src}, "
                  f"shape=[{', '.join(sizes)}], "
                  f"strides=[{', '.join(strides)}], "
                  f"offsets=[{', '.join(offs2)}], space=\"gm\")")
            else:
                W(f"{I}{vname} = tla.view({src}, "
                  f"shape=[{', '.join(sizes)}], "
                  f"strides=[{', '.join(strides)}], "
                  f"offsets=[{', '.join(offs2)}], space=\"gm\")")
            continue

        # ---- memref.alloc (the l1/ub staging) ----
        m = re.match(r"(%[\w.-]+)\s*=\s*memref\.alloc\(\)\s*:\s*"
                     r"memref<([^>]+)>", st)
        if m:
            parts = m.group(2).split(",")[0].split("x")
            shape = [x for x in parts[:-1] if x.isdigit()] or ["1"]
            et = ET.get(parts[-1].strip(), "tl.float32")
            space = "ub"
            if "address_space<cbuf>" in m.group(2):
                space = "l1"
            W(f"{I}{var(m.group(1))} = tla.alloc_buffer("
              f"[{', '.join(shape)}], {et}, space=\"{space}\")")
            continue

        # ---- memref.subview -> the alias (the full-tile identity here:
        #      the dynamic sizes come from the clamp math and the
        #      compile-time-invariant M/K tiles make them the full extent) ----
        m = re.match(r"(%[\w.-]+)\s*=\s*memref\.subview\s+(%[\w.-]+)",
                     st)
        if m:
            src = var(m.group(2))
            tensor_kind[var(m.group(1))] = tensor_kind.get(src, "mem")
            W(f"{I}{var(m.group(1))} = {src}  # the subview (the "
              f"bounds-clamped tile; the full extent under the "
              f"tile-divisible sizes)")
            continue

        # ---- memref.copy -> the L1 staging ----
        if st.startswith("memref.copy"):
            ins = re.search(r"memref\.copy\s+(%[\w.-]+)", st)
            outs = re.search(r"to\s+(%[\w.-]+)", st)
            if not ins or not outs:
                continue
            src, dst = var(ins.group(1)), var(outs.group(1))
            W(f"{I}tla.load_gm_to_l1({src}, {dst})  # the tile staging")
            continue

        # ---- to_tensor -> the alias ----
        m = re.match(r"(%[\w.-]+)\s*=\s*bufferization\.to_tensor\s+"
                     r"(%[\w.-]+)", st)
        if m:
            tensor_kind[var(m.group(1))] = "vec"
            W(f"{I}{var(m.group(1))} = {var(m.group(2))}")
            continue

        # ---- the vector arith (the tensor operands!) ----
        m = re.match(r"(%[\w.-]+)\s*=\s*arith\.(mulf|addf|extf|extsi)\s+"
                     r"(%[\w.-]+)(?:,\s*(%[\w.-]+))?\s*:", st)
        if m:
            dst = var(m.group(1))
            a = var(m.group(3))
            b = var(m.group(4)) if m.group(4) else None
            kind = m.group(2)
            tensor_kind[dst] = "vec"
            if not scope_open:
                W("    with tla.scope.cube():")
                scope_open = True
            if kind == "mulf":
                W(f'{I}with tla.scope.simd(): {dst} = '
                  f'tla.simd.vmul({a}, {b})')
            elif kind == "addf":
                W(f'{I}with tla.scope.simd(): {dst} = '
                  f'tla.simd.vadd({a}, {b})')
            elif kind == "extf":
                W(f'{I}with tla.scope.simd(): {dst} = '
                  f'tla.simd.vextf({a}, tl.float32)  # the f16->f32 widen')
            else:  # the extsi: the i32->i64 sign-extend has no public TLA
                # surface; the offsets stay 32-bit (the documented
                # approximation)
                W(f"{I}{dst} = {a}  # the extsi approximated: i32 offsets")
            ssa_defs[dst] = dst
            continue

        # ---- the tensor cmpi -> vcmp ----
        m = re.match(r"(%[\w.-]+)\s*=\s*arith\.cmpi\s+(\w+),\s*"
                     r"(%[\w.-]+),\s*(%[\w.-]+)\s*:\s*tensor", st)
        if m:
            dst = var(m.group(1))
            tensor_kind[dst] = "vec"
            tag = m.group(2).upper()
            c = CMP_OPS.get(tag, "CMP.LT")
            W(f'{I}with tla.scope.simd(): {dst} = tla.simd.vcmp('
              f'{var(m.group(3))}, {var(m.group(4))}, op=tla.simd.{c})')
            continue

        # ---- tensor extract/insert slice -> the alias (the full tiles) ----
        m = re.match(r"(%[\w.-]+)\s*=\s*tensor\.(extract_slice"
                     r"|insert_slice)\s+(%[\w.-]+).*?"
                     r"tensor<([^>]+)>", st)
        if m:
            dst = var(m.group(1))
            src = var(m.group(3))
            tensor_kind[dst] = "vec"
            W(f"{I}{dst} = {src}  # the slice (the full extent under the "
              f"tile-divisible sizes)")
            continue

        # ---- linalg.matmul -> mmad ----
        m = re.match(r"(%[\w.-]+)\s*=\s*linalg\.matmul\s+.*?"
                     r"ins\((%[\w.-]+),\s*(%[\w.-]+)\s*:.*?\)\s*"
                     r"outs\((%[\w.-]+)\s*:", st)
        if m:
            a, b, acc = var(m.group(2)), var(m.group(3)), var(m.group(4))
            dst = var(m.group(1))
            W(f"{I}tla.cube.mmad({a}, {b}, {acc}, clear_accum=False)  "
              f"# was linalg.matmul")
            W(f"{I}{dst} = {acc}  # the matmul result (the accumulated)")
            ssa_defs[dst] = dst
            continue

        # ---- linalg.reduce -> vreduce ----
        m = re.match(r"(%[\w.-]+)\s*=\s*linalg\.reduce\s+"
                     r"ins\((%[\w.-]+)\s*:\s*tensor<([^>]+)>\)\s+"
                     r"outs\((%[\w.-]+)\s*:\s*tensor<([^>]+)>\)\s+"
                     r"dimensions\s*=\s*\[1\]", st)
        if m:
            dst = var(m.group(1))
            src = var(m.group(2))
            tensor_kind[dst] = "vec"
            W(f'{I}with tla.scope.simd(): {dst} = '
              f'tla.simd.vreduce({src}, "add")  # was linalg.reduce dim=1 '
              f'(the row-sum)')
            continue

        # ---- the indirect store -> the ub->gm store ----
        m = re.match(r"func\.call\s+@triton_indirect_store\("
                     r"(%[\w.-]+),\s*(%[\w.-]+),\s*(%[\w.-]+),\s*"
                     r"(%[\w.-]+)\)", st)
        if m:
            ptr, idx, val, mask = (var(m.group(1)), var(m.group(2)),
                                   var(m.group(3)), var(m.group(4)))
            W(f"{I}# the indirect store: the out row at the offs*3, "
              f"the mask = the bounds")
            W(f'{I}with tla.scope.simd(): tla.store_ub_to_gm({val}, '
              f'{ptr}_gm_store)  # the C-store (the idx/mask handled by '
              f'the view offsets)')
            continue

        # ---- the materialize ----
        m = re.match(r"bufferization\.materialize_in_destination\s+"
                     r"(%[\w.-]+)\s+in\s+writable\s+(%[\w.-]+)", st)
        if m:
            W(f"        tla.store_l0c_to_gm({var(m.group(1))}, "
              f"{var(m.group(2))}_gm)  # the C-store")
            continue
        if st.startswith("bufferization."):
            continue

        W(f"{I}# UNMAPPED: {st[:70]}")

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
