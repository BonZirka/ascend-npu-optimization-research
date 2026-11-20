#!/bin/bash
source ~/cann93/cann/set_env.sh >/dev/null 2>&1
H=$HOME/.conda/envs/A5VK-aof/lib/python3.11/site-packages/triton/backends/ascend/bishengir/bin/hivmc
LD=$HOME/.conda/envs/A5VK-aof/lib/python3.11/site-packages/triton/backends/ascend/lib/libdevice.10.bc
S=$HOME/aof-work/optchain-smoke/optchain-validate/step-000/snapshot.mlir
$H "$S" --target=Ascend950 --enable-triton-kernel-compile=true "--append-bisheng-options=-cce-link-aicore-ll-module $LD" -o ~/oc-tmp/v.o 2>&1 | tail -4
echo "=== step 9 (pre-vec-fusion) diff vs oracle:"
~/.conda/envs/A5VK-aof/bin/python3 - <<'PY'
import sqlite3, json, difflib, sys
sys.path.insert(0, '/home/k84372247/aof/src')
from aof import optchain
from pathlib import Path
db = sqlite3.connect('/home/k84372247/aof-work/optchain-smoke/checkpoints.sqlite3')
row = db.execute("select data from objects where digest = (select digest from entries where name='optchain/chain' order by checkpoint desc limit 1)").fetchone()
chain = json.loads(row[0])
step = next(m for m in chain['steps'] if m['index'] == 9)
state = db.execute("select data from objects where digest = (select digest from entries where name='optchain/step-008.mlir' order by checkpoint desc limit 1)").fetchone()[0].decode()
# replay step 9 on the step-8 state
out = Path('/home/k84372247/oc-tmp/s9-out.mlir')
ok, err = optchain.run_opt(Path('/home/k84372247/.conda/envs/A5VK-aof/lib/python3.11/site-packages/triton/backends/ascend/bishengir/bin/bishengir-opt'), Path('/home/k84372247/oc-tmp/s9-in.mlir'), step['arg'], step['opts'], step['level'], out)
print('rerun ok:', ok)
PY
