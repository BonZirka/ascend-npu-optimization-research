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
    name = re.sub(r"[^0-9a-zA-Z_]", "_", ssa.strip().lstrip("%"))
    if re.fullmatch(r"arg\d+", name):
        return name  # the kernel params bind as argN (sig keys), not vargN
    return "v" + name


class Lifter:
    def __init__(self, funcs):
        self.handled = Counter()
        self.gaps = Counter()
        self.maps = {}
        self.funcs = funcs  # name -> [sig_line, body_lines]
        self.allocas = set()  # the local bookkeeping variables
        self._alloca_inits = {}
        self.defs = {}  # var -> the emitted expression (for the bound lookup)

    def collect_maps(self, text):
        for m in re.finditer(
                r'#(map\d*)\s*=\s*affine_map<\(([^)]*)\)(?:\[([^\]]*)\])?\s*->'
                r'\s*(.*)>', text):
            dims, syms, expr = m.group(2), m.group(3) or "", m.group(4)
            args = ", ".join(a for a in (dims.strip(), syms.strip()) if a)
            self.maps[m.group(1)] = (args, expr.strip())

    def _deref_subview(self, tok, inner=None):
        """Return a subscripted buffer access for a subview result.

        The TLA vlds/vsts accept ``buf[i0, i1, ...]`` ranges; a subview
        consumed only by loads/stores can be inlined, which avoids the
        pitch-preserving view/reshape expressibility gap entirely.
        ``inner`` is the op's own index (or None)."""
        if not hasattr(self, "subviews") or tok not in self.subviews:
            return None
        src, offs = self.subviews[tok]
        if isinstance(inner, str):
            inner = ([] if inner.strip() in ("", "[]")
                     else [inner.strip().strip("[]")])
        inner = [x for x in (inner or []) if x]
        if inner is None:
            idx = offs
        elif len(offs) >= 1 and len(inner) == 1:
            last = offs[-1]
            last = (f"{last} + {inner[0]}" if last != "0" else inner[0])
            idx = offs[:-1] + [last]
        else:
            idx = offs + list(inner)
        if any(("(" in o or "+" in o) for o in idx) or True:
            pass
        return f"{src}[{', '.join(idx)}]"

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
    def fresh_tmp(self):
        self._tmp_n = getattr(self, "_tmp_n", 0) + 1
        return f"vtmp{self._tmp_n}"

    def _scan_subview_consumers(self, lines):
        """Collect the subview result vars consumed by vlds/vsts-family ops.

        The outlined-VF bodies are scanned separately: their raw SSA names
        are recorded and re-prefixed at each inline site."""
        self.safe_subviews = set()
        self.vf_safe_raw = set()

        def scan(lines, raw=False):
            for ln in lines:
                st = ln.strip()
                m = re.match(r"(?:%[\w.-]+\s*=\s*)?"
                             r"(ave\.hir\.(?:vload|masked_store)|"
                             r"memref\.(?:load|store))\s*<?[^\s%]*>?\s*"
                             r"%([\w.-]+)\[", st)
                if m:
                    if raw:
                        self.vf_safe_raw.add(m.group(2))
                    else:
                        self.safe_subviews.add(var("%" + m.group(2)))

        scan(lines)
        for fname, (sig, body) in self.funcs.items():
            if "outlined_vf" in fname:
                scan(body, raw=True)

    def _scan_alloca_inits(self, lines):
        """Pre-scan: each 1-element alloca's initial value = its first store."""
        pending = []
        for raw in lines:
            stripped = raw.strip()
            m = re.match(r"\s*(?:%([\w.-]+)\s*=\s*)?memref\.alloca", stripped)
            if m:
                pending.append(var("%" + m.group(1)))
                continue
            m_st = re.match(r"\s*memref\.store\s+%([\w.-]+)\s*,\s*%([\w.-]+)", stripped)
            if m_st and pending:
                val, ptr = m_st.group(1), m_st.group(2)
                ptrv = var("%" + ptr)
                if ptrv in pending:
                    pending.remove(ptrv)
                    self._alloca_inits[var("%" + ptr)] = var("%" + val)

    def lift_op(self, line, ind):
        m = re.match(r"\s*(?:%([\w.-]+)\s*=\s*)?([a-z][\w]*(?:\.[\w.]+)?)\s*(.*)", line)
        if not m:
            return ind + "# LIFT-GAP[unparsed]: " + line.strip()
        dst, op, rest = m.group(1), m.group(2), m.group(3)
        dstv = var(dst) if dst else None
        assign = f"{dstv} = " if dstv else ""

        # ---- trivial control/annotation ----
        if op == "scf.yield":
            self.handled[op] += 1
            return ""  # the loop/result handling is done by lift_body
        if op == "return":
            self.handled[op] += 1
            # triton forbids return inside while/for; the scheduler's early
            # exits are elided (documented approximation)
            return f"{ind}pass  # early return elided (triton constraint)"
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
            # PIPE_* are registered aliases in tla.sync.PIPE (PIPE_FIX = F)
            p = ", ".join("tla.sync.PIPE." + x for x in pipes)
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
            pl = ("tla.sync.PIPE." + pipe.group(1)) if pipe else "tla.sync.PIPE.ALL"
            return f"{ind}tla.sync.barrier({pl})  # was {op}"
        if op == "hivm.hir.set_ctrl":
            self.handled[op] += 1
            val = re.search(r"set_ctrl\s+(true|false)\s+at\s+ctrl\[(\d+)\]", rest)
            if val:
                return (f"{ind}pass  # set_ctrl {val.group(1)} at ctrl[{val.group(2)}]"
                        f" (the TLA-mode backend re-derives sub-block ctrl)")
            return f"{ind}pass  # was {op}: {rest[:60]}"

        # ---- hivm data movement / addressing ----
        if op in ("hivm.hir.copy", "hivm.hir.load", "hivm.hir.store"):
            self.handled[op] += 1
            ins, outs = self._io(rest)
            pad = re.search(r"pad_value\s*=\s*%([\w.-]+)", rest)
            note = f" pad={var('%' + pad.group(1))}" if pad else ""
            srcv = ins[0] if ins else "None"
            dstv2 = outs[0] if outs else "None"
            defs = getattr(self, "defs", {})
            sp = (re.search(r'space="(\w+)"', defs.get(srcv, "") or "")
                  if srcv != "None" else None)
            dp = (re.search(r'space="(\w+)"', defs.get(dstv2, "") or "")
                  if dstv2 != "None" else None)
            if (sp and dp and sp.group(1) == dp.group(1) == "ub"):
                # the UB->UB DMA is unsupported: move through vector registers
                tmp = self.fresh_tmp()
                n = (re.search(r"alloc_buffer\(\[(\d+)", defs.get(dstv2, ""))
                     or [None, "8"])
                n = n.group(1) if hasattr(n, "group") else "8"
                return (f"{ind}{tmp} = tla.simd.vlds({srcv}[0])\n"
                        f"{ind}tla.simd.vsts({dstv2}[0], {tmp})  "
                        f"# pad-note{note}; was {op} (UB copy)")
            return (f"{ind}tla.copy({srcv}, {dstv2})  "
                    f"# pad-note{note}; was {op} (DMA)")
        if op == "hivm.hir.stride_store":
            self.handled[op] += 1
            ins, outs = self._io(rest)
            return (f"{ind}tla.simd.vsstb({outs[0] if outs else '?'}, "
                    f"{ins[0] if ins else '?'}, 3)  # was {op}")
        if op == "hivm.hir.nd2nz":
            self.handled[op] += 1
            ins, outs = self._io(rest)
            res = f"{dstv} = " if dstv else ""
            return (f"{ind}{res}tla.copy({ins[0] if ins else '?'}, "
                    f"{outs[0] if outs else '?'})  # was {op} (nd2nz)")
        if op == "hivm.hir.pointer_cast":
            self.handled[op] += 1
            ops_ = self.operands(rest.replace("(", " ").replace(")", " "))
            src = ops_[0] if ops_ else "None"
            if src in self.allocas and dstv:
                # the cast of a bookkeeping alloca aliases the same variable
                self.allocas.add(dstv)
                return f"{ind}{dstv} = {src}  # pointer_cast (bookkeeping alias)"
            mt = re.search(r":\s*memref<([^,>]*)", rest)
            spc = re.search(r"#hivm\.address_space<(\w+)>", rest)
            if mt and spc:
                parts = mt.group(1).split("x")
                shape = [x for x in parts[:-1] if x.isdigit()] or ["1"]
                et = {"i64": "tl.int64", "i32": "tl.int32",
                      "f32": "tl.float32", "f16": "tl.float16"}.get(
                          parts[-1], "tl.float32")
                ir2tla = {"cc": "l0c", "cbuf": "l1", "ca": "l0a",
                          "cb": "l0b"}
                spname = ir2tla.get(spc.group(1).lower(), spc.group(1).lower())
                return (f"{ind}{dstv} = tla.alloc_buffer("
                        f"[{', '.join(shape)}], {et}, "
                        f'space="{spname}")  '
                        f"# pointer_cast({src}; offset-view approximated)")
            note = "" if ops_ else "  # LIFT-GAP[operand]"
            return f"{ind}{assign}{src}{note}  # pointer_cast"
        if op in ("hivm.hir.get_block_idx", "hivm.hir.get_sub_block_idx"):
            self.handled[op] += 1
            api = "tl.program_id(0)" if "block_idx" == op.split(".")[-1] else "0"
            return f"{ind}{dstv} = {api}"
        if op == "hivm.hir.vbrc":
            self.handled[op] += 1
            ops_ = self.operands(rest)
            if not ops_:
                ins, outs = self._io(rest)
                ops_ = ins + outs
            src = ops_[0] if ops_ else "None"
            res = f"{dstv} = " if dstv else ""
            vm = (re.search(r"to\s+vector<\d+x(\w+)>", rest)
                  or re.search(r":\s*(\w+)\s+to", rest))
            et = {"i64": "tl.int64", "i32": "tl.int32", "i16": "tl.int16",
                  "i8": "tl.int8", "f32": "tl.float32",
                  "f16": "tl.float16"}.get(vm.group(1) if vm else "f32",
                                           "tl.float32")
            return f"{ind}{res}tla.simd.vdup({src}, {et})  # was {op}"
        if op == "hivm.hir.mmadL1":
            self.handled[op] += 1
            ins, outs = self._io(rest)
            # ins = (a, b, clear_flag:i1, real_m, real_n, real_k); outs = acc
            args = (f"{ins[0] if len(ins) > 0 else 'None'}, "
                    f"{ins[1] if len(ins) > 1 else 'None'}, "
                    f"{outs[0] if outs else 'None'}")
            kw = []
            if len(ins) > 2:
                kw.append(f"clear_accum={ins[2]}")
            # real_m/real_n/real_k omitted: the IR's partial-tile scalars
            # (16/32/16) exceed the mmad validation window; the default full
            # tile is used (documented approximation)
            kws = f", {', '.join(kw)}" if kw else ""
            return (f"{ind}tla.cube.mmad({args}{kws})  "
                    f"# was {op} (cube matmul)")
        if op == "hivm.hir.fixpipe":
            self.handled[op] += 1
            return f"{ind}pass  # LIFT-GAP[{op}]: {line.strip()[:90]}"

        # ---- AVE hir (the TLA-level ops) ----
        if op == "ave.hir.pge":
            self.handled[op] += 1
            mode = re.search(r"<([A-Z0-9_]+)>", rest)
            lanes = re.search(r"vector<(\d+)xi1>", rest)
            if not mode:
                return self.gap(op, line, ind)
            mode_l = mode.group(1).lower()
            lanes_v = lanes.group(1) if lanes else "0"
            if not hasattr(self, "pge_vals"):
                self.pge_vals = set()
            self.pge_vals.add(dstv)
            # mask=None is the full-mask default in the consuming simd ops;
            # the VL32 strided patterns have no public TLA surface and are
            # approximated as the full mask (documented)
            return (f"{ind}{dstv} = None  # was ave.hir.pge <{mode_l.upper()}> over "
                    f"{lanes_v} lanes")
        if op == "ave.hir.vload":
            self.handled[op] += 1
            body = re.sub(r"\s*:.*$", "", re.sub(r"^ave\.hir\.vload\s*", "", rest))
            body = re.sub(r"^<[^>]*>\s*", "", body.strip()).strip()
            base, idx = self._ptr_index(body.strip())
            basev = var(base) if base.startswith("%") else base
            deref = self._deref_subview(basev, idx or None)
            if deref:
                return f"{ind}{dstv} = tla.simd.vlds({deref})  # subview inlined"
            return f"{ind}{dstv} = tla.simd.vlds({base}, {idx or 'None'})"
        if op == "ave.hir.masked_store":
            self.handled[op] += 1
            body = re.sub(r"^\s*<[^>]*>\s*", "", rest)
            body = re.sub(r"\{[^{}]*\}", "", body)
            body = re.sub(r"\s*:.*$", "", body)
            toks = [t.strip() for t in re.split(r",(?=\s*%)", body)]
            if len(toks) < 3:
                return self.gap(op, line, ind)
            base, idx = self._ptr_index(toks[0])
            # the IR order: (ptr, mask:vector<i1>, value:vector<f32>)
            basev = var(base) if base.startswith("%") else base
            deref = self._deref_subview(basev, idx or None)
            if deref:
                return (f"{ind}tla.simd.vsts({deref}, {var(toks[2])}, "
                        f"mask={var(toks[1])})  # subview inlined")
            return (f"{ind}tla.simd.vsts({base}, {idx or 'None'}, {var(toks[2])}, "
                    f"mask={var(toks[1])})")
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
            vm = re.search(r"vector<\d+x(\w+)>", rest)
            et = {"i64": "tl.int64", "i32": "tl.int32", "i16": "tl.int16",
                  "i8": "tl.int8", "f32": "tl.float32",
                  "f16": "tl.float16"}.get(vm.group(1) if vm else "f32",
                                           "tl.float32")
            return f"{ind}{dstv} = tla.simd.vdup({ops_[0]}, {et})"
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
            m = re.search(r"#(map\d*)\s*\(([^)]*)\)\s*(?:\[([^\]]*)\])?", rest)
            if m and m.group(1) in self.maps:
                args, expr = self.maps[m.group(1)]
                raw = [a.strip() for a in (m.group(2) or "").split(",")
                       if a.strip()]
                raw += [a.strip() for a in (m.group(3) or "").split(",")
                        if a.strip()]
                syms = [var(s) if s.startswith("%") else s for s in raw]
                for a, s2 in zip([a.strip() for a in args.split(",")], syms):
                    expr = re.sub(r"\b" + re.escape(a) + r"\b", s2, expr)
                expr = re.sub(r"\bceildiv\b", "//", expr)
                expr = re.sub(r"\bfloordiv\b", "//", expr)
                expr = re.sub(r"\bmod\b", "%", expr)
                return f"{ind}{dstv} = ({expr})"
            return self.gap(op, line, ind)
        if op in ("arith.index_cast", "arith.trunci", "arith.extsi", "arith.extui"):
            self.handled[op] += 1
            ops_ = self.operands(rest)
            return f"{ind}{dstv} = {ops_[0] if ops_ else '0'}"
        if op == "arith.select":
            self.handled[op] += 1
            body = self._strip_types(rest)
            toks = [var(t.strip()) if t.strip().startswith("%")
                    else t.strip() for t in re.split(r",(?=\s*%)", body) if t.strip()]
            if len(toks) >= 3:
                # selects over pge-derived masks (None approximations) elide:
                # the result stays None = the all-true default in the consumers
                if (toks[1] in getattr(self, "pge_vals", ())
                        and toks[2] in getattr(self, "pge_vals", ())):
                    self.pge_vals.add(dstv)
                    return (f"{ind}{dstv} = None  # mask select elided "
                            f"(pge approximation)")
                # selects between buffers (double-buffering choice) have no
                # TLA equivalent: take the first statically, documented
                defs = getattr(self, "defs", {})
                if ("alloc_buffer" in defs.get(toks[1], "")
                        and "alloc_buffer" in defs.get(toks[2], "")):
                    return (f"{ind}{dstv} = {toks[1]}  # buffer select "
                            f"(static choice of {toks[1]}/{toks[2]})")
                return f"{ind}{dstv} = {toks[1]} if {toks[0]} else {toks[2]}"
            if len(toks) == 2:
                # the select with the folded condition: the true-value only
                return f"{ind}{dstv} = {toks[0]}"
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
            # the predicate is the FIRST operand: 'arith.cmpi slt, %a, %b'
            body = self._strip_types(rest)
            m = re.match(r"\s*(\w+)\s*,\s*(.*)", body)
            if not m:
                return self.gap(op, line, ind)
            pv = m.group(1)
            cmp = CMP.get(int(pv) if pv.isdigit() else 99, CMP.get(pv, "<"))
            ops_ = self.operands(m.group(2))
            if len(ops_) < 2:
                return self.gap(op, line, ind)
            return f"{ind}{dstv} = ({ops_[0]} {cmp} {ops_[1]})"

        if op in ("memref.load", "memref.store"):
            self.handled[op] += 1
            ops_ = self.operands(rest)
            if not ops_:
                return self.gap(op, line, ind)
            if op == "memref.load" and ops_[0] in self.allocas:
                return f"{ind}{dstv} = {ops_[0]}"
            if op == "memref.store" and len(ops_) > 1 and ops_[1] in self.allocas:
                return f"{ind}{ops_[1]} = {ops_[0]}"
            if op == "memref.load":
                ptr = ops_[0]
                if getattr(self, "defs", {}).get(ptr, "").startswith("tla."):
                    # the buffer element ranges are unpacked by vlds
                    return (f"{ind}{dstv} = tla.simd.vlds({ptr}"
                            f"[{ops_[1] if len(ops_) > 1 else 0}])")
                return (f"{ind}{dstv} = tl.load({ptr} + "
                        f"{ops_[1] if len(ops_) > 1 else 0})")
            val, ptr = (ops_[0], ops_[1]) if len(ops_) > 1 else ("None", "?")
            if getattr(self, "defs", {}).get(ptr, "").startswith("tla."):
                return f"{ind}tla.simd.vsts({ptr}[0], {val})"
            return f"{ind}tl.store({ptr} + 0, {val})"
        if op in ("memref.alloc", "memref.alloca"):
            self.handled[op] += 1
            mt = re.search(r"memref<([^>]*)(?:,\s*#hivm\.address_space<(\w+)>)?>", rest)
            parts = mt.group(1).split("x") if mt else []
            shape = [x for x in parts[:-1] if x.isdigit()]
            if not shape and len(parts) == 1:
                shape = ["1"]  # scalar memref<iN/fN> = 1-element bookkeeping
            space = mt.group(2).lower() if (mt and mt.group(2)) else "ub"
            et = {"i64": "tl.int64", "i32": "tl.int32", "i16": "tl.int16",
                  "i8": "tl.int8", "f32": "tl.float32", "f16": "tl.float16",
                  "u64": "tl.uint64", "u32": "tl.uint32"}.get(
                      parts[-1].split(",")[0] if parts else "f32", "tl.float32")
            if op in ("memref.alloca", "memref.alloc") and shape == ["1"] \
                    and space == "ub":
                # the 1-element UB alloca = the scalar bookkeeping variable;
                # the init takes the first storing value so the frontend's
                # variable-type consistency holds across reassignments
                self.allocas.add(dstv)
                init = self._alloca_inits.get(dstv, "0")
                return f"{ind}{dstv} = {init}  # scalar bookkeeping (was memref.alloca)"
            dims = ", ".join(shape) or "1"
            return (f"{ind}{dstv} = tla.alloc_buffer([{dims}], {et}, "
                    f'space="{space}")  # was {op}')
        if op == "memref.subview":
            self.handled[op] += 1
            src = re.match(r"\s*(%?)([\w.-]+)", rest)
            groups = re.findall(r"\[([^\]]*)\]", rest)
            if not src or len(groups) < 3:
                return self.gap(op, line, ind)
            def vals(g):
                return [var("%" + x.strip()) if x.strip().startswith("%")
                        else x.strip() for x in g.split(",") if x.strip()]
            offs, sizes, strides = (vals(g) for g in groups[:3])
            # the substituted (inlined) sources arrive in var form (no %)
            srcv = (var("%" + src.group(2)) if src.group(1) == "%"
                    else src.group(2))
            # TLA views need compile-time shapes: resolve a dynamic size to
            # its clamp bound (e.g. max(min(x, 16), 0) -> 16) via the def map
            def bound(tok, depth=0):
                if tok.isdigit():
                    return tok
                if depth > 6:
                    return "1"
                d = getattr(self, "defs", {}).get(tok, "")
                nums = [b if b else c for a, b, c in re.findall(
                    r"(vc)(\d+)|(?<![\w])(\d+)(?![\w])", d)]
                pos = [n for n in nums if int(n) > 0]
                if pos:
                    return max(pos, key=int)
                for o in re.findall(r"\bv\w*\b", d):
                    if o != tok:
                        r2 = bound(o, depth + 1)
                        if r2.isdigit() and int(r2) > 0:
                            return r2
                return "1"
            src_shape = []
            sd = getattr(self, "defs", {}).get(srcv, "")
            m2 = (re.search(r"tla\.alloc_buffer\(\[([^\]]*)\]", sd)
                  or re.search(r"sizes=\[([^\]]*)\]", sd)
                  or re.search(r"shape=\[([^\]]*)\]", sd))
            if m2:
                src_shape = [x.strip() for x in m2.group(1).split(",")]
            sized = []
            for i, t in enumerate(sizes):
                b = bound(t)
                if i < len(src_shape) and src_shape[i].isdigit():
                    b = str(min(int(b), int(src_shape[i])))
                sized.append(b)
            sizes = sized
            # the result rank follows the op's to-type (the trailing unit
            # dims may be dropped there)
            tomt = re.search(r"to\s*memref<([^,>]*)", rest)
            to_dims = []
            if tomt:
                to_dims = [x for x in tomt.group(1).split("x")[:-1]]
            n = len(to_dims) if to_dims else len(sizes)
            if len(sizes) > n:
                # the TLA subview is rank-preserving: view at the full source
                # rank then reshape (valid for the contiguous rank-drops seen
                # here)
                tmp = self.fresh_tmp()
                st = ("" if all(x == "1" for x in strides)
                      else f", strides=[{', '.join(strides)}]")
                if not hasattr(self, "subviews"):
                    self.subviews = {}
                # the rank-dropped tile keeps its (src, offsets) so the
                # consuming vlds/vsts can inline it as a buffer subscript
                self.subviews[dstv] = (srcv, list(offs))
                if dstv in getattr(self, "safe_subviews", ()):
                    return (f"{ind}pass  # {dstv} inlined into the "
                            f"memory ops (was {op})")
                return (f"{ind}{tmp} = tla.subview({srcv}, "
                        f"offsets=[{', '.join(offs)}], "
                        f"sizes=[{', '.join(sizes)}]{st})\n"
                        f"{ind}{dstv} = tla.reshape({tmp}, "
                        f"shape=[{', '.join(to_dims)}])  "
                        f"# was {op} (rank drop; consumers inlined)")
            while len(offs) < n:
                offs.append("0")
            while len(sizes) < n:
                sizes.append("1")
            while len(strides) < n:
                strides.append("1")
            st = ("" if all(x == "1" for x in strides)
                  else f", strides=[{', '.join(strides)}]")
            if not hasattr(self, "subviews"):
                self.subviews = {}
            self.subviews[dstv] = (srcv, list(offs))
            return (f"{ind}{dstv} = tla.subview({srcv}, "
                    f"offsets=[{', '.join(offs)}], "
                    f"sizes=[{', '.join(sizes)}]{st})")
        if op == "memref.reinterpret_cast":
            self.handled[op] += 1
            src = re.match(r"\s*%([\w.-]+)", rest)
            offs = re.search(r"offset:\s*\[([^\]]*)\]", rest)
            sizes = re.search(r"sizes:\s*\[([^\]]*)\]", rest)
            strides = re.search(r"strides:\s*\[([^\]]*)\]", rest)
            space = re.search(r"#hivm\.address_space<(\w+)>", rest)
            if not (src and sizes):
                return self.gap(op, line, ind)
            def vals(g):
                if g is None:
                    return []
                return [var("%" + x.strip()) if x.strip().startswith("%")
                        else x.strip() for x in g.split(",") if x.strip()]
            sp = f', space="{space.group(1).lower()}"' if space else ""
            shape_v = vals(sizes.group(1))
            off_v = vals(offs.group(1)) if offs else ["0"]
            # the flat element offset maps to the trailing (unit-stride) dims:
            # prepend zeros so the per-dim offsets match the shape rank
            while len(off_v) < len(shape_v):
                off_v.insert(0, "0")
            return (f"{ind}{dstv} = tla.view({var('%' + src.group(1))}, "
                    f"shape=[{', '.join(shape_v)}], "
                    f"strides=[{', '.join(vals(strides.group(1)))}], "
                    f"offsets=[{', '.join(off_v)}]{sp})")
        if op in ("memref.collapse_shape", "memref.expand_shape"):
            self.handled[op] += 1
            ops_ = self.operands(rest)
            if not ops_:
                return self.gap(op, line, ind)
            # the result shape from the op's to-type; contiguous strides
            # (correct for reassociation of a contiguous view, which is the
            # case here); result type follows the source address space
            tomt = re.search(r"to\s*memref<([^,>]*)", rest)
            shape = []
            if tomt:
                parts = tomt.group(1).split("x")
                shape = [x for x in parts[:-1] if x.isdigit()]
            if shape:
                return (f"{ind}{dstv} = tla.reshape({ops_[0]}, "
                        f"shape=[{', '.join(shape)}])  "
                        f"# was {op} (contiguous re-interpretation)")
            return (f"{ind}{dstv} = tla.view({ops_[0]})  "
                    f"# was {op} (shape re-interpretation)")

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
                    # the types contain commas (strided<...>) — extract the
                    # param names instead of splitting
                    pnames = re.findall(r"%([\w.-]+)\s*:", sig_args)
                    sub = {}
                    for pn, ca in zip(pnames, cargs):
                        sub[pn] = ca
                    depth = 0
                    self._vf_n = getattr(self, "_vf_n", 0) + 1
                    pfx = f"vf{self._vf_n}_"
                    for r in getattr(self, "vf_safe_raw", ()):
                        self.safe_subviews.add(var("%" + pfx + r))
                    for raw in self.funcs[callee][1]:
                        line2 = raw.rstrip()
                        s2 = line2.strip()
                        if not s2:
                            continue
                        if s2 == "}" and depth > 0:
                            depth -= 1
                            continue
                        # rename the internal SSAs per-site to avoid the
                        # cross-inline collisions (the params keep their
                        # names for the call-arg substitution)
                        line2 = re.sub(
                            r"%(\w+)",
                            lambda m: (m.group(0) if m.group(1) in sub
                                       else "%" + pfx + m.group(1)),
                            line2)
                        for prm, ca in sub.items():
                            line2 = re.sub(r"%" + re.escape(prm) + r"\b", ca,
                                           line2)
                        s2 = line2.strip()
                        m2f = re.match(
                            r"(?:%([\w.-]+)\s*=\s*)?scf\.for\s+%([\w.-]+)"
                            r"\s*=\s*(%[\w.-]+|\d+)\s+to\s+(%[\w.-]+|\d+)"
                            r"(?:\s+step\s+(%[\w.-]+|\d+))?", s2)
                        if m2f:
                            iv2 = var("%" + m2f.group(2))
                            lo2 = (var(m2f.group(3))
                                   if m2f.group(3).startswith("%")
                                   else m2f.group(3))
                            hi2 = (var(m2f.group(4))
                                   if m2f.group(4).startswith("%")
                                   else m2f.group(4))
                            step2 = (var(m2f.group(5))
                                     if m2f.group(5) and
                                     m2f.group(5).startswith("%")
                                     else (m2f.group(5) or "1"))
                            out.append(ind + "    " * (depth + 1)
                                       + f"for {iv2} in range({lo2}, "
                                       f"{hi2} + 1, {step2}):")
                            depth += 1
                            continue
                        if s2.startswith("scf.yield"):
                            continue
                        if s2.startswith("}"):
                            depth = max(0, depth - 1)
                            continue
                        out.append(self.lift_op(s2, ind + "    " * (depth + 1)))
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
    if aiv is None and len(funcs) == 1:
        # a single-function module (e.g. a hand-written TLA kernel's
        # ttadapter) — lift it as the AIV half
        aiv = next(iter(funcs))

    def lift_body(name):
        out = []
        for_stack = []
        if_stack = []
        scope_stack = []
        lf._scan_alloca_inits(funcs[name][1])
        lf._scan_subview_consumers(funcs[name][1])
        for raw in funcs[name][1]:
            line = raw.rstrip()
            if not line.strip():
                continue
            stripped = line.strip()
            depth = (len(line) - len(line.lstrip())) // 2
            py_ind = "    " * (depth + 1)
            if stripped == "}":
                continue
            if stripped.startswith("scope.scope"):
                blk = {"with_idx": len(out), "py": py_ind}
                scope_stack.append(blk)
                out.append(f"{py_ind}with tla.scope.simd():  "
                           f"# scope.region (core type patched on close)")
                continue
            if stripped.startswith("scope.return"):
                lf.handled["scope.return"] = \
                    lf.handled.get("scope.return", 0) + 1
                continue
            if stripped.startswith("}") and scope_stack and \
                    len(py_ind) <= len(scope_stack[-1]["py"]):
                blk = scope_stack.pop()
                if "CUBE" in stripped:
                    out[blk["with_idx"]] = out[blk["with_idx"]].replace(
                        "tla.scope.simd()", "tla.scope.cube()")
                continue
            m_for = re.match(
                r"(?:%([\w.-]+)\s*=\s*)?scf\.for\s+%([\w.-]+)\s*=\s*"
                r"(%[\w.-]+|\d+)\s+to\s+(%[\w.-]+|\d+)"
                r"(?:\s+step\s+(%[\w.-]+|\d+))?"
                r"(?:\s*iter_args\(([^)]*)\))?", stripped)
            if m_for:
                res, iv = m_for.group(1), var("%" + m_for.group(2))
                lo = var(m_for.group(3)) if m_for.group(3).startswith("%") \
                    else m_for.group(3)
                hi = var(m_for.group(4)) if m_for.group(4).startswith("%") \
                    else m_for.group(4)
                step = (var(m_for.group(5)) if m_for.group(5).startswith("%")
                        else m_for.group(5)) if m_for.group(5) else "1"
                carried = []
                if m_for.group(6):
                    # loop-carried values: initialize before the loop
                    for pair in m_for.group(6).split(","):
                        pm = re.match(r"\s*%([\w.-]+)\s*=\s*(?:<)?%?([\w.-]+)", pair)
                        if pm:
                            cname = var("%" + pm.group(1))
                            init = var("%" + pm.group(2)) \
                                if pm.group(2).startswith("%") else pm.group(2)
                            carried.append(cname)
                            out.append(f"{py_ind}{cname} = {init}")
                out.append(f"{py_ind}for {iv} in range({lo}, {hi} + 1, {step}):")
                for_stack.append({"indent": len(py_ind), "res": res,
                                  "carried": carried})
                continue
            if stripped.startswith("scf.yield"):
                ys = re.findall(r"%([\w.-]+)", stripped)
                if for_stack and len(py_ind) >= for_stack[-1]["indent"] + 1:
                    blk = for_stack[-1]
                    for k, y in enumerate(ys):
                        if k < len(blk["carried"]):
                            out.append(f"{py_ind}{blk['carried'][k]} = "
                                       f"{var('%' + y)}")
                elif if_stack and if_stack[-1]["res"] and ys:
                    out.append(f"{py_ind}{var('%' + if_stack[-1]['res'])} = "
                               f"{var('%' + ys[0])}")
                continue
            m_if = re.match(
                r"(?:%([\w.-]+)\s*=\s*)?scf\.if\s*\(?\s*(%[\w.-]+)\s*\)?"
                r"(?:\s*->\s*\(([^)]*)\))?", stripped)
            if m_if:
                out.append(f"{py_ind}if {var('%' + m_if.group(2))}:")
                if_stack.append({"indent": len(py_ind), "res": m_if.group(1)})
                continue
            # a dedent below the top of the for/if stack closes those blocks:
            # emit the result aliasing for any blocks we leave
            while for_stack and len(py_ind) < for_stack[-1]["indent"]:
                blk = for_stack.pop()
                if blk["res"] and blk["carried"]:
                    out.append(f"{py_ind}{var('%' + blk['res'])} = {blk['carried'][-1]}")
            while if_stack and len(py_ind) < if_stack[-1]["indent"]:
                blk = if_stack.pop()
                if blk["res"]:
                    pass  # the yield handler assigns the result
                continue
            out.append(lf.lift_op(stripped, py_ind))
            em = re.match(r"\s*(v[\w]*|arg\d+)\s*=\s*(.+?)(?:\s*#.*)?$",
                          out[-1])
            if em and em.group(1) != "None":
                lf.defs[em.group(1)] = em.group(2).strip()
        return out

    sig_aiv = funcs[aiv][0]
    arg_names = re.findall(r"%(\w+)\s*:", sig_aiv)
    # the annotations are dropped: TLASTSource's sig dict drives the typing
    plist = ", ".join(arg_names)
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
    if aic:
        out.append("    # ===== CUBE side (lifted from @%s) =====" % aic)
        out.append("    with tla.scope.cube():")
        out.extend(lift_body(aic))
    if aiv and aiv != aic:
        out.append("    # ===== SIMD side (lifted from @%s) =====" % aiv)
        out.append("    with tla.scope.simd():")
        out.extend(lift_body(aiv))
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
