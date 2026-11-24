#!/usr/bin/env python3
"""Advance a lineage state through chain steps from_step+1..to_step (self-advancing)."""
import json, sqlite3, sys
from pathlib import Path
sys.path.insert(0, "/home/k84372247/aof/src")
from aof import optchain

home = Path.home()
db = sqlite3.connect(home / "aof-work/optchain-smoke/checkpoints.sqlite3")
row = db.execute("select data from objects where digest = (select digest from entries where name='optchain/chain' order by checkpoint desc limit 1)").fetchone()
steps = json.loads(row[0])["steps"]
opt = home / ".conda/envs/A5VK-aof/lib/python3.11/site-packages/triton/backends/ascend/bishengir/bin/bishengir-opt"

from_step, to_step = int(sys.argv[1]), int(sys.argv[2])
in_state, out_state = Path(sys.argv[3]), Path(sys.argv[4])
state = in_state.read_text()
work = home / "oc-tmp/seq-work"; work.mkdir(parents=True, exist_ok=True)
for meta in steps:
    idx = meta["index"]
    if idx <= from_step or idx > to_step:
        continue
    inp = work / "in.mlir"; inp.write_text(state)
    ok, err = optchain.run_opt(opt, inp, meta["arg"], meta["opts"], meta["level"], work / "out.mlir")
    if not ok:
        print(json.dumps({"failed_at": idx, "arg": meta["arg"], "error": (err or "")[-300:]}))
        sys.exit(1)
    state = (work / "out.mlir").read_text()
out_state.write_text(state)
print(json.dumps({"ok": True, "advanced_to": to_step, "bytes": len(state)}))
