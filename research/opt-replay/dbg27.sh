#!/bin/bash
source $HOME/cann93/cann/set_env.sh >/dev/null 2>&1
OPT=$HOME/.conda/envs/A5VK-aof/lib/python3.11/site-packages/triton/backends/ascend/bishengir/bin/bishengir-opt
S=$HOME/aof-work/optchain-smoke/optchain-validate/step-000/state.mlir
echo "state lines: $(wc -l < $S)"
echo "=== func.func-wrapped attempt:"
$OPT "$S" '-pass-pipeline=builtin.module(func.func(auto-blockify-parallel-loop))' -o ~/oc-tmp/s27.out 2>&1 | head -4
echo "=== options table entry for auto-blockify:"
python3 -c "import json; t=json.load(open('$HOME/aof-work/optchain-smoke/optchain-build/options-probe/options.json')); print({k:v for k,v in t.items() if 'blockify' in k})"
