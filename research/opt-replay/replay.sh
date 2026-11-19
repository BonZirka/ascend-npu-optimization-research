#!/usr/bin/env bash
# Step-by-step replay of the BiShengHIR vector pipeline via bishengir-opt,
# one -pass-pipeline invocation per pass (level 1 = module pass,
# level 2 = func.func pass), options copied verbatim from the reproducer.
# Usage: replay.sh <input.mlir> <steps.tsv> <outdir>
set -u
OPT=$HOME/.conda/envs/A5VK-aof/lib/python3.11/site-packages/triton/backends/ascend/bishengir/bin/bishengir-opt
IN=$1
STEPS=$2
OUT=$3
mkdir -p "$OUT/steps"
PREV=$IN
FAILED=0
while IFS=$'\t' read -r idx level name opts; do
  n=$(printf "%03d" "$idx")
  case "$level" in
    1) [ -n "$opts" ] && body="$name{$opts}" || body="$name";;
    2) [ -n "$opts" ] && body="func.func($name{$opts})" || body="func.func($name)";;
    *) body="$name";;
  esac
  cur="$OUT/steps/$n-$name.mlir"
  err="$OUT/steps/$n-$name.err"
  if ! $OPT "$PREV" "-pass-pipeline=builtin.module($body)" -o "$cur" > "$err" 2>&1; then
    echo "FAIL[$idx] level=$level $name {$opts}"
    tail -4 "$err" | sed 's/^/    /'
    FAILED=1
    break
  fi
  PREV=$cur
done < "$STEPS"
if [ "$FAILED" = 0 ]; then
  echo "ALL $(wc -l < "$STEPS") steps OK -> $PREV"
  cp "$PREV" "$OUT/final.mlir"
fi
