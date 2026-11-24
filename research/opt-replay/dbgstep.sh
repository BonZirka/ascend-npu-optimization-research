#!/bin/bash
source $HOME/cann93/cann/set_env.sh >/dev/null 2>&1
OPT=$HOME/.conda/envs/A5VK-aof/lib/python3.11/site-packages/triton/backends/ascend/bishengir/bin/bishengir-opt
for f in $HOME/opt-replay/run23-genuine/steps/029-in.mlir $HOME/aof-work/optchain-smoke/optchain-build/steps/030-in.mlir; do
  echo "=== $f ($(wc -l < $f) lines):"
  $OPT "$f" -pass-pipeline=builtin.module(hivm-infer-vf-mode) -o /dev/null 2>&1 | head -3
done
echo "=== structural diff (canon-light): module lines + func lines:"
for f in $HOME/opt-replay/run23-genuine/steps/029-in.mlir $HOME/aof-work/optchain-smoke/optchain-build/steps/030-in.mlir; do
  echo "--- $(basename $(dirname $f))/$(basename $f):"
  grep -cE "^(module|  func\.func|func\.func)" "$f"
  grep -E "^func\.func|^  func\.func" "$f" | head -6
done
