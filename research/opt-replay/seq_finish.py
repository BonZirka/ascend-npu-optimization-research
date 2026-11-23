#!/usr/bin/env python3
"""Finish a lineage state: replay the tail, complete module attrs, compile with hivmc."""
import hashlib, json, sqlite3, sys
from pathlib import Path
sys.path.insert(0, "/home/k84372247/aof/src")
from aof import optchain

home = Path.home()
db = sqlite3.connect(home / "aof-work/optchain-smoke/checkpoints.sqlite3")
row = db.execute("select data from objects where digest = (select digest from entries where name='optchain/chain' order by checkpoint desc limit 1)").fetchone()
chain = json.loads(row[0])
steps = chain["steps"]
from_step = int(sys.argv[1])
state_path = Path(sys.argv[2])
opt = home / ".conda/envs/A5VK-aof/lib/python3.11/site-packages/triton/backends/ascend/bishengir/bin/bishengir-opt"
work = home / "oc-tmp/seq-work"; work.mkdir(parents=True, exist_ok=True)
state = state_path.read_text()
failed = None
for meta in steps:
    idx = meta["index"]
    if idx <= from_step:
        continue
    inp = work / "fin-in.mlir"; inp.write_text(state)
    ok, err = optchain.run_opt(opt, inp, meta["arg"], meta["opts"], meta["level"], work / "fin-out.mlir")
    if not ok:
        failed = {"failed_at": idx, "arg": meta["arg"], "error": (err or "")[-300:]}
        break
    state = (work / "fin-out.mlir").read_text()
if failed:
    print(json.dumps({"verdict": "invalid", **failed})); sys.exit(0)
snapshot = optchain.ensure_module_attrs(state, chain.get("module_attrs"))
snap = work / "seq-snapshot.mlir"; snap.write_text(snapshot)
hivmc_cmd = json.loads(db.execute("select data from objects where digest = (select digest from entries where name='prepare/hivmc-command' order by checkpoint desc limit 1)").fetchone()[0])
stock_sha = hashlib.sha256(db.execute("select data from objects where digest = (select digest from entries where name='prepare/kernel.npubin' order by checkpoint desc limit 1)").fetchone()[0]).hexdigest()
res = optchain._hivmc_compile(hivmc_cmd, snap, work / "seq.o", 900)
verdict = {"verdict": res["verdict"], "sha256": res.get("sha256"), "stock": stock_sha}
if res["verdict"] == "compiled":
    verdict["verdict"] = "identity" if res["sha256"] == stock_sha else "divergent"
elif res.get("log"):
    verdict["log"] = res["log"][-300:]
verdict["snapshot"] = str(snap)
print(json.dumps(verdict))
