#!/bin/bash
source ~/cann93/cann/set_env.sh >/dev/null 2>&1
OPT=$HOME/.conda/envs/A5VK-aof/lib/python3.11/site-packages/triton/backends/ascend/bishengir/bin/bishengir-opt
S=~/oc-tmp/seq-work/in.mlir
$OPT "$S" '-pass-pipeline=builtin.module(convert-vector-to-hivmave)' -o ~/oc-tmp/dbg55b-out.mlir 2>&1 | head -5 | cut -c1-160
