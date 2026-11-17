# Ascend Optimization Finder

Implementation directory for the AscendNPU-IR optimization-discovery framework, inside the existing research Git repository.

**Status:** implementation planning and initial project metadata. Runtime components and package tooling remain to be implemented through the backlog.

## Python

Use Python **3.11**. The interpreter on the NPU host runs the triton-ascend
stack (Python 3.11), and the prototype below runs in that same environment, so
the pin follows the deployed toolchain rather than the newest stable release.

## Prototype scaffolding (viability demonstration)

`src/aof` implements a minimal round-trip that demonstrates the compile-capture-
inject path on a Triton-Ascend installation. This is **not** the architecture
the real framework will be based on; it only shows the idea is workable.

Given a Python file that launches a Triton kernel, `aof`:

1. Runs the file with an isolated `TRITON_CACHE_DIR`/`TRITON_DUMP_DIR` and
   `TRITON_DEBUG=1`, capturing the debug output.
2. Locates the dump directory and cache entry for the requested kernel.
3. Takes the **verbatim compiler command printed by TRITON_DEBUG** (not a
   reconstruction), redirects its input, output and `--save-temps` locations,
   and recompiles the saved `kernel.ttadapter.mlir` with it.
4. Injects the resulting binary into the triton cache in place of the
   `kernel.npubin` (baseline backed up).
5. Reruns the file; the run must hit the cache (no recompile), load the
   injected binary, and produce the same exit code and output.

Usage on the NPU host (environment with CANN/triton loaded):

```sh
PYTHONPATH=framework/src python3 -m aof.cli roundtrip framework/examples/vecadd.py \
    --kernel add_kernel --work-dir /tmp/aof-vecadd
```

The command writes `report-baseline.md` with the evaluated IR's SHA-256,
compiler input path, binary hashes and validation verdict.
`examples/vecadd.py` checks the kernel result against a reference.

Evaluation and local smoke checks use the same compiler runner. Each attempt
keeps its IR snapshot, original and executed commands, stdout and stderr in
a fresh directory under `W/artifacts/` or `W/agent/smoke/`. A successful
compile requires a zero exit and a nonempty object file from that attempt.

## Editing-agent phase (per the editing-agent brief)

`aof` follows `planning/hivm-optimization-agent.md`: one editing session per
captured module, original kept outside the agent's writable directory,
`candidate.mlir` initialized as an exact copy, ordinary file-reading and
editing tools, the verbatim neutral starter prompt, exactly one submitted
candidate, `no_proposal` recorded without allocating NPU time.

`aof edit` exits with status 0 for a submitted candidate or a clean
`no_proposal`. After success, run evaluation when `has_candidate` in
`agent/agent-report.json` is true. A failed or inconsistent session exits
with status 1 and records its diagnostic in the same file.

The model endpoint is unreachable from the NPU host, so the agent phase runs
where the API is reachable (it reads the provider, key and base URL from the
opencode config):

```sh
aof prepare  examples/duplicate_mul.py --kernel mul_kernel --work-dir W   # NPU host
aof edit     W --model GLM-5.3-Flash                                      # host with API access
aof evaluate W --candidate-from-agent                                     # NPU host
```

`aof evaluate W` writes `report-baseline.md`. Adding `--candidate-from-agent`
checks the candidate against the SHA-256 saved at submission and writes
`report-candidate.md` with the agent's explanation and the evaluated IR diff.
Either order works. Each compiler invocation retains its input and binary under
`W/artifacts/`. Each evaluation runs the stock fixture in a fresh Triton cache
and injects into the matching cache entry from that run. The injected run shares
that cache. Evaluation stops if the stock run fails or produces anything other
than one cache entry for the requested kernel.
An agent report without the submitted-IR hash is a malformed
record; run `aof edit` again.

`aof roundtrip` remains the no-agent pipeline (prepare + evaluate on the
unedited copy). The session transcript (`agent/transcript.jsonl`), the exact
prompt, the framework-generated diff (`agent/changes.diff`), the model
identifier and the agent's public response are retained in the work dir;
inconsistencies (claimed edit with unchanged bytes, `no_proposal` with changed
bytes) are recorded and flagged.

### Draft limits (H03 §2.1 budget categories)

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
agent's predicted benefit and the measured outcome.

Operational notes:

- The NPU host shell exports `TRITON_ALWAYS_COMPILE=1`; the tool pins it to `0`
  for both runs so the validation run can hit the cache and load the injected
  binary. Both runs share the isolated cache, so the cache key is stable.
- The bishengir compiler build is deterministic: recompiling the saved
  `kernel.ttadapter.mlir` reproduces triton's own binary byte-for-byte. Loading
  of the injected bytes was therefore verified separately (a corrupted npubin
  aborts the launch; the restored binary passes).
- Validated on the A5 host with triton-ascend 3.6.0, torch_npu
  2.7.1.post11.dev20261020 and the bishengir-compile of AscendNPU-IR 7c698c403
  (2026-11-16); work dir `aof-work/vecadd2` holds the passing report.
- The agent phase was validated end-to-end on `examples/duplicate_mul.py`
  (`aof-work/mul-agent`, 2026-11-16): GLM-5.3-Flash ran 6 turns / 4 tool calls
  and removed both conditional padding zero-fills of the boundary tile plus the
  dead compare and constant; the edited module compiled through the captured
  command (20168 vs 20576 bytes baseline), was injected, cache-hit on
  validation with no recompile, and the fixture's own correctness check
  passed.
- Because the original fixture only exercised full tiles (n=4096, where the
  removed fills never execute), the edited binary was additionally validated
  on boundary shapes (n=4080, 4064, 2032, 1008, 16 — last tile with fewer
  stored lanes) against the baseline binary, three repeats each: all runs
  passed and candidate outputs were bit-identical to baseline outputs. See
  the edge-case section appended to `aof-work/mul-agent/report.md`. Non-div-16
  shapes are a different specialization and need their own cycle.

## Experiment checkpoints

Each completed `prepare`, `edit` and `evaluate` writes a numbered checkpoint
to `W/checkpoints.sqlite3`. For example, after two edits the first edit's
candidate, transcript and decision are still available by checkpoint ID.
An edit that ends with a recorded provider failure or a clean `no_proposal`
also commits its outcome. If a phase raises or the process dies, the last
committed checkpoint stays readable. Working files and external compiler
or NPU actions have their own lifetime.

The internal API accepts any JSON value (object keys are strings) and named
files. Callers choose the names and record shapes. A transaction inherits
its parent's entries, can overwrite or delete individual names, and publishes
all changes together on successful exit. `fresh=True` starts an empty snapshot
and preserves earlier history. SQLite serializes writers to a work directory.
Identical content shares a SHA-256 object across checkpoints.

Run `aof inspect W` to list the checkpoint history and see what the latest
checkpoint added, changed, or removed relative to its parent.
`aof inspect W --checkpoint N` shows the same comparison for checkpoint N.
The comparison uses entry types and hashes without reading the artifact bytes.

```python
from pathlib import Path
from aof.checkpoints import CheckpointStore

store = CheckpointStore(Path("W/checkpoints.sqlite3"))
with store.transaction("compare") as tx:
    tx.put("measurement", {"unit": "cycles", "samples": [120, 119]})
    tx.file("ir", Path("candidate.mlir"))

revision = tx.checkpoint.id
store.history()                         # IDs, parents and labels
store.keys(revision)                    # names present at this checkpoint
samples = store.read(revision, "measurement")["samples"]
Path("recovered.mlir").write_bytes(store.read(revision, "ir"))
```

Preparation records the fixture source, captured IR, stock binary, compiler
command and baseline logs. Editing records the input, submitted module and
session evidence. Evaluation records the compiler input, stock and evaluated
binaries, commands, validation results and report. Reads verify the stored
content hash. Each individual artifact is read into memory.

## Transfer an experiment as one file

An `.aof` file transfers any committed checkpoint history. For example, a
profiler can store samples and a binary trace in `W/checkpoints.sqlite3`.
Run `aof pack W profile.aof`, send that file, and run
`aof unpack profile.aof continued` at the destination. Open
`CheckpointStore(Path("continued/checkpoints.sqlite3"))` to read the original
trace or append an analysis commit. Record names, JSON shapes, files, revision
IDs and parent links survive the transfer.

The version 2 ZIP contains a manifest and the checkpoint database. A generic
history uses `"runtime": null`. The Python module `aof.checkpoint_archive`
also exposes `pack(work, output)` and `unpack(source, dest)` for this case.
For prepared Triton work directories the CLI automatically includes the extra
working files needed to resume execution. Use `--store-only` to export just
the committed history from such a directory. Unpack accepts format version 2.

To edit a prepared Triton experiment elsewhere and return it for evaluation:

```sh
# NPU host, after aof prepare
aof pack W prepared.aof

# Editing host
aof unpack prepared.aof edit-work
aof edit edit-work
aof pack edit-work edited.aof

# Compatible NPU host
aof unpack edited.aof evaluation-work
aof evaluate evaluation-work --candidate-from-agent
```

Pack takes a consistent database snapshot while holding the phase writer lock.
The Triton runtime adds a fixture entry point under `fixture/` and the
`cache/` and `dump/` trees. The cache starts
with the stock binary from preparation. The submitted candidate and every
earlier checkpoint travel in the database. Unpack reconstructs the working
IR, agent submission, baseline logs and available reports in a new or empty
directory. It records local path bindings so evaluation can use the original
compiler recipe at a different location. Transfer archives sequentially
to continue one history.

For a fixture with sibling Python modules or data files, pass
`--fixture-root path/to/fixture-directory` on the first pack. Its files
are included relative to that root and carried forward by subsequent packs.
The entry point comes from the prepare checkpoint. Supporting files come from
the selected tree at pack time. A fixture that locates data relative to
`__file__` can use the same layout after transfer.

The destination supplies its AOF installation, model credentials for editing,
and compatible Triton, compiler, libraries and device for evaluation. Record
nonsecret fixture parameters during preparation, for example
`aof prepare ... --fixture-env AOF_N=4080`, so evaluation reuses them.
Unpack only restores files. Running evaluation executes the supplied Python
fixture and compiler command.

## Implementation plan

- [Implementation tasks](planning/backlog.md)
- [Machine-readable backlog](planning/backlog.json)
- [Research issues](planning/research-backlog.md) — 18 reviews, experiments and evaluation studies, labeled separately in Linear.

[Linear implementation board](https://linear.app/ascendoptimizationfinder/project/ascend-optimization-finder-22c80a5e428f/issues) in **AscendOptimizationFinder** contains 22 technical issues across integration setup, baseline implementation and MVP verification, plus 18 issues labeled Research. Each issue has completion criteria, prerequisite references and source sections. The local backlog records their identifiers and links. Research issues also carry a category label: Paper review, Experiment or Evaluation study. Optional research directions remain unscheduled candidates. Pitch work is outside this board.

The planning target is an MVP by the end of month 4 within a six-month overall horizon. The MVP uses engineer-supplied code, one demonstrated compilation route, one checking policy and one metric. Metric, checker, checkpoint and agent-backend choices remain open prerequisites; the corresponding integrations require those selections before completion.

## Research references

- [H03: mechanism and open research agenda](<../questions/H03 - What is new in our approach.md>)
- [H07: development stages](<../questions/H07 - How long will it take.md>)
- [H08: evaluation plan](<../questions/H08 - How will we check success.md>)

Persistence, interrupted-work recovery and runnable finding replay are MVP requirements. Optional refinements remain subject to evaluation and capacity. Automatic optimization-pass implementation and generated test cases retain their separate future scope.

MVP dialect support: [ASC-43](https://linear.app/ascendoptimizationfinder/issue/ASC-43/deliver-ascendnpu-ir-dialect-knowledge-to-the-agent-for-the-mvp) delivers versioned AscendNPU-IR references to the agent and checks the delivery path on representative fixtures. [Candidate optimization families](<../research/Candidate optimization families.md>) records provisional search scope and an illustrative MLIR rewrite.
