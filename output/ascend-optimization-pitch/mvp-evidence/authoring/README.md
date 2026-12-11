# MVP evidence insert

Two English slides for the internal Ascend Optimization Finder pitch. This is a separate insert; the reviewed main presentation is unchanged.

1. **An agent found redundant work in Ascend IR.** A real s124 before/after example: delete one UB zero-fill call whose entire 512-byte footprint is overwritten before a read. Explain the fixed copy bounds and retained synchronization.
2. **IR edits compiled and executed on an Ascend NPU.** Recorded end-to-end search/continuation/device comparison, with all five timing rounds visible. The result supports a bounded discovery MVP with engineer review.

The editable PowerPoint contains native text and a native chart with an embedded data workbook. MLIR excerpts simplify names and omit signatures; exact archived sources are cited in the notes. The PDF is exported from the finalized PPTX. Numbering is local to this two-slide insert.

## Claim boundaries

- The local dead-fill argument is independent of the combined candidate's other edits. No per-edit performance attribution is available.
- 17.2 → 16.5 µs denotes recorded medians of **fixture launch-path time**, including output allocation/zeroing and host launch work. It is not isolated kernel latency, a significance result or a new measurement.
- The reported on-device reference check uses one fixed-seed fixture and tolerance. Compile success and the structural synchronization gate do not establish semantic equivalence or prove absence of stalls.
- The semantic review identified an A-row limit discrepancy and scalar-hoist preconditions. These remain visible on slide 2. Broader equivalence and expert-effort savings are not established.
- This case edits an already optimized internal checkpoint. It does not demonstrate the earliest possible HIVMC insertion point or a universal optimization strategy.

## Sources

- `research/opt-replay/RESULTS.md`, Follow-up 25 addendum 6 (2026-12-11): the five interleaved timing rounds and recorded reference-check results.
- `experiments/pd1972-gated-lineage-final.aof`: full accepted IR and sequence records.
- `output/pd1972-seq3-edits/s124.diff`, `s124.before.mlir`, `s124.after.mlir`: the exact isolated deletion.
- `output/pd1972-seq3-edits/semantic-review/README.md`: correctness review committed as `fe5ac71`.
- `evidence.json`: the exact displayed data, metric scope and source-deck hash.

The older narrative experiment report has inaccurate edit descriptions and safety claims; those claims are not reused here. Speaker notes retain detailed reasoning and source locations.

## Rebuild

Read `build.mjs`. Set `RUNTIME_NODE_MODULES`, `RUNTIME_PYTHON` and `PRESENTATIONS_SKILL_DIR` using the bundled workspace dependencies. Run with the bundled Node executable. Optional variables: `MVP_BUILD_ROOT` (private build workspace), `MVP_OUTPUT_DIR` (must be inside that workspace) and `MVP_SOURCE_DECK` (style reference). By default a fresh private build directory is created, and the original technical deck is resolved relative to this authoring directory. The source-deck hash is checked to prevent silent template drift.

The builder uses `@oai/artifact-tool`, writes native editable objects, materializes a workbook from the complete literal chart values, and validates before exporting. Use a fresh output directory for each build. Export the resulting PPTX with LibreOffice:

```sh
soffice --headless --convert-to pdf --outdir /path/to/final /path/to/final/mvp-evidence.pptx
```

Rendered PNGs are previews. Authoring sources, evidence and final files are committed together; private build receipts stay outside the repository. No compiler invocation or NPU run is part of slide generation.
