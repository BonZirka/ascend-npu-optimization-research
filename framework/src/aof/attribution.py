"""Per-edit attribution: reconstruct the compiled states behind a lineage."""

import base64
import json
import statistics
from pathlib import Path
from typing import TypedDict


class Prefix(TypedDict):
    label: str
    index: int
    state: str
    advance_from: int | None


def lineage_prefixes(chain: dict, entries: list[dict]) -> list[Prefix]:
    """Compile-state sequence for each prefix of an agent lineage.

    The stock row uses the chain's step-000 oracle state with
    ``advance_from = 0``. Each accepted ledger entry (in boundary order)
    becomes a row whose state is the accepted candidate text and whose
    ``advance_from`` is the entry's step — ``None`` when that step is the
    hivmc-entry boundary (``chain["snapshot_step"]``; real chains are
    1-based, so the entry step equals the last step index there), since
    nothing remains to advance into. Rejected entries are skipped.
    """
    boundary = chain.get("snapshot_step", len(chain["steps"]) - 1)
    prefixes: list[Prefix] = [Prefix(
        label="stock", index=0, state=chain["steps"][0]["oracle_state"],
        advance_from=0,
    )]
    for entry in entries:
        if not entry.get("accepted"):
            continue
        step = entry["step"]
        prefixes.append(Prefix(
            label=f"e{len(prefixes)}", index=len(prefixes),
            state=entry["mlir"],
            advance_from=None if step == boundary else step,
        ))
    return prefixes


BENCH_NWAY_SCRIPT = '''
import base64, json, os, uuid
from pathlib import Path

os.environ["TRITON_ALWAYS_COMPILE"] = "0"

payload = json.loads(base64.b64decode("__PAYLOAD_B64__").decode())

from aof import roundtrip


def _emit(result):
    print(json.dumps(result))
    raise SystemExit(0 if result.get("ok") else 1)


def _main():
    root = Path("~/oc-tmp/attribute").expanduser()
    root.mkdir(parents=True, exist_ok=True)
    (root / "payload.json").write_text(json.dumps(payload, indent=1))

    # the cli stages the fixture/cache under $HOME/aof-sequence/<work> on the
    # host: expand both ~ and environment variables or the runs get a
    # nonexistent relative path
    cache_dir = Path(os.path.expanduser(os.path.expandvars(payload["cache_dir"])))
    fixture = Path(os.path.expanduser(os.path.expandvars(payload["fixture"])))
    kernel_name = payload["npubin"]
    rounds = int(payload["rounds"])
    fixture_env = {str(k): str(v) for k, v in dict(payload["aof_m"]).items()}
    variants = {label: base64.b64decode(b64) for label, b64 in payload["variants"].items()}
    tag = uuid.uuid4().hex[:8]

    def run(phase, bench=False):
        env = dict(fixture_env)
        if bench:
            env["AOF_BENCH"] = "1"
        return roundtrip.run_user_file(fixture, root, f"{tag}-{phase}",
                                       fixture_env=env, runtime_dir=cache_dir.parent)

    npubin = roundtrip.find_npubin(cache_dir, kernel_name)
    if npubin is None:
        warm = run("warm")
        if warm.returncode != 0:
            _emit({"ok": False, "error": f"warm run failed: {warm.stderr[-200:]}"})
        npubin = roundtrip.find_npubin(cache_dir, kernel_name)
    if npubin is None:
        _emit({"ok": False, "error": f"no cache npubin for kernel {kernel_name!r} after warm"})
    stock_bytes = npubin.read_bytes()

    results = {}
    try:
        for label, blob in variants.items():
            npubin.write_bytes(blob)
            checked = run(f"val-{label}")
            line = next((l.strip() for l in checked.stdout.splitlines()
                         if l.strip().startswith("VALIDATION:")), "")
            if checked.returncode != 0 or line != "VALIDATION: PASS":
                detail = line or f"no VALIDATION line; stderr tail: {checked.stderr[-160:]}"
                results[label] = {"validation": f"exit {checked.returncode}: {detail}"}
            else:
                results[label] = {"validation": "PASS"}
        failed = [l for l, v in results.items() if v["validation"] != "PASS"]
        if failed:
            _emit({"ok": False, "variants": results,
                   "error": "validation failed: " + "; ".join(
                       f"{l}: {results[l]['validation']}" for l in failed)})
        samples = {label: [] for label in variants}
        for r in range(rounds):
            for label, blob in variants.items():
                npubin.write_bytes(blob)
                benched = run(f"b-r{r}-{label}", bench=True)
                ms = roundtrip.parse_bench_ms(benched.stdout)
                if ms is None:
                    _emit({"ok": False, "variants": results,
                           "error": f"bench parse failed round={r} variant={label}"})
                samples[label].append(ms)
        for label, xs in samples.items():
            results[label] = {"validation": "PASS", "all": xs}
        _emit({"ok": True, "rounds": rounds, "variants": results})
    finally:
        npubin.write_bytes(stock_bytes)


try:
    _main()
except SystemExit:
    raise
except Exception as exc:
    print(json.dumps({"ok": False, "error": f"{type(exc).__name__}: {exc}"}))
    raise SystemExit(1)
'''


def bench_nway(bench, variants: list[tuple[str, bytes]], rounds: int, env: dict, runner) -> dict:
    """Validation-gated interleaved N-way bench over seeded-cache npubin swaps.

    ``bench`` carries the remote bench config from the ``_optchain_runners``
    wiring: ``fixture`` (device path), ``kernel`` (the cache npubin locator) and
    an optional ``cache_dir`` (default ``~/oc-tmp/attribute/cache``).  Each
    variant pairs a label with its compiled npubin bytes; ``env`` is the fixture
    regime environment applied to every device fixture run.  ``runner`` executes
    a python snippet on the NPU host with the CANN env and returns its stdout:
    ``bench_nway`` embeds the payload (base64 variant bytes) in
    ``BENCH_NWAY_SCRIPT`` and hands the script to it.  The device side warms the
    cache once (``TRITON_ALWAYS_COMPILE=0``, the cache entry pre-seeded),
    locates the cache npubin via ``roundtrip.find_npubin``, validates every
    variant (fixture run without ``AOF_BENCH``, ``VALIDATION`` grep) before any
    timing, interleaves ``rounds x variants`` with ``AOF_BENCH=1`` and restores
    the stock bytes at exit.  Returns ``{"ok", "rounds", "variants": {label:
    {"median", "min", "max", "all", "validation"}}}``; any validation failure
    aborts the bench with the failure in the result dict and medians absent.
    """
    if not variants:
        raise ValueError("bench_nway needs at least one variant")
    cache_dir = bench.get("cache_dir") or "~/oc-tmp/attribute/cache"
    if Path(cache_dir).name != "cache":
        # the device swap seeds cache_dir.parent/cache (run_user_file pins
        # TRITON_CACHE_DIR to <runtime>/cache) — a differently named pre-seeded
        # dir would make the npubin swap a silent no-op
        raise ValueError(
            f"bench cache_dir must be named 'cache' (the device swap targets "
            f"{Path(cache_dir).parent / 'cache'}): got {cache_dir!r}")
    payload = {
        "cache_dir": cache_dir,
        "npubin": bench["kernel"],
        "fixture": bench["fixture"],
        "aof_m": {str(k): str(v) for k, v in dict(env or {}).items()},
        "rounds": int(rounds),
        "variants": {label: base64.b64encode(blob).decode("ascii")
                     for label, blob in variants},
    }
    script = BENCH_NWAY_SCRIPT.replace(
        "__PAYLOAD_B64__",
        base64.b64encode(json.dumps(payload).encode()).decode("ascii"))
    try:
        out = runner(script)
    except Exception as exc:
        return {"ok": False, "rounds": rounds, "variants": {},
                "error": f"nway runner failed: {exc}"}
    data = None
    for line in reversed((out or "").strip().splitlines()):
        line = line.strip()
        if line.startswith("{"):
            try:
                data = json.loads(line)
                break
            except ValueError:
                continue
    if not isinstance(data, dict):
        return {"ok": False, "rounds": rounds, "variants": {},
                "error": f"nway device produced no JSON line: {(out or '')[-200:]!r}"}
    reported = data.get("variants") or {}
    expected = [label for label, _ in variants]
    reported_validation = {label: (reported.get(label) or {}).get("validation", "error")
                           for label in expected}
    if not data.get("ok") or any(v != "PASS" for v in reported_validation.values()):
        return {"ok": False, "rounds": rounds,
                "variants": {label: {"validation": v}
                             for label, v in reported_validation.items()},
                "error": data.get("error") or "device reported a validation failure"}
    for label in expected:
        xs = reported[label].get("all") or []
        if len(xs) != rounds:
            return {"ok": False, "rounds": rounds,
                    "variants": {label: {"validation": v}
                                 for label, v in reported_validation.items()},
                    "error": f"{label}: expected {rounds} samples, got {len(xs)}"}
    return {"ok": True, "rounds": rounds,
            "variants": {label: {"validation": "PASS",
                                 "all": reported[label]["all"],
                                 "median": statistics.median(reported[label]["all"]),
                                 "min": min(reported[label]["all"]),
                                 "max": max(reported[label]["all"])}
                         for label in expected}}
