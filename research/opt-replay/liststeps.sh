#!/bin/bash
~/.conda/envs/A5VK-aof/bin/python3 - <<'PY'
import sqlite3, json
from pathlib import Path
db = sqlite3.connect(Path.home() / "aof-work/optchain-smoke/checkpoints.sqlite3")
row = db.execute("select data from objects where digest = (select digest from entries where name='optchain/chain' order by checkpoint desc limit 1)").fetchone()
chain = json.loads(row[0])
for m in chain["steps"]:
    flag = "*" if m.get("inserted") else " "
    print(f"{m['index']:>3}{flag} {m['arg']:<42} score={m['score']}")
PY
