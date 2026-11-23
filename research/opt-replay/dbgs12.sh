#!/bin/bash
~/.conda/envs/A5VK-aof/bin/python3 - <<'PY'
import json
from pathlib import Path
v = json.loads(Path.home().joinpath("aof-work/optchain-smoke/optchain-validate/step-012/verdict.json").read_text())
print("verdict:", v["verdict"])
print("error:", (v.get("error") or "")[-400:])
PY
