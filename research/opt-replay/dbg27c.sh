#!/bin/bash
D=$HOME/triton-compilation-logs/20261120_233614_scale_shift_kernel_BLOCK=1024
S=$HOME/aof-work/optchain-smoke/optchain-validate/step-000/state.mlir
echo "=== continuation state at step-27: main function has func_core_type?"
grep -o "func.func @scale_shift_kernel(.*" $S | grep -o "hivm.func_core_type" | head -1 || echo "NO func_core_type on main"
echo "=== corpus: first dump where the MAIN function gains func_core_type:"
for f in $(ls $D/*.mlir | head -40); do
  if grep -qE "^  func.func @scale_shift_kernel\(.*hivm.func_core_type" $f 2>/dev/null || grep -qE "^func.func @scale_shift_kernel\(.*hivm.func_core_type" $f 2>/dev/null; then
    echo "FIRST: $(basename $f)"; break
  fi
done
echo "=== our chain steps 20-28:"
~/.conda/envs/A5VK-aof/bin/python3 -c "
import sqlite3, json
db = sqlite3.connect('$HOME/aof-work/optchain-smoke/checkpoints.sqlite3')
row = db.execute(\"select data from objects where digest = (select digest from entries where name='optchain/chain' order by checkpoint desc limit 1)\").fetchone()
chain = json.loads(row[0])
for m in chain['steps']:
    if 18 <= m['index'] <= 28: print(m['index'], m['arg'], repr(m['opts'])[:60], 'score', m['score'])
"
