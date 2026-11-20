#!/usr/bin/env python3
"""Build the genuine replay sequence from an autodump index.tsv.

Collapses consecutive same-pass rows into invocations:
- module-scope rows: one invocation per row, unless identical sha1 to the
  previous row (fingerprint noise).
- nested-scope rows: one invocation per run of DISTINCT function symbols;
  a repeat of the same symbol starts a new invocation.
Options are taken from the reproducer pipeline string (exact name match);
ambiguous/absent names are flagged.
"""
import re
import sys
import subprocess
from pathlib import Path

index = Path(sys.argv[1])          # path to index.tsv
dump_dir = index.parent
string_steps = Path(sys.argv[2])   # steps.tsv from parse_pipeline.py
out_path = Path(sys.argv[3])

# --- pipeline-string options lookup -------------------------------------
string_opts = {}
for line in string_steps.read_text().splitlines():
    _, _, name, opts = line.split("\t")
    string_opts.setdefault(name, []).append(opts)

# --- parse index.tsv -----------------------------------------------------
rows = []
for line in index.read_text().splitlines()[1:]:
    seq, fname, pass_name, arg, op, symbol, scope, attempt, sha1, same_as, notes = line.split("\t")
    if scope == "stage":
        continue
    rows.append(dict(seq=int(seq), fname=fname, arg=arg, scope=scope,
                     symbol=symbol, sha1=sha1))

def func_symbol(fname):
    text = (dump_dir / fname).read_text()
    m = re.search(r"(?:func|llvm)\.func(?:\s+\w+)*\s+(@[A-Za-z0-9_]+)", text)
    return m.group(1) if m else "?"

# --- collapse into invocations -------------------------------------------
# print-ir-after-change prints each CHANGED function once per invocation,
# so within one nested invocation every function symbol can appear at most
# once; a repeated symbol (different sha) starts a new invocation.
invocations = []
for r in rows:
    if r["scope"] == "module":
        invocations.append(dict(arg=r["arg"], scope="module", count=1,
                                files=[r["fname"]], syms=set(),
                                last_sym=None, last_sha=r["sha1"]))
        continue
    sym = func_symbol(r["fname"])
    if (invocations and r["arg"] == invocations[-1]["arg"]
            and invocations[-1]["scope"] == "nested"):
        last = invocations[-1]
        if sym == last["last_sym"] and r["sha1"] == last["last_sha"]:
            continue                 # fingerprint noise: same function, same text
        if sym not in last["syms"]:
            last["files"].append(r["fname"])
            last["syms"].add(sym)
            last["last_sym"] = sym
            last["last_sha"] = r["sha1"]
            continue
    invocations.append(dict(arg=r["arg"], scope="nested", count=1,
                            files=[r["fname"]], syms={sym},
                            last_sym=sym, last_sha=r["sha1"]))

# --- emit steps -----------------------------------------------------------
lines = []
warn = []
for k, inv in enumerate(invocations):
    name = inv["arg"]
    opts_list = string_opts.get(name, [])
    if not opts_list:
        opts = ""
        warn.append(f"step {k}: {name} not in reproducer string -> bare")
    elif len(set(opts_list)) == 1:
        opts = opts_list[0]
    else:
        opts = opts_list[min(inv["count"] - 1, len(opts_list) - 1)]
        warn.append(f"step {k}: {name} has {len(opts_list)} option variants, using #{inv['count']}: {opts}")
    level = 1 if inv["scope"] == "module" else 2
    lines.append(f"{k}\t{level}\t{name}\t{opts}")

out_path.write_text("\n".join(lines) + "\n")
map_path = out_path.with_suffix(".map")
map_rows = []
for k, inv in enumerate(invocations):
    map_rows.append(f"{k}\t{','.join(inv['files'])}")
map_path.write_text("\n".join(map_rows) + "\n")
print(f"map -> {map_path}")
print(f"{len(invocations)} invocations -> {out_path}")
for w in warn:
    print("WARN", w)
