#!/bin/bash
source ~/cann93/cann/set_env.sh >/dev/null 2>&1
cd ~/oc-tmp
# lineage with only edit-8: advance 0->8 with edit-008, then 8->60 with no further edits
~/.conda/envs/A5VK-aof/bin/python3 ~/opt-replay/seq_advance.py 0 8 ~/oc-tmp/seq-state-000.mlir ~/oc-tmp/bis-008.mlir >/dev/null 2>&1
~/.conda/envs/A5VK-aof/bin/python3 ~/opt-replay/seq_advance.py 8 60 ~/oc-tmp/seq-edit-008.mlir ~/oc-tmp/bis-060-e8.mlir 2>&1 | tail -1
echo "=== with edits 8+10:"
~/.conda/envs/A5VK-aof/bin/python3 ~/opt-replay/seq_advance.py 8 10 ~/oc-tmp/seq-edit-008.mlir ~/oc-tmp/bis-010.mlir >/dev/null 2>&1
~/.conda/envs/A5VK-aof/bin/python3 ~/opt-replay/seq_advance.py 10 60 ~/oc-tmp/seq-edit-010.mlir ~/oc-tmp/bis-060-e810.mlir 2>&1 | tail -1
echo "=== with edits 8+10+12:"
~/.conda/envs/A5VK-aof/bin/python3 ~/opt-replay/seq_advance.py 10 12 ~/oc-tmp/seq-edit-010.mlir ~/oc-tmp/bis-012.mlir >/dev/null 2>&1
~/.conda/envs/A5VK-aof/bin/python3 ~/opt-replay/seq_advance.py 12 60 ~/oc-tmp/seq-edit-012.mlir ~/oc-tmp/bis-060-e81012.mlir 2>&1 | tail -1
