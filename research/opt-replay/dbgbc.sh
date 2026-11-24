#!/bin/bash
source ~/cann93/cann/set_env.sh >/dev/null 2>&1
D=$HOME/triton-compilation-logs/20261120_233614_scale_shift_kernel_BLOCK=1024
echo "=== first corpus dump with aiv_bitcode:"
for f in $(ls $D/*.mlir); do
  if grep -q "hivm.aiv_bitcode" "$f"; then echo "FIRST: $(basename $f | cut -c1-60)"; break; fi
done
export PYTHONPATH=~/aof/src
echo "=== does hivm-infer-func-core-type set them standalone?"
~/.conda/envs/A5VK-aof/bin/python3 - <<'PY'
import sqlite3, json, sys, subprocess
from pathlib import Path
sys.path.insert(0, "/home/k84372247/aof/src")
from aof import optchain
home = Path.home()
db = sqlite3.connect(home / "aof-work/optchain-smoke/checkpoints.sqlite3")
state = db.execute("select data from objects where digest = (select digest from entries where name='optchain/step-068.mlir' order by checkpoint desc limit 1)").fetchone()[0].decode()
inp = home / "oc-tmp/ifc-in.mlir"; out = home / "oc-tmp/ifc-out.mlir"
inp.write_text(state)
opt = home / ".conda/envs/A5VK-aof/lib/python3.11/site-packages/triton/backends/ascend/bishengir/bin/bishengir-opt"
for lvl, pipe in ((1, "builtin.module(hivm-infer-func-core-type)"), (2, "builtin.module(func.func(hivm-infer-func-core-type))")):
    ok, err = optchain.run_opt(opt, inp, "hivm-infer-func-core-type", "", lvl, out)
    if ok:
        text = out.read_text()
        print(f"level {lvl}: ok, aiv_bitcode in output: {'hivm.aiv_bitcode' in text}")
        break
else:
    print("both levels failed:", err[:120])
PY
