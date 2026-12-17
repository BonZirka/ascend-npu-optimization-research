"""The seeded-cache swap bench: one core, shared by every device measurement.

The protocol (see the PD-1972 reports): a complete Triton cache entry is
seeded; the launcher takes the cache hit (TRITON_ALWAYS_COMPILE=0 is pinned
by run_user_file) and loads the npubin directly — the npubin bytes are the
only file swapped.  Every variant is validated (fixture run without the
bench env, "VALIDATION: PASS") BEFORE any timing; rounds interleave the
variants so drift cancels; stock bytes are restored in a finally block.

Callers supply the device specifics as callables:
    npubin      — the cache entry's npubin Path (bytes are swapped)
    run_fixture — (fixture_env dict, phase hint) -> RunResult-like; the phase
                  hint names the run (val-<label>, b-r<r>-<label>)
    variants    — label -> npubin bytes (stock included)
"""
import statistics

from . import roundtrip

VALIDATION_LINE = "VALIDATION:"


def validation_outcome(run_result) -> tuple[bool, str]:
    line = next((l.strip() for l in run_result.stdout.splitlines()
                 if l.strip().startswith(VALIDATION_LINE)), "")
    if run_result.returncode == 0 and line == "VALIDATION: PASS":
        return True, "PASS"
    return False, (line or f"exit {run_result.returncode}: no VALIDATION line; "
                           f"stderr tail: {run_result.stderr[-160:]}")


def swap_bench(npubin, stock_bytes, run_fixture, variants: dict[str, bytes],
               rounds: int, env_base: dict[str, str] | None = None,
               validate: bool = True) -> dict:
    """Validation-gated interleaved N-way bench over npubin swaps.

    Returns {"ok", "rounds", "variants": {label: {validation, all, median,
    min, max}}} — medians present only when EVERY variant validated; any
    validation failure or unparseable bench line aborts with the details in
    the result and stock bytes restored.
    """
    env_base = dict(env_base or {})
    results: dict[str, dict] = {}
    try:
        if validate:
            for label, blob in variants.items():
                npubin.write_bytes(blob)
                ok, detail = validation_outcome(
                    run_fixture(env_base, f"val-{label}"))
                results[label] = {"validation": "PASS" if ok else detail}
        failed = [l for l, v in results.items() if v["validation"] != "PASS"]
        if failed:
            return {"ok": False, "rounds": rounds, "variants": results,
                    "error": "validation failed: " + "; ".join(
                        f"{l}: {results[l]['validation']}" for l in failed)}
        samples: dict[str, list] = {label: [] for label in variants}
        for r in range(rounds):
            for label, blob in variants.items():
                npubin.write_bytes(blob)
                b = run_fixture({**env_base, "AOF_BENCH": "1"}, f"b-r{r}-{label}")
                ms = roundtrip.parse_bench_ms(b.stdout)
                if ms is None:
                    return {"ok": False, "rounds": rounds, "variants": results,
                            "error": f"bench parse failed round={r} variant={label}"}
                samples[label].append(ms)
        for label, xs in samples.items():
            results[label] = {**results.get(label, {}), "all": xs,
                              "median": statistics.median(xs),
                              "min": min(xs), "max": max(xs)}
        return {"ok": True, "rounds": rounds, "variants": results}
    finally:
        npubin.write_bytes(stock_bytes)
