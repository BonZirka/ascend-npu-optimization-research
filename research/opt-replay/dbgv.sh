#!/bin/bash
source ~/cann93/cann/set_env.sh >/dev/null 2>&1
V=$HOME/aof-work/optchain-smoke/optchain-validate/step-000
echo "=== hivmc log tail:"
tail -3 $V/verdict.json | python3 -c "import json,sys; d=json.load(sys.stdin); print(d.get('log','')[-500:] if 'log' in d else d)"
echo "=== unfaithful steps:"
~/.conda/envs/A5VK-aof/bin/python3 -c "
import sqlite3, json
db = sqlite3.connect('$HOME/aof-work/optchain-smoke/checkpoints.sqlite3')
row = db.execute(\"select data from objects where digest = (select digest from entries where name='optchain/chain' order by checkpoint desc limit 1)\").fetchone()
chain = json.loads(row[0])
print([(m['index'], m['arg'], m['score']) for m in chain['steps'] if m['score'] not in (0, None)])
"
