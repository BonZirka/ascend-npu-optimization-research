#!/bin/bash
source ~/cann93/cann/set_env.sh >/dev/null 2>&1
export PYTHONPATH=~/aof/src
~/.conda/envs/A5VK-aof/bin/python3 - <<'PY'
import difflib, sys
from pathlib import Path
sys.path.insert(0, "/home/k84372247/aof/src")
from aof import optchain
home = Path.home()
our = (home / "oc-tmp/s69-out.mlir").read_text()
corpus = home / "triton-compilation-logs/20261120_233614_scale_shift_kernel_BLOCK=1024"
gtext = optchain.strip_ir((corpus / "0086_ConvertHIVMToLLVM_convert-hivm-to-llvm.mlir").read_text())
a = optchain.canon_lines(our, optchain.alias_defs(our))
b = optchain.canon_lines(gtext, optchain.alias_defs(gtext))
diff = list(difflib.unified_diff(b, a, "genuine", "ours", lineterm="", n=1))
print("\n".join(diff[:20]))
PY
