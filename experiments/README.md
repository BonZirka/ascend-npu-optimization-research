# Proof-of-Concept Experiment Archives

Five end-to-end experiments of the `aof` framework on distinct Triton kernels,
run 2026-11-18 on the A5 NPU host (CANN 9.3.0, triton-ascend daily wheel,
bishengir-compile `259b7509be87`). Each `.aof` is a self-contained,
full-history experiment snapshot: `aof unpack X.aof DEST` restores a working
directory, `aof unpack X.aof DEST --all` materializes every checkpoint, and
`aof inspect` on the unpacked dir shows the complete phase history
(prepare → edit → evaluate). See `framework/README.md` for the CLI.

## Device-safety policy (verbatim-only runs)

Every device execution in these experiments used the **verbatim captured
compiler command on unmodified IR** (byte-identity of the recompiled original
with the stock binary is recorded per experiment in `evaluate/baseline`).
Agent-edited candidates were **compiled but never launched** (`evaluate
--candidate-from-agent --no-run`, verdict `COMPILED`).

## What each experiment shows

| Archive | Kernel | Agent edit (ttadapter stage) | Baseline device eval | Candidate compile |
|---|---|---|---|---|
| poc-vecadd-final.aof | `add_kernel` | replaced fill+copy of staging buffers with a subview of the initialized region (dead-store elimination) | PASS | COMPILED, binary differs from stock |
| poc-duplicate-mul-final.aof | `mul_kernel` | deleted two `hivm.unlikely_condition`-guarded zero-fills feeding a full overwrite | PASS | COMPILED, binary differs from stock |
| poc-three-op-final.aof | `three_op_kernel` | deleted three guarded scratch-buffer fills (up to 12 KB UB write traffic saved per partial tile) | PASS | COMPILED, binary differs from stock |
| poc-twin-store-final.aof | `twin_store_kernel` | deleted two dead conditional fills (the `other=0.0` load-mask lowering) | PASS | COMPILED, binary differs from stock |
| poc-scale-shift-final.aof | `scale_shift_kernel` | removed guarded fill + no-op copy chain | PASS | COMPILED, binary differs from stock |

Key point: all five agents independently located the *same class* of real
redundancy — guarded `linalg.fill` zero-initialization immediately followed by
a full overwrite (the triton-to-linalg adapter marks those fills
`hivm.unlikely_condition` itself) — and produced compile-verified candidates
through the verbatim captured toolchain. None of the five binaries collapse to
the stock binary, i.e. the edits genuinely change generated code.

## HIVM-stage route-integrity evidence

Every prepare ran with `--stages ttadapter,hivm`: the framework captures the
post-optimization HIVM handoff module and proves route integrity by compiling
it with the derived `hivmc` command — **all five identity gates returned `ok`**
(hivmc output byte-identical to the stock npubin: `95033718…`, `dc7e930c…`,
`ddcef24a…`, `19958a83…`, `61264dbe…`). This is the evidence that the second
editing stage (HIVM handoff IR) lowers verbatim into the production binary.

## Agent session economics

| Experiment | Turns | Tokens in/out | Compile-feedback rounds |
|---|---|---|---|
| poc-vecadd | 4 | 62k / 26k | 1 |
| poc-duplicate-mul | 3 | 30k / 23k | 1 |
| poc-three-op | 4 | 55k / 22k | 1 |
| poc-twin-store | 5 | 92k / 25k | 1 |
| poc-scale-shift | 7 | 222k / 63k | 2 |

Model: GLM-5.3-Flash via csi-provider, temperature 0. Failed provider calls
(timeout) are visible as failed edit checkpoints in poc-vecadd and
poc-scale-shift history — the checkpoint store preserves the full session
record including retries.

## Multi-round optimization and forking

`aof accept W` promotes an agent candidate to the **working base** (`inputs/`)
as a committed checkpoint; the true original IR stays immutable at
`prepare/`, so baseline evaluations remain verbatim. `aof fork SOURCE DEST.aof
--checkpoint N|--at LABEL` creates a trimmed archive copy (history cut at the
fork point, orphan data pruned) — this is how a fresh optimization round
branches off an experiment, including ones whose stage pipeline already
finished (the forked case restarts at the forked checkpoint's stage).

The four ttadapter experiments were continued this way (archives
`poc-*-r2-final.aof`, forked at the round-1 `edit` checkpoint, round-1
candidate accepted, then a second agent session):

| Round-2 archive | Outcome |
|---|---|
| poc-duplicate-mul-r2 | `no_proposal` — nothing further the agent could justify |
| poc-three-op-r2 | `no_proposal` |
| poc-twin-store-r2 | `no_proposal` |
| poc-scale-shift-r2 | **proposal, device-validated**: algebraic strength reduction (fill + 3 muls + add → fill + 1 mul + add); compiled through the captured toolchain, executed on the A5 NPU with verdict PASS (outputs equal, no recompile, stock verified byte-identical to the prepare-time npubin) — the first device-validated round-2 agent optimization. **Measured speed: parity** (x1.03 at n=4096, x0.9996 at n=32M) — the kernel is memory-bound; the eliminated vector multiplies were already hidden under memory traffic, so the claimed ~40% fewer lane-ops does not translate into wall time |

## Speed measurement

`evaluate --candidate-from-agent [--bench-n N]` benchmarks the genuine stock
binary against the candidate on device (warmup 5 + 30 timed iterations, per
fixture `AOF_BENCH` support): the stock slot is restored from the injection
backup, timed, the candidate re-injected, timed again. Every evaluation also
records `stock_matches_prepare`: the stock-run binary must be byte-identical
to `prepare/kernel.npubin` (the verbatim captured compile of the unedited
kernel) or the evaluation FAILs — the comparison baseline is provably genuine
stock, never a round-1 accepted candidate (that one lives only in the agent's
input and never enters the stock path).

Honest result recorded above: correctness and workflow effects are real;
the one speed claim tested so far measured at parity, refuting the agent's
optimistic estimate. The bench turns optimization claims into measurements.

The three honest `no_proposal` rounds are part of the evidence: after the
guarded-fill redundancy is removed, the agents do not fabricate further
"optimizations" without a justification meeting the session contract.

## Reproducing

```bash
aof unpack poc-three-op-final.aof /tmp/three-op --all
aof inspect /tmp/three-op            # checkpoint history
# device phase (requires the A5 NPU host + conda env):
#   aof prepare <fixture> --kernel <k> --work-dir W --stages ttadapter,hivm
#   aof edit W --smoke-host A5run
#   aof evaluate W-eval                      # verbatim stock runs
#   aof evaluate W-eval --candidate-from-agent --no-run   # compile-only
```
