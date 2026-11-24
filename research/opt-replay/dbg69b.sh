#!/bin/bash
source ~/cann93/cann/set_env.sh >/dev/null 2>&1
export PYTHONPATH=~/aof/src
~/.conda/envs/A5VK-aof/bin/python3 - <<'PY'
import sqlite3, json, difflib, sys
from pathlib import Path
sys.path.insert(0, "/home/k84372247/aof/src")
from aof import optchain
home = Path.home()
our = (home / "oc-tmp/s69-out.mlir").read_text()
build = home / "aof-work/optchain-smoke/optchain-build"
dumps = optchain.split_dumps((build / "capture.stderr.txt").read_text() + (build / "capture.stdout.txt").read_text())
cands = [d for d in dumps if d["arg"] == "convert-hivm-to-llvm"]
print("convert-hivm-to-llvm dumps:", len(cands))
gtext = optchain.strip_ir(cands[0]["text"])
a = optchain.canon_lines(our, optchain.alias_defs(our))
b = optchain.canon_lines(gtext, optchain.alias_defs(gtext))
diff = list(difflib.unified_diff(b, a, "genuine", "ours", lineterm="", n=1))
print("\n".join(diff[:20]))
PY
