#!/bin/bash
source ~/cann93/cann/set_env.sh >/dev/null 2>&1
S=$HOME/aof-work/optchain-smoke/optchain-validate/step-000/state.mlir
echo "=== state at failure: main func_core_type?"
grep -c "hivm.func_core_type" $S
echo "=== func.func attempt error:"
$HOME/.conda/envs/A5VK-aof/lib/python3.11/site-packages/triton/backends/ascend/bishengir/bin/bishengir-opt "$S" '-pass-pipeline=builtin.module(func.func(auto-blockify-parallel-loop))' -o ~/oc-tmp/s27.out 2>&1 | head -2 | cut -c1-130
echo "=== unfaithful steps:"
~/.conda/envs/A5VK-aof/bin/python3 -c "
import sqlite3, json
db = sqlite3.connect('$HOME/aof-work/optchain-smoke/checkpoints.sqlite3')
row = db.execute(\"select data from objects where digest = (select digest from entries where name='optchain/chain' order by checkpoint desc limit 1)\").fetchone()
chain = json.loads(row[0])
print([(m['index'], m['arg'], m['score']) for m in chain['steps'] if m['score'] != 0])
"
