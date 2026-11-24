#!/bin/bash
source ~/cann93/cann/set_env.sh >/dev/null 2>&1
~/.conda/envs/A5VK-aof/bin/python3 - <<'PY'
import json, sqlite3, sys
from pathlib import Path
sys.path.insert(0, "/home/k84372247/aof/src")
from aof import optchain
home = Path.home()
db = sqlite3.connect(home / "aof-work/optchain-smoke/checkpoints.sqlite3")
row = db.execute("select data from objects where digest = (select digest from entries where name='optchain/chain' order by checkpoint desc limit 1)").fetchone()
steps = json.loads(row[0])["steps"]
meta = next(m for m in steps if m["index"] == 60)
print("step 60 meta:", meta)
opt = home / ".conda/envs/A5VK-aof/lib/python3.11/site-packages/triton/backends/ascend/bishengir/bin/bishengir-opt"
state = (home / "oc-tmp/seq-work/in.mlir").read_text()
inp = home / "oc-tmp/dbg60-in.mlir"; inp.write_text(state)
for opts in (meta["opts"], ""):
    for lvl in (1, 2):
        ok, err = optchain.run_opt(opt, inp, "analyze-vector-layout", opts, lvl, home / "oc-tmp/dbg60-out.mlir")
        print(f"opts={opts!r} level={lvl}: ok={ok} err={err[:150]}")
PY
