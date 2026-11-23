#!/bin/bash
source ~/cann93/cann/set_env.sh >/dev/null 2>&1
cd ~/oc-tmp
~/.conda/envs/A5VK-aof/bin/python3 ~/opt-replay/seq_advance.py 8 12 ~/oc-tmp/seq-edit-008.mlir ~/oc-tmp/bis2-012pre.mlir >/dev/null 2>&1
~/.conda/envs/A5VK-aof/bin/python3 ~/opt-replay/seq_advance.py 12 60 ~/oc-tmp/seq-edit-012.mlir ~/oc-tmp/bis2-060-e812.mlir 2>&1 | tail -1
