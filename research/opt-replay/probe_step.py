#!/usr/bin/env python3
"""Try candidate options for one replay step against its dump oracle."""
import re
import subprocess
import sys
from pathlib import Path

OPT = Path.home() / ".conda/envs/A5VK-aof/lib/python3.11/site-packages/triton/backends/ascend/bishengir/bin/bishengir-opt"
D = Path.home() / "triton-compilation-logs/20261119_214528_scale_shift_kernel_BLOCK=1024"
STEPS = Path(sys.argv[1])            # steps3.tsv
MAPF = Path(sys.argv[2])             # steps3.map
RUN = Path(sys.argv[3])              # run dir with steps/
idx = int(sys.argv[4])
options_list = sys.argv[5:]          # candidate option strings ("" == bare)

TOK_RE = re.compile(r"(%arg\d+|%\d+|\^bb\d+|#loc\d+|#map\d+)")
ALIAS_DEF_RE = re.compile(r"^#([A-Za-z_]\w*)\d*\s*=\s*(.+)$")


def canon(text):
    lines = []
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("//"):
            continue
        lines.append(s)
    aliases = {}
    body_start = 0
    for i, s in enumerate(lines):
        if s.startswith("module"):
            body_start = i
            break
        m = ALIAS_DEF_RE.match(s)
        if m:
            aliases[m.group(1)] = m.group(2)
        else:
            body_start = i
            break
    lines = lines[body_start:]
    if aliases:
        names = sorted(aliases, key=len, reverse=True)
        for _ in range(10):
            changed = False
            new_lines = []
            for s in lines:
                orig = s
                for n in names:
                    s = re.sub(rf"#{re.escape(n)}(?![\w])", aliases[n], s)
                new_lines.append(s)
                changed = changed or s != orig
            lines = new_lines
            if not changed:
                break
    ranks = {}
    out = []
    for s in lines:
        def sub(m):
            t = m.group(1)
            if t not in ranks:
                ranks[t] = len(ranks)
            return f"<{'a' if t.startswith('%arg') else t[0]}{ranks[t]}>"
        out.append(TOK_RE.sub(sub, s))
    return out


def extract(text, sym):
    lines = text.splitlines()
    starts = [i for i, l in enumerate(lines)
              if re.search(rf"(?:func|llvm)\.func[^\n]*{re.escape(sym)}\(", l)]
    if not starts:
        return None
    i = starts[0]
    depth = 0
    body = []
    while i < len(lines):
        l = lines[i]
        body.append(l)
        depth += l.count("{") - l.count("}")
        if depth == 0 and len(body) > 1:
            break
        i += 1
    return "\n".join(body)


row = STEPS.read_text().splitlines()[idx]
_, level, name, _ = row.split("\t")
dump_files = MAPF.read_text().splitlines()[idx].split("\t")[1].split(",")
prev = None
cands = sorted(RUN.glob("steps/*.mlir"))
prev_idx = idx - 1
p = RUN / "steps" / f"{prev_idx:03d}-{STEPS.read_text().splitlines()[prev_idx].split(chr(9))[2]}.mlir"
state = p

for opts in options_list:
    body = name
    if opts:
        body = f"{name}{{{opts}}}" if level == "1" else f"func.func({name}{{{opts}}})"
    elif level == "2":
        body = f"func.func({name})"
    out = RUN / f"probe-{idx}.mlir"
    cmd = [str(OPT), str(state), f"-pass-pipeline=builtin.module({body})", "-o", str(out)]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if res.returncode != 0:
        print(f"[{opts or '<bare>'}] RUN FAILED: {res.stderr.strip().splitlines()[-1][:130] if res.stderr else '?'}")
        continue
    ours = out.read_text()
    ok = True
    for f in dump_files:
        gtext = (D / f).read_text()
        if level == "1":
            part = ours
        else:
            m = re.search(r"(?:func|llvm)\.func(?:\s+\w+)*\s+(@[A-Za-z0-9_]+)", gtext)
            part = (extract(ours, m.group(1)) or "") if m else ours
        if canon(part) != canon(gtext):
            ok = False
            break
    print(f"[{opts or '<bare>'}] {'MATCH' if ok else 'diff'}")
    if ok:
        print("WINNER")
        break
