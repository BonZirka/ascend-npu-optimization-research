#!/usr/bin/env python3
"""Validate replay steps against genuine per-pass dumps.

For each step: compare our output (whole module) with the genuine dump.
Module-scope dump: compare whole module. Nested dump: extract the dump's
function from our module and compare function bodies. Both sides are
canonically renumbered (SSA values, blocks, locs, affine maps by first
appearance) so pure numbering differences don't count.
"""
import re
import sys
from pathlib import Path

steps_dir = Path(sys.argv[1])      # run5/steps
map_file = Path(sys.argv[2])       # steps3.map (idx \t dump files)
dump_dir = Path(sys.argv[3])       # autodump dir
upto = int(sys.argv[4]) if len(sys.argv) > 4 else 10**9

DEF_RE = re.compile(r"^\s*((?:func|llvm)\.func(?:\s+\w+)*\s+(@[A-Za-z0-9_]+))")
TOK_RE = re.compile(r"(%arg\d+|%\d+|\^bb\d+|#loc\d+|#map\d+)")


def canon(text):
    ranks = {}
    out = []
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("//"):
            continue
        def sub(m):
            t = m.group(1)
            if t not in ranks:
                ranks[t] = len(ranks)
            return f"<{t[0]}{ranks[t]}>" if not t.startswith("%arg") else f"<a{ranks[t]}>"
        out.append(TOK_RE.sub(sub, s))
    return out


def extract_func(text, sym):
    lines = text.splitlines()
    starts = [i for i, l in enumerate(lines) if re.search(rf"(?:func|llvm)\.func[^\n]*{re.escape(sym)}\(", l)]
    if not starts:
        return None
    i = starts[0]
    indent = len(lines[i]) - len(lines[i].lstrip())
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


first_bad = None
checked = 0
for line in map_file.read_text().splitlines():
    idx, files = line.split("\t")
    idx = int(idx)
    if idx > upto:
        break
    ours_path = steps_dir / f"{idx:03d}-*.mlir"
    matches = list(steps_dir.glob(f"{idx:03d}-*.mlir"))
    if not matches:
        continue
    ours = matches[0].read_text()
    verdicts = []
    for f in files.split(","):
        gtext = (dump_dir / f).read_text()
        gsym = re.search(r"(?:func|llvm)\.func(?:\s+\w+)*\s+(@[A-Za-z0-9_]+)", gtext)
        gsym = gsym.group(1) if gsym else None
        if gsym and gsym in ours and len(re.findall(rf"func\.func[^\n]*{re.escape(gsym)}", ours)) <= 3:
            ours_part = extract_func(ours, gsym) or ""
        else:
            ours_part = ours
        ok = canon(ours_part) == canon(gtext)
        verdicts.append((f, gsym, ok))
        checked += 1
        if not ok and first_bad is None:
            first_bad = (idx, f, ours_part, gtext)
    status = " ".join(("OK " if ok else "DIFF") for _, _, ok in verdicts)
    print(f"step {idx:>3}: {status}")

if first_bad:
    idx, f, ours_part, gtext = first_bad
    print(f"\n=== FIRST DIVERGENCE: step {idx} vs {f}")
    a, b = canon(ours_part), canon(gtext)
    import difflib
    n = 0
    for l in difflib.unified_diff(b, a, "genuine", "ours", lineterm=""):
        print(l[:170])
        n += 1
        if n > 40:
            print("...")
            break
print(f"\nchecked {checked} comparisons; first divergence at "
      f"{'step ' + str(first_bad[0]) if first_bad else 'NONE — all match'}")
