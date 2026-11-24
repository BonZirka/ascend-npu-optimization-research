#!/bin/bash
cd ~/aof-work/optchain-smoke
echo "=== options-probe dir:"
ls optchain-build/options-probe/ 2>/dev/null
tail -3 optchain-build/options-probe/induced.log 2>/dev/null
echo "=== induced run stderr tail (re-run the induced cmd):"
source ~/cann93/cann/set_env.sh >/dev/null 2>&1
sh optchain-build/options-probe/cmd.induced.txt > ~/oc-tmp/ind.out 2> ~/oc-tmp/ind.err
echo "exit: $?"
tail -2 ~/oc-tmp/ind.err
echo "=== chain steps mentioning infer-func-core-type:"
~/.conda/envs/A5VK-aof/bin/python3 -c "
import sqlite3, json
db = sqlite3.connect('$HOME/aof-work/optchain-smoke/checkpoints.sqlite3')
row = db.execute(\"select data from objects where digest = (select digest from entries where name='optchain/chain' order by checkpoint desc limit 1)\").fetchone()
chain = json.loads(row[0])
print('options_source:', chain['options_source'])
print([m['index'] for m in chain['steps'] if 'func-core-type' in m['arg']] or 'NONE')
print([ (m['index'], m['arg']) for m in chain['steps'] if m['score'] != 0 ][:14])
"
