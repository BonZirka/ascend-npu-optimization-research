#!/bin/bash
source ~/cann93/cann/set_env.sh >/dev/null 2>&1
export PYTHONPATH=~/aof/src
~/.conda/envs/A5VK-aof/bin/python3 - <<'PY'
import sqlite3, json, difflib, subprocess, sys
from pathlib import Path
sys.path.insert(0, "/home/k84372247/aof/src")
from aof import optchain
home = Path.home()
db = sqlite3.connect(home / "aof-work/optchain-smoke/checkpoints.sqlite3")
row = db.execute("select data from objects where digest = (select digest from entries where name='optchain/chain' order by checkpoint desc limit 1)").fetchone()
chain = json.loads(row[0])
step = next(m for m in chain["steps"] if m["index"] == 69)
print("step 69:", step["arg"], "opts:", step["opts"], "score:", step["score"], "level:", step["level"])
state = db.execute("select data from objects where digest = (select digest from entries where name='optchain/step-068.mlir' order by checkpoint desc limit 1)").fetchone()[0].decode()
inp = home / "oc-tmp/s69-in.mlir"; out = home / "oc-tmp/s69-out.mlir"
inp.write_text(state)
opt = home / ".conda/envs/A5VK-aof/lib/python3.11/site-packages/triton/backends/ascend/bishengir/bin/bishengir-opt"
ok, err = optchain.run_opt(opt, inp, step["arg"], step["opts"], step["level"], out)
print("run ok:", ok, err[:100])
our = out.read_text()
# oracle: the dump for convert-hivm-to-llvm (find via oracle_files of the step meta)
oracles = step["oracle_files"]
print("oracles:", oracles)
D = home / "triton-compilation-logs/20261120_233614_scale_shift_kernel_BLOCK=1024"
gtext = optchain.strip_ir((D / oracles[0]).read_text())
a = optchain.canon_lines(our, optchain.alias_defs(our))
b = optchain.canon_lines(gtext, optchain.alias_defs(gtext))
for l in difflib.unified_diff(b, a, "genuine", "ours", lineterm="", n=0):
    print(l[:200])
PY
