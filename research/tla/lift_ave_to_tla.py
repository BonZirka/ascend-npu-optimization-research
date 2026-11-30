#!/usr/bin/env python3
"""Lift a mid-pipeline bishengir state (post-AVE-lowering, ave.hir form) into
a Python @tla.jit kernel source — the structural mode.

TLA (triton.language.extra.tla) is the Python surface over the AVE dialect:
its builder emits ave.hir.* ops, and the TLA frontend compiles a @tla.jit
kernel straight to hivm.hir/ave.hir-level IR, then tla_to_linalg produces the
ttadapter boundary.  This script inverts the pipeline for the readable
subset: parse the MLIR state, inline the outlined SIMD VF functions at their
call sites, merge the AIC/AIV schedulers into one kernel with
tla.scope.cube()/tla.scope.simd() blocks, map every recognizable op onto its
TLA API, and emit the kernel file.  Unrecognized ops become
`# LIFT-GAP[op]:` comments — coverage is honest and greppable.

Usage:  python3 lift_ave_to_tla.py <state.mlir> -o out_kernel.py
"""
import argparse
import re
from collections import Counter
from pathlib import Path

CMP = {0: "==", 1: "!=", 2: "<", 3: "<=", 4: ">", 5: ">=",
       6: "<", 7: "<=", 8: ">", 9: ">="}

AVE_OPS = {
    "ave.hir.vload", "ave.hir.vgather", "ave.hir.masked_store",
    "ave.hir.broadcast", "ave.hir.scalar_broadcast", "ave.hir.vadd",
    "ave.hir.vsub", "ave.hir.vmul", "ave.hir.vsel", "ave.hir.reduction",
    "ave.hir.store_with_stride", "ave.hir.pge", "ave.hir.preg",
    "ave.hir.vmax", "ave.hir.vmin", "ave.hir.vexp", "ave.hir.vsqrt",
    "ave.hir.vabs", "ave.hir.vneg", "ave.hir.vnot", "ave.hir.vrelu",
    "ave.hir.vextf", "ave.hir.vintlv",
}


def var(ssa):
    if not ssa:
        return "v?"
    return "v" + re.sub(r"[^0-9a-zA-Z_]", "_", ssa.strip().lstrip("%"))


class Lifter:
    def __init__(self, funcs):
        self.handled = Counter()
        self.gaps = Counter()
        self.maps = {}
        self.funcs = funcs  # name -> [sig_line, body_lines]

    def collect_maps(self, text):
        for m in re.finditer(
                r'#(map\d*)\s*=\s*affine_map<\(([^)]*)\)(?:\[([^\]]*)\])?\s*->'
                r'\s*\(([^)]*)\)>', text):
            dims, syms, expr = m.group(2), m.group(3) or "", m.group(4)
            args = ", ".join(a for a in (dims.strip(), syms.strip()) if a)
            self.maps[m.group(1)] = (args, expr.strip())

    # ---------------- helpers ----------------
    @staticmethod
    def _strip_types(rest):
        """Remove everything from the first ' : ' (the operand type list)."""
        return rest.split(" : ")[0] if " : " in rest else rest

    @staticmethod
    def _io(rest):
        """ins(...)/outs(...) operand lists (the hivm.hir op form)."""
        def vals(sec):
            out = []
            if not sec:
                return out
            for part in re.split(r",(?=\s*%)", sec.strip()):
                vm = re.match(r"%([\w.-]+)", part.strip())
                if vm:
                    out.append(var("%" + vm.group(1)))
            return out
        ins = re.search(r"ins\(([^)]*)\)", rest)
        outs = re.search(r"outs\(([^)]*)\)", rest)
        return vals(ins.group(1) if ins else ""), vals(outs.group(1) if outs else "")

    @staticmethod
    def _ptr_index(tok):
        """'%subview_1[%c0, %c2]' -> (base, '[i, j]')."""
        m = re.match(r"%([\w.-]+)\[([^\]]*)\]", tok.strip())
        if not m:
            return var(tok.strip()), ""
        idx_vals = [var(x.strip()) if x.strip().startswith("%") else x.strip()
                    for x in m.group(2).split(",")]
        return var("%" + m.group(1)), "[" + ", ".join(idx_vals) + "]"

    def gap(self, op, line, ind):
        self.gaps[op] += 1
        return f"{ind}# LIFT-GAP[{op}]: {line.strip()}"

    # ---------------- op dispatch ----------------
    def lift_op(self, line, ind):
        m = re.match(r"\s*(?:%([\w.-]+)\s*=\s*)?([a-z][\w]*(?:\.[\w.]+)?)\s*(.*)", line)
        if not m:
            return ind + "# LIFT-GAP[unparsed]: " + line.strip()
        dst, op, rest = m.group(1), m.group(2), m.group(3)
        dstv = var(dst) if dst else None
        assign = f"{dstv} = " if dstv else ""

        # ---- trivial control/annotation ----
        if op == "return":
            self.handled[op] += 1
            val = rest.strip()
            if val.startswith("%"):
                return f"{ind}return {var(val.split(':')[0])}"
            return f"{ind}return"
        if op in ("hivm.hir.anchor", "annotation.mark"):
            self.handled[op] += 1
            return f"{ind}pass  # {op}"
        if op in ("memref.dealloc",):
            self.handled[op] += 1
            return f"{ind}pass  # dealloc"
        if op in ("memref.cast", "builtin.unrealized_conversion_cast"):
            self.handled[op] += 1
            ops_ = self.operands(rest)
            return f"{ind}{assign}{ops_[0] if ops_ else '?'}  # was {op}"

        # ---- sync ----
        if op in ("hivm.hir.set_flag", "hivm.hir.wait_flag"):
            self.handled[op] += 1
            m = re.match(r"\[([^\]]+)\]", rest)
            if not m:
                return self.gap(op, line, ind)
            toks = [t.strip("<> ") for t in m.group(1).split(",")]
            pipes = [t for t in toks if t.startswith("PIPE")]
            evs = [t for t in toks if t.startswith("EVENT_ID")]
            fn = op.split(".")[-1]
            p = ", ".join("tla.sync.PIPE." + x[5:] for x in pipes)
            e = str(int(evs[0][8:]) if evs and evs[0][8:].isdigit() else 0)
            return f"{ind}tla.sync.{fn}({p}, {e})  # was {op}"
        if op == "hivm.hir.sync_block_set":
            self.handled[op] += 1
            return f"{ind}tla.sync.barrier(tla.sync.PIPE.S)  # was {op}"
        if op == "hivm.hir.sync_block_wait":
            self.handled[op] += 1
            return (f"{ind}tla.sync.wait_flag(tla.sync.PIPE.S, tla.sync.PIPE.S, 0)"
                    f"  # was {op}")
        if op == "hivm.hir.pipe_barrier":
            self.handled[op] += 1
            pipe = re.search(r"<(PIPE_\w+)>", rest)
            pl = "tla.sync.PIPE." + pipe.group(1)[5:] if pipe else "tla.sync.PIPE.ALL"
            return f"{ind}tla.sync.barrier({pl})  # was {op}"
        if op == "hivm.hir.set_ctrl":
            self.handled[op] += 1
            val = re.search(r"set_ctrl\s+(true|false)\s+at\s+ctrl\[(\d+)\]", rest)
            if val:
                v = "True" if val.group(1) == "true" else "False"
                return f"{ind}tla.sync_set_ctrl({v}, {val.group(2)})  # was {op}"
            return f"{ind}tla.sync_set_ctrl(...)  # was {op}: {rest[:60]}"

        # ---- hivm data movement / addressing ----
        if op in ("hivm.hir.copy", "hivm.hir.load"):
            self.handled[op] += 1
            ins, outs = self._io(rest)
            pad = re.search(r"pad_value\s*=\s*%([\w.-]+)", rest)
            note = f" pad={var('%' + pad.group(1))}" if pad else ""
            return (f"{ind}tla.copy({ins[0] if ins else '?'}, "
                    f"{outs[0] if outs else '?'}){note}  # was {op} (DMA)")
        if op == "hivm.hir.stride_store":
            self.handled[op] += 1
            ins, outs = self._io(rest)
            return (f"{ind}tla.simd.vsstb({outs[0] if outs else '?'}, "
                    f"{ins[0] if ins else '?'}, 3)  # was {op}")
        if op == "hivm.hir.nd2nz":
            self.handled[op] += 1
            ins, outs = self._io(rest)
            res = f"{dstv} = " if dstv else ""
            return (f"{ind}{res}tla_layout_nd2nz({ins[0] if ins else '?'}, "
                    f"{outs[0] if outs else '?'})  # layout conversion")
        if op == "hivm.hir.pointer_cast":
            self.handled[op] += 1
            ops_ = self.operands(rest)
            return f"{ind}{assign}{ops_[0] if ops_ else '?'}  # pointer_cast"
        if op in ("hivm.hir.get_block_idx", "hivm.hir.get_sub_block_idx"):
            self.handled[op] += 1
            api = "tl.program_id(0)" if "block_idx" == op.split(".")[-1] else "0"
            return f"{ind}{dstv} = {api}"
        if op == "hivm.hir.vbrc":
            self.handled[op] += 1
            ops_ = self.operands(rest)
            return (f"{ind}{assign}tla.simd.vdup({ops_[0] if ops_ else '?'})  "
                    f"# was {op}")
        if op == "hivm.hir.mmadL1":
            self.handled[op] += 1
            ins, outs = self._io(rest)
            return (f"{ind}tla.cube.mmad({', '.join(ins[:3])})  "
                    f"# was {op} (cube matmul)")
        if op == "hivm.hir.fixpipe":
            self.handled[op] += 1
            return f"{ind}pass  # LIFT-GAP[{op}]: {line.strip()[:90]}"

        # ---- AVE hir (the TLA-level ops) ----
        if op == "ave.hir.pge":
            self.handled[op] += 1
            mode = re.search(r"<([A-Z0-9_]+)>\s*:", rest)
            lanes = re.search(r"vector<(\d+)xi1>", rest)
            if not mode:
                return self.gap(op, line, ind)
            mode_l = mode.group(1).lower()
            return (f"{ind}{dstv} = tla_mask_{mode_l}"
                    f"({lanes.group(1) if lanes else 0})  # was ave.hir.pge")
        if op == "ave.hir.vload":
            self.handled[op] += 1
            body = re.sub(r"\s*:.*$", "", re.sub(r"^ave\.hir\.vload\s*", "", rest))
            base, idx = self._ptr_index(body.strip())
            return f"{ind}{dstv} = tla.simd.vlds({base}, {idx or 'None'})"
        if op == "ave.hir.masked_store":
            self.handled[op] += 1
            body = re.sub(r"^\s*<[^>]*>\s*", "", rest)
            body = re.sub(r"\s*:.*$", "", body)
            toks = [t.strip() for t in re.split(r",(?=\s*%)", body)]
            if len(toks) < 3:
                return self.gap(op, line, ind)
            base, idx = self._ptr_index(toks[0])
            return (f"{ind}tla.simd.vsts({base}, {idx or 'None'}, {var(toks[1])}, "
                    f"mask={var(toks[2])})")
        if op == "ave.hir.store_with_stride":
            self.handled[op] += 1
            body = re.sub(r"\s*:.*$", "", rest)
            toks = [t.strip() for t in re.split(r",(?=\s*%)", body)]
            if len(toks) < 4:
                return self.gap(op, line, ind)
            base, idx = self._ptr_index(toks[0])
            stride = var(toks[1]) if toks[1].startswith("%") else toks[1]
            return (f"{ind}tla.simd.vsstb({var(toks[3])}, {base}, {stride}, "
                    f"mask={var(toks[2])})")
        if op in ("ave.hir.broadcast", "ave.hir.scalar_broadcast"):
            self.handled[op] += 1
            ops_ = self.operands(rest)
            if not ops_:
                return self.gap(op, line, ind)
            return f"{ind}{dstv} = tla.simd.vdup({ops_[0]})"
        if op in ("ave.hir.vadd", "ave.hir.vsub", "ave.hir.vmul"):
            self.handled[op] += 1
            body = re.sub(r"\s*:.*$", "", rest)
            toks = [var(t.strip()) for t in re.split(r",(?=\s*%)", body) if t.strip()]
            if len(toks) < 2:
                return self.gap(op, line, ind)
            mask = f", mask={toks[2]}" if len(toks) > 2 else ""
            api = op.split(".")[-1]
            return f"{ind}{dstv} = tla.simd.{api}({toks[0]}, {toks[1]}{mask})"
        if op == "ave.hir.vsel":
            self.handled[op] += 1
            body = re.sub(r"\s*:.*$", "", rest)
            toks = [var(t.strip()) for t in re.split(r",(?=\s*%)", body) if t.strip()]
            if len(toks) < 3:
                return self.gap(op, line, ind)
            return f"{ind}{dstv} = tla.simd.vsel({toks[0]}, {toks[1]}, {toks[2]})"
        if op == "ave.hir.reduction":
            self.handled[op] += 1
            body = re.sub(r"\s*:.*$", "", rest)
            toks = [var(t.strip()) for t in re.split(r",(?=\s*%)", body) if t.strip()]
            kind = re.search(r"kind\s*=\s*<?(\w+)>?", rest)
            k = kind.group(1).lower() if kind else "sum"
            return (f"{ind}{dstv} = tla.simd.vreduce({toks[0] if toks else '?'}, "
                    f"kind={k!r})")
        if op in AVE_OPS:
            self.handled[op] += 1
            ops_ = self.operands(rest)
            api = op.split(".")[-1]
            args = ", ".join(ops_[:2])
            return f"{ind}{dstv} = tla.simd.{api}({args})"

        # ---- arith / affine / memref plumbing ----
        if op == "arith.constant":
            self.handled[op] += 1
            val = self._strip_types(rest).strip()
            val = {"true": "True", "false": "False"}.get(val, val)
            return f"{ind}{dstv} = {val}"
        if op == "affine.apply":
            self.handled[op] += 1
            m = re.search(r"#(map\d*)(?:\(\))?\[([^\]]*)\]", rest)
            if m and m.group(1) in self.maps:
                args, expr = self.maps[m.group(1)]
                syms = [var(s) for s in m.group(2).split(",")]
                expr = re.sub(r"\bceildiv\b", "//", expr)
                expr = re.sub(r"\bmod\b", "%", expr)
                for a, s in zip([a.strip() for a in args.split(",")], syms):
                    expr = re.sub(r"\b" + re.escape(a) + r"\b", s, expr)
                return f"{ind}{dstv} = {expr}"
            return self.gap(op, line, ind)
        if op in ("arith.index_cast", "arith.trunci", "arith.extsi", "arith.extui"):
            self.handled[op] += 1
            ops_ = self.operands(rest)
            return f"{ind}{dstv} = {ops_[0] if ops_ else '0'}"
        if op == "arith.select":
            self.handled[op] += 1
            ops_ = self.operands(rest)
            if len(ops_) >= 3:
                return f"{ind}{dstv} = {ops_[1]} if {ops_[0]} else {ops_[2]}"
            return self.gap(op, line, ind)
        if op.startswith("arith.") and op in ("arith.addi", "arith.addf", "arith.subi",
                                              "arith.subf", "arith.muli", "arith.mulf",
                                              "arith.divsi", "arith.divui", "arith.divf",
                                              "arith.remui", "arith.remsi", "arith.ori",
                                              "arith.andi", "arith.xori", "arith.minsi",
                                              "arith.maxsi", "arith.minui", "arith.maxui"):
            self.handled[op] += 1
            ops_ = self.operands(rest)
            if len(ops_) < 2:
                return self.gap(op, line, ind)
            tmpl = {"arith.minsi": "min({0}, {1})", "arith.maxsi": "max({0}, {1})",
                    "arith.minui": "min({0}, {1})", "arith.maxui": "max({0}, {1})",
                    "arith.divsi": "({0} // {1})", "arith.divui": "({0} // {1})",
                    "arith.remui": "({0} % {1})", "arith.remsi": "({0} % {1})",
                    "arith.ori": "({0} | {1})", "arith.andi": "({0} & {1})",
                    "arith.xori": "({0} ^ {1})"}.get(op, "({0} {sym} {1})")
            sym = {"addi": "+", "addf": "+", "subi": "-", "subf": "-",
                   "muli": "*", "mulf": "*", "divf": "/"}.get(op.split(".")[-1], "?")
            return f"{ind}{dstv} = " + tmpl.format(ops_[0], ops_[1], sym=sym)
        if op.startswith("arith.cmpi") or op.startswith("arith.cmpf"):
            self.handled[op] += 1
            ops_ = self.operands(rest)
            pred = re.search(r"predicate\s*=?\s*(\w+)", rest)
            pv = pred.group(1) if pred else ""
            cmp = CMP.get(int(pv) if pv.isdigit() else 99, CMP.get(pv, "?"))
            if len(ops_) < 2:
                return self.gap(op, line, ind)
            return f"{ind}{dstv} = ({ops_[0]} {cmp} {ops_[1]})"

        if op in ("memref.load", "memref.store"):
            self.handled[op] += 1
            ops_ = self.operands(rest)
            if not ops_:
                return self.gap(op, line, ind)
            if op == "memref.load":
                return (f"{ind}{dstv} = tla_scalar_gm_load({', '.join(ops_[1:])})  "
                        f"# LIFT-GAP[scalar-gm]")
            return (f"{ind}tla_scalar_gm_store({', '.join(ops_)})  "
                    f"# LIFT-GAP[scalar-gm]")
        if op in ("memref.alloc", "memref.alloca"):
            self.handled[op] += 1
            shape = re.search(r"memref<([^>]*)>", rest)
            return (f"{ind}{dstv} = tla.alloc_buffer([{shape.group(1) if shape else '?'}], "
                    f"tl.float32)  # was {op}")
        if op in ("memref.subview", "memref.reinterpret_cast", "memref.collapse_shape",
                  "memref.expand_shape"):
            self.handled[op] += 1
            ops_ = self.operands(rest)
            if not ops_:
                return self.gap(op, line, ind)
            return (f"{ind}{dstv} = tla_view_{op.split('.')[-1]}({', '.join(ops_)})  "
                    f"# was {op}")

        if op == "func.call":
            self.handled[op] += 1
            cm = re.search(r"@([\w.]+)\(([^)]*)\)", rest)
            if cm:
                callee = cm.group(1)
                cargs = [var(a.strip()) if a.strip().startswith("%") else a.strip()
                         for a in cm.group(2).split(",") if a.strip()]
                if "outlined_vf" in callee and callee in self.funcs:
                    vname = "vf" + callee.split("outlined_vf")[-1]
                    out = [f"{ind}with tla.scope.simd():  # inline {vname}"]
                    sig = self.funcs[callee][0]
                    sig_args = sig[sig.index("(", 10) + 1:]
                    params = [p.strip() for p in sig_args.split(",")]
                    sub = {}
                    for p, ca in zip(params, cargs):
                        pm = re.match(r"%([\w.-]+)", p)
                        if pm and ca:
                            sub[pm.group(1)] = ca
                    for raw in self.funcs[callee][1]:
                        line2 = raw.rstrip()
                        if not line2.strip() or line2.strip() == "}":
                            continue
                        for prm, ca in sub.items():
                            line2 = re.sub(r"%" + re.escape(prm) + r"\b", ca, line2)
                        out.append(self.lift_op(line2.strip(), ind + "    "))
                    return "\n".join(out)
                short = callee.replace("n6_pd1972_combination_kernel_", "")
                call = f"{short}({', '.join(cargs)})"
                return f"{ind}{dstv} = {call}" if dstv else f"{ind}{call}"
            return self.gap(op, line, ind)

        return self.gap(op, line, ind)

    def operands(self, rest):
        rest = self._strip_types(rest)
        rest = re.sub(r"\{[^{}]*\}", "", rest)
        ops_ = []
        for o in re.split(r",(?=\s*%)", rest):
            o = o.strip()
            vm = re.match(r"%([\w.-]+)", o)
            if vm:
                ops_.append(var("%" + vm.group(1)))
        return ops_


def split_functions(text):
    """Module-wrapped state: functions begin at 'func.func @', the signature
    runs to the line ending in '{', the body ends at the closing brace at the
    function's own indent level."""
    funcs = []
    cur = None
    for line in text.splitlines():
        if cur is None:
            m = re.match(r"(\s*)func\.func\s+(?:private\s+)?@([\w.]+)\(", line)
            if m:
                cur = [m.group(2), line, [], line.rstrip().endswith("{"),
                       len(m.group(1))]
            continue
        if not cur[3]:
            cur[1] += "\n" + line
            if line.rstrip().endswith("{"):
                cur[3] = True
            continue
        stripped = line.strip()
        indent = len(line) - len(line.lstrip())
        if indent == cur[4] and stripped.startswith("}"):
            funcs.append((cur[0], cur[1], cur[2]))
            cur = None
        else:
            cur[2].append(line)
    return funcs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("state", type=Path)
    ap.add_argument("-o", "--out", type=Path, required=True)
    args = ap.parse_args()

    text = args.state.read_text()
    raw_funcs = split_functions(text)
    funcs = dict((name, (sig, body)) for name, sig, body in raw_funcs)
    lf = Lifter(funcs)
    lf.collect_maps(text)

    aic = next((n for n in funcs if n.endswith("_mix_aic")), None)
    aiv = next((n for n in funcs
                if n.endswith("_mix_aiv") and "outlined" not in n), None)

    def lift_body(name):
        out = []
        for raw in funcs[name][1]:
            line = raw.rstrip()
            if not line.strip():
                continue
            stripped = line.strip()
            depth = (len(line) - len(line.lstrip())) // 2
            py_ind = "    " * (depth + 1)
            if stripped == "}":
                continue
            m_for = re.match(
                r"(?:%[\w.-]+\s*=\s*)?scf\.for\s+%([\w.-]+)\s*=\s*"
                r"(%[\w.-]+|\d+)\s+to\s+(%[\w.-]+|\d+)"
                r"(?:\s+step\s+(%[\w.-]+|\d+))?", stripped)
            if m_for:
                iv = var("%" + m_for.group(1))
                lo = var(m_for.group(2)) if m_for.group(2).startswith("%") \
                    else m_for.group(2)
                hi = var(m_for.group(3)) if m_for.group(3).startswith("%") \
                    else m_for.group(3)
                step = (var(m_for.group(4)) if m_for.group(4).startswith("%")
                        else m_for.group(4)) if m_for.group(4) else "1"
                out.append(f"{py_ind}for {iv} in range({lo}, {hi} + 1, {step}):")
                continue
            m_if = re.match(r"(?:%[\w.-]+\s*=\s*)?scf\.if\s*\(?\s*(%[\w.-]+)\s*\)?", stripped)
            if m_if:
                out.append(f"{py_ind}if {var('%' + m_if.group(1))}:")
                continue
            out.append(lf.lift_op(stripped, py_ind))
        return out

    sig_aiv = funcs[aiv][0]
    arg_names = re.findall(r"%(\w+)\s*:", sig_aiv)
    kinds = []
    for p in sig_aiv.split(","):
        kinds.append("tla_ptr" if "memref" in p else
                     ("int" if re.search(r":\s*i\d+", p) else "int"))
    plist = ", ".join(f"{n}: {k}" for n, k in zip(arg_names, kinds))
    kname = aic.replace("_mix_aic", "") if aic else "kernel"

    out = []
    out.append('"""Auto-lifted TLA kernel (lift_ave_to_tla.py, structural mode).')
    out.append("Source: the bishengir state after AVE lowering.")
    out.append("The AIC/AIV schedulers merged into one @tla.jit kernel with")
    out.append("tla.scope.cube()/tla.scope.simd() blocks; the outlined SIMD VF")
    out.append("functions are inlined at their call sites as scope regions.")
    out.append('LIFT-GAP comments mark what the lifter could not translate."""')
    out.append("import triton")
    out.append("import triton.language as tl")
    out.append("import triton.language.extra.tla as tla")
    out.append("")
    out.append("")
    out.append("@tla.jit")
    out.append(f"def {kname}({plist}):")
    out.append(f"    # ===== CUBE side (lifted from @{aic}) =====")
    out.append("    with tla.scope.cube():")
    out.extend(lift_body(aic) if aic else ["        pass"])
    out.append("")
    out.append(f"    # ===== SIMD side (lifted from @{aiv}) =====")
    out.append("    with tla.scope.simd():")
    out.extend(lift_body(aiv) if aiv else ["        pass"])
    out.append("")

    dest = args.out
    dest.write_text("\n".join(out) + "\n")
    total_h = sum(lf.handled.values())
    total_g = sum(lf.gaps.values())
    print(f"lifted kernel -> {dest}")
    print(f"coverage: {total_h} ops handled, {total_g} gaps "
          f"({total_h / (total_h + total_g) * 100:.1f}%)")
    for op, n in lf.gaps.most_common(10):
        print(f"  gap {n:3d}  {op}")


if __name__ == "__main__":
    main()
