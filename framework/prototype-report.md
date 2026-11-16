# Prototype report: agent-edited Triton-Ascend round trip on the A5 NPU

**Status: demonstrated end-to-end on 2026-11-16.** This report records the
viability prototype built in `framework/src/aof` and the evidence collected on
the A5 NPU host. It shows the idea behind
[the Triton-Ascend rewrite prototype](planning/triton-hivm-prototype.md) and
[the editing-agent brief](planning/hivm-optimization-agent.md) is workable:
an LLM editing agent can, without any rewrite hint, discover a real
redundancy in a captured kernel module, have its edit compiled through the
kernel's own captured compiler invocation, and run correct results on the NPU.
This scaffolding is not the architecture the production framework will use.

## 1. What was demonstrated

1. **Capture.** The framework runs a user fixture with an isolated
   `TRITON_CACHE_DIR` / `TRITON_DUMP_DIR` and `TRITON_DEBUG=1`, and captures
   the **verbatim** bishengir-compile invocation that triton-ascend prints
   (`[DEBUG] cmd_list:`) — the command is never reconstructed. The captured
   module (`kernel.ttadapter.mlir`) is saved into the work dir.
2. **Round trip.** The captured command is patched in exactly three places
   (input path, output path, `--save-temps` dir), recompiles the saved module,
   and the resulting aicore object is injected into the triton cache in place
   of `kernel.npubin`. The rerun hits the cache, loads the injected binary,
   and passes the fixture's own correctness check.
3. **Determinism.** Recompiling the saved module reproduces triton's own
   binary byte-for-byte (sha256 match), so the no-agent round trip cannot
   silently change behavior.
4. **Injection is real.** A corrupted npubin aborts the launch
   (`aclrtLaunchKernelWithHostArgs ... funcHandle NULL`); restoring the
   compiled binary restores correct execution. The cache slot is what
   executes.
5. **Agent editing.** The editing-agent session (GLM-5.3-Flash via the
   csi-provider endpoint) received only the neutral starter prompt, the module
   working copy, case/target facts and op-vocabulary references. It discovered
   and applied its own edit; the edited module compiled, was injected, and the
   validation run passed with no recompile.
6. **Edge validation.** Because the original fixture only exercised full
   tiles, the agent-edited binary was validated on six shapes including
   boundary tiles, three repeats each, and its outputs were bit-identical to
   the baseline's everywhere.

## 2. The editing-agent session (mul_kernel case)

Fixture: `examples/duplicate_mul.py` — `out = x*y + x*y` over `n` elements;
the duplicate multiply is CSE'd away by earlier triton passes, but the
boundary-tile padding fills remain as real, discoverable redundancy.

| Item | Value |
| --- | --- |
| Model | GLM-5.3-Flash (csi-provider, opencode config) |
| Turns / tool calls | 6 / 4 (read_file, write_file, finish) |
| Tokens in / out | 95,345 / 30,930 |
| Wall time | 523 s |
| Consistency checks | passed (proposal=true with changed bytes) |

The agent removed both conditional padding zero-fills of the boundary tile
(`linalg.fill` under `scf.if ... {hivm.unlikely_condition}`) plus the now-dead
compare and constant. Its recorded validity argument: the subsequent
`memref.copy` over `[0, x_8)` alone defines every stored byte; the fills only
wrote kernel-local scratch lanes that are never stored; elementwise
mul/add cannot propagate garbage from discarded lanes into stored lanes. The
edit shrank the compiled binary from 20,576 to 20,168 bytes.

The agent's predicted benefit ("removes two conditional-branch evaluations per
program and two 1024-lane f32 zero-fills on boundary tiles") is recorded next
to the measured outcome in the work-dir report; no performance claim is made
by this prototype.

## 3. Edge-case validation of the edited binary

The original fixture (n=4096) exercised only full tiles — the removed fills
never executed there. The hazard lives at tiles with `x_8 < 1024`, so the same
cache entry (n divisible by 16 keeps the specialization and cache key stable,
so the injected binary is what runs) was rerun with the baseline and the
agent-edited binary:

| n | last-tile stored lanes (x_8) | result |
| --- | --- | --- |
| 4096 | 1024 (full) | PASS, bit-identical |
| 4080 | 1008 | PASS, bit-identical |
| 4064 | 992 | PASS, bit-identical |
| 2032 | 1008 | PASS, bit-identical |
| 1008 | 1008 (single tile) | PASS, bit-identical |
| 16 | 16 of 1024 | PASS, bit-identical |

Each candidate run reallocates the scratch buffers, so the now-uninitialized
padding lanes held different garbage on every run; stored outputs were
bit-identical to the baseline in all 18 observations (`torch.equal`), and the
fixture's own allclose check passed every time. This empirically supports the
agent's validity argument rather than relying on it.

## 4. Draft limits (H03 §2.1 budget categories)

| Limit | Default | Category |
| --- | --- | --- |
| candidate limit | 1 submitted candidate per session | candidate limit |
| model turns | 12 tool-loop iterations | resource limits |
| per model call timeout | 300 s | time limits |
| session wall-clock budget | 1800 s | time limits |
| max output tokens per call | 8192 | resource limits |
| temperature | 0.0 (recorded, not tuned) | model parameters |
| retries per model call | 2 (transient errors only) | resource limits |
| compile timeout | 600 s | time limits |
| validation run timeout | 1800 s | time limits |

Consumption (turns, tool calls, tokens, wall time) is recorded in
`agent/agent-report.json` and echoed into the work-dir report next to the
agent's predicted benefit and the measured outcome. Consistency rules from the
brief are enforced: a claimed edit with unchanged bytes, or `no_proposal` with
changed bytes, is flagged; a `no_proposal` skips compilation before NPU time
is allocated (implemented; exercised only for the proposal path so far).

## 5. Mechanics that made it work

- **Command capture, not recreation:** the printed `[DEBUG] cmd_list:` already
  references the dump-dir paths of the real invocation; only input/output/
  save-temps locations are patched ("respectfully patched").
- **Cache-key stability:** both runs share the identical environment
  (`TRITON_DEBUG=1`, `TRITON_ALWAYS_COMPILE=0`, same isolated cache), so the
  validation run's key matches the baseline's and must hit the cache. The NPU
  host shell exports `TRITON_ALWAYS_COMPILE=1` globally — the tool pins it to
  `0`; without this, every run recompiles and the injection is silently
  bypassed (this failure was observed and diagnosed during development).
- **Specialization-aware shape testing:** runtime `n` arguments are
  specialized on divisibility by 16; edge shapes were chosen div-16 so the
  same cache entry (and thus the same injected binary) applies.
- **Two-host split:** the model endpoint is unreachable from the NPU host, so
  `aof prepare` (baseline + capture) and `aof evaluate` (compile + inject +
  validate) run on the NPU host while `aof edit` runs where the API is
  reachable. Everything needed for editing travels inside the work dir
  (`inputs/`, `case.json`), and the agent artifacts travel back in `agent/`.

## 6. Evidence locations

- Work dirs on the A5 host: `~/aof-work/vecadd2` (no-agent round trip, PASS),
  `~/aof-work/mul-agent` (agent case; `report.md`, `agent/changes.diff`,
  `agent/transcript.jsonl`, `agent/agent-report.json`, `edge/`).
- Scaffold source: `framework/src/aof` (`cli.py`, `roundtrip.py`, `agent.py`);
  fixtures `framework/examples/vecadd.py`, `framework/examples/duplicate_mul.py`.
- Toolchain: triton-ascend 3.6.0.dev20261112+git5044956f, torch_npu
  2.7.1.post11.dev20261020, CANN 9.3.0, bishengir-compile of AscendNPU-IR
  7c698c403.

## 7. What this changes for the proposal

- **H05 risk 2 ("integration costs dominate")** drops from "unknown
  probability" to demonstrably manageable for one route: capture, recompile,
  injection and replay were built and verified in days, with no compiler
  source changes and no CANN patching.
- **H03 §2.3** the MVP path (agent reviews and edits a working copy; the
  framework owns capture, compilation, checking and comparison) has a working
  skeleton, including the brief's acceptance: an engineer can launch without a
  rewrite hint, locate the change in the diff, and replay the saved candidate
  without calling the model again.
- **Experiment contract** the work-dir layout (case.json, inputs/, artifacts/,
  agent/, run-baseline/, run-injected/, report.md) is a concrete instance of
  the proposed record model for a single trial.

## 8. Known limits and next steps

- The scaffold edits the **captured compilation input** (TritonAdapter) rather
  than an HIVM-checkpoint module; an HIVM-stage capture point is the documented
  follow-up.
- One fixture, one kernel, one route, one model; `no_proposal` handling and
  the collection/discovery modes are implemented but not yet exercised.
- Non-div-16 shapes are a different specialization and need their own
  prepare/edit/evaluate cycle; three garbage repeats sample, but do not
  exhaust, the uninitialized-lane space.
- No performance claims: timings were not collected for the edited kernel;
  per the brief, equal runtime is an acceptable outcome and a speedup claim
  would need paired device timing.
- The two-host flow is manual rsync; production would need the environment
  continuation contract from the experiment-contract design.
