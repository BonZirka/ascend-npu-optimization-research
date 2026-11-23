#!/bin/bash
~/.conda/envs/A5VK-aof/bin/python3 - <<'PY'
import sqlite3, json
from pathlib import Path
home = Path.home()
db = sqlite3.connect(home / "aof-work/optchain-smoke/checkpoints.sqlite3")
row = db.execute("select data from objects where digest = (select digest from entries where name='optchain/chain' order by checkpoint desc limit 1)").fetchone()
chain = json.loads(row[0])
for m in chain["steps"]:
    if "bufferize" in m["arg"] or m["index"] in (39, 40, 41):
        print(m["index"], m["arg"], "score", m["score"], m["status"])
state = db.execute("select data from objects where digest = (select digest from entries where name='optchain/step-040.mlir' order by checkpoint desc limit 1)").fetchone()
Path(home / "oc-tmp").mkdir(exist_ok=True)
(home / "oc-tmp/step-040-state.mlir").write_bytes(state[0])
print("state bytes:", len(state[0]))
PY
