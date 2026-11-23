#!/usr/bin/env python3
"""Bench the sequential-edit candidate vs stock on the device (sanctioned flow).

Per N: stock run (correctness + verbatim-sha gate), stock bench, inject the
candidate, candidate correctness run, candidate bench, restore stock.
"""
import json, shutil, sys
from pathlib import Path
sys.path.insert(0, "/home/k84372247/aof/src")
from aof import roundtrip

fixture = Path("/home/k84372247/aof/examples/scale_shift.py")
cand = Path("/home/k84372247/oc-tmp/seq-work/seq.o")
work = Path("/home/k84372247/aof-work/bench-sequential")
work.mkdir(exist_ok=True)
STOCK_SHA = "61264dbe"  # prefix of the genuine stock npubin
Ns = [4096, 4608, 1048576, 33554432]
kernel = "scale_shift_kernel"
results = []
for n in Ns:
    runtime = work / f"run-n{n}"
    shutil.rmtree(runtime, ignore_errors=True)
    env = {"AOF_BENCH_N": str(n)}
    benv = dict(env); benv["AOF_BENCH"] = "1"
    stock_run = roundtrip.run_user_file(fixture, work, f"stock-n{n}", fixture_env=env, runtime_dir=runtime)
    ok_line = [l for l in stock_run.stdout.splitlines() if "VALIDATION" in l]
    npubin = roundtrip.find_npubin(runtime / "cache", kernel)
    stock_sha = roundtrip.sha256_of(npubin)
    genuine = stock_sha.startswith(STOCK_SHA)
    sb = roundtrip.run_user_file(fixture, work, f"bench-stock-n{n}", fixture_env=benv, runtime_dir=runtime)
    stock_ms = roundtrip.parse_bench_ms(sb.stdout)
    injection = roundtrip.inject(npubin, cand)
    cand_run = roundtrip.run_user_file(fixture, work, f"cand-n{n}", fixture_env=env, runtime_dir=runtime)
    cand_ok = [l for l in cand_run.stdout.splitlines() if "VALIDATION" in l]
    cb = roundtrip.run_user_file(fixture, work, f"bench-cand-n{n}", fixture_env=benv, runtime_dir=runtime)
    cand_ms = roundtrip.parse_bench_ms(cb.stdout)
    injection.npubin.write_bytes(injection.backup.read_bytes())  # restore stock
    entry = {"n": n, "stock_sha_ok": genuine,
             "stock_validation": ok_line[-1] if ok_line else "?",
             "cand_validation": cand_ok[-1] if cand_ok else f"exit={cand_run.returncode}",
             "stock_ms": stock_ms, "cand_ms": cand_ms,
             "speedup": round(stock_ms / cand_ms, 4) if stock_ms and cand_ms else None}
    results.append(entry)
    print(json.dumps(entry), flush=True)
Path("/home/k84372247/oc-tmp/bench-seq-results.json").write_text(json.dumps(results, indent=1))
print("done")
