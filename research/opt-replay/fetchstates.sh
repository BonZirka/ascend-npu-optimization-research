#!/bin/bash
~/.conda/envs/A5VK-aof/bin/python3 - <<'PY'
import sqlite3, json
from pathlib import Path
home = Path.home()
db = sqlite3.connect(home / "aof-work/optchain-smoke/checkpoints.sqlite3")
row = db.execute("select data from objects where digest = (select digest from entries where name='optchain/chain' order by checkpoint desc limit 1)").fetchone()
chain = json.loads(row[0])
out = home / "oc-tmp/agent-states"
out.mkdir(exist_ok=True)
for idx in (8, 10, 12, 29, 49, 55, 71):
    meta = next(m for m in chain["steps"] if m["index"] == idx)
    state = db.execute("select data from objects where digest = (select digest from entries where name=? order by checkpoint desc limit 1)",
                       (f"optchain/step-{idx:03d}.mlir",)).fetchone()[0]
    (out / f"step-{idx:03d}.mlir").write_bytes(state)
    print(idx, meta["arg"], len(state))
PY
