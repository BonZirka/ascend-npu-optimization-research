"""Remote verification runner for the optchain sequence.

Deployed on the NPU host (PYTHONPATH=<framework>/src); reads a task JSON
produced by `aof optchain-sequence --host` and either advances a lineage
state across a boundary range or finishes a candidate (the acceptance
criterion).  Usage:

    python -m aof.optchain_verify <task.json> advance --from A --to B
    python -m aof.optchain_verify <task.json> finish --from A

The task JSON carries: steps (chain metas), module_attrs, opt (bishengir-opt
path), hivmc_cmd, stock_sha256.  For "advance", state/candidate names the
input lineage file and the advanced state is written next to it as
<state>.advanced.  For "finish", candidate names the edited state and the
verdict JSON is printed to stdout.
"""
import json
import sys
from pathlib import Path

from . import optchain


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    task_path, mode = argv[0], argv[1]
    opts = {}
    for i in range(2, len(argv), 2):
        opts[argv[i].lstrip("-")] = argv[i + 1]
    task = json.loads(Path(task_path).read_text())
    work = Path(task_path).parent
    opt_bin = Path(task["opt"])
    steps = task["steps"]
    if mode == "advance":
        state = Path(opts["state"]).read_text()
        advanced, failed = optchain.advance_chain(steps, state, int(opts["from"]),
                                                  int(opts["to"]), opt_bin, work)
        if failed is not None:
            print(json.dumps({"ok": False, **failed}))
            return 1
        out = Path(opts["state"] + ".advanced")
        out.write_text(advanced)
        print(json.dumps({"ok": True, "out": str(out)}))
        return 0
    if mode == "finish":
        candidate = Path(opts["candidate"]).read_text()
        verdict = optchain.finish_chain(steps, candidate, int(opts["from"]),
                                        task.get("module_attrs"), opt_bin,
                                        task["hivmc_cmd"], task["stock_sha256"], work)
        print(json.dumps(verdict))
        return 0 if verdict["verdict"] in ("identity", "divergent") else 1
    raise SystemExit(f"unknown mode {mode!r}")


if __name__ == "__main__":
    raise SystemExit(main())
