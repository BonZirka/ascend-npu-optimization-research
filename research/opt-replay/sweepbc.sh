#!/bin/bash
source ~/cann93/cann/set_env.sh >/dev/null 2>&1
export PYTHONPATH=~/aof/src
~/.conda/envs/A5VK-aof/bin/python3 - <<'PY'
import sqlite3, json, sys
from pathlib import Path
sys.path.insert(0, "/home/k84372247/aof/src")
from aof import optchain
home = Path.home()
db = sqlite3.connect(home / "aof-work/optchain-smoke/checkpoints.sqlite3")
state = db.execute("select data from objects where digest = (select digest from entries where name='optchain/step-068.mlir' order by checkpoint desc limit 1)").fetchone()[0].decode()
inp = home / "oc-tmp/bc-in.mlir"
inp.write_text(state)
opt = home / ".conda/envs/A5VK-aof/lib/python3.11/site-packages/triton/backends/ascend/bishengir/bin/bishengir-opt"
out = home / "oc-tmp/bc-out.mlir"
row = db.execute("select data from objects where digest = (select digest from entries where name='optchain/chain' order by checkpoint desc limit 1)").fetchone()
chain = json.loads(row[0])
args = []
for m in chain["steps"]:
    if m["arg"] not in args:
        args.append(m["arg"])
hits = []
for arg in args:
    for lvl in (1, 2):
        ok, _ = optchain.run_opt(opt, inp, arg, "", lvl, out)
        if ok:
            if "hivm.aiv_bitcode" in out.read_text():
                hits.append((arg, lvl))
            break
print("passes that add the bitcode attrs:", hits or "NONE")
PY
