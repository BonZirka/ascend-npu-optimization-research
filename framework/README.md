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
PYTHONPATH=framework/src python3 -m aof.cli framework/examples/vecadd.py \
    --kernel add_kernel --work-dir /tmp/aof-vecadd
```

The command writes `report.md` with the captured and patched commands, binary
hashes and the validation verdict. `examples/vecadd.py` is a self-validating
fixture kernel.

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
