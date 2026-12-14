# Ascend Optimization Finder: presentation with proof-of-concept evidence

A separate English copy of the technical framework pitch, integrated on **2026-12-14**. The original presentation and the standalone two-slide evidence insert remain unchanged.

[Editable PowerPoint](ascend-optimization-technical-poc.pptx) · [PDF](ascend-optimization-technical-poc.pdf)

The main talk now uses the real PD-1972 example instead of the two illustrative slides. The original illustrations remain together at the end of the appendix. The copy contains **35 pages**: 28 main-talk slides including the unnumbered cover, one unnumbered APPENDIX divider, and six archived slides. The numbering denominator remains 28.

## Integrated argument

- **Slides 1–7:** the existing problem statement, current practices, proposition, paper workflows and usage scenarios.
- **Slide 8:** an agent removed an overwritten UB zero fill from real Ascend IR. The 8x16 f32 copy covers all 512 bytes before the first read, with retained synchronization and fixed bounds. This is a local correctness argument.
- **Slide 9:** the recorded editing, compilation-continuation and NPU comparison for the combined candidate. Five interleaved timing rounds remain visible. The medians are 17.2 and 16.5 microseconds per fixture iteration, about 4% lower for the candidate.
- **Slides 10–27:** the existing constraints, target architecture, open research agenda, experiment records and implementation plan. Existing `[REWORK]` markers remain. These slides describe the target framework; the proof of concept does not mark the research questions or full MVP scope as complete.
- **Slide 28:** the evaluation introduction now asks to extend the first case into reproducible findings. The wider evaluation criteria remain intact.
- **Slides 29–33:** the original appendix divider and its four retained slides.
- **Slides 34–35:** the displaced NaN-handling illustration and its expected-investigation walkthrough, preserved in their original order.

The cover notes also acknowledge the first experiment. These and the slide-28 introduction/notes are the only amendments to existing material beyond page counters. Existing slide bodies, notes and package resources otherwise remain preserved.

## What the proof of concept establishes

The experiment supports the feasibility of an agent proposing a concrete internal-IR optimization and the framework continuing compilation through device execution. It does not establish general equivalence of the entire combined candidate, broad kernel coverage or saved engineer time.

The metric includes fixture output allocation/zeroing and host launch work. It is not isolated kernel latency. The performance result belongs to the **combined lineage**, not specifically to the isolated fill deletion on slide 8. The record contains one seed and a tolerance-based reference check. The semantic review identified an A-row limit discrepancy and assumptions required for the scalar-load hoist; slide 9 retains those limitations. No fresh compiler run, NPU run or benchmark was performed while preparing this copy.

The newer-upstream compiler's reported repeated-launch hangs are not used as a controlled speedup baseline. The deck retains the better-described stock/candidate comparison and does not repeat the older report's incorrect edit descriptions or claims that the structural synchronization gate proves absence of stalls.

## Sources and repository state

The requested fetch succeeded through HTTPS after SSH authentication failed. `origin/main` remained at `e0eaf7a`, already an ancestor of local `4cb96f9`; no new remote commits required merging. The four local audit/evidence commits were retained. No remote URL or authentication setting was changed.

- [Original framework deck](../ascend-optimization-technical.pptx) and [original technical outline](../technical-outline.md).
- [Standalone editable proof-of-concept insert](../mvp-evidence/mvp-evidence.pptx).
- [Exact edit audit](../../pd1972-seq3-edits/README.md) and [semantic review](../../pd1972-seq3-edits/semantic-review/README.md).
- [Experiment results](../../../research/opt-replay/RESULTS.md), Follow-up 25 addendum 6, 2026-12-11.
- [Portable experiment archive](../../../experiments/pd1972-gated-lineage-final.aof).

Detailed source attribution, code simplifications, metric scope and correctness limits remain in slide notes. Input hashes and the exact integration plan are pinned in [authoring/integration-plan.json](authoring/integration-plan.json). The displayed benchmark data are retained in the original insert's [evidence file](../mvp-evidence/authoring/evidence.json).

## Editable content and rebuild

Text, code excerpts, tables and diagrams remain native PowerPoint objects. The timing chart remains native and retains its embedded data workbook. PDF pages are exported from the finalized PPTX.

[authoring/build.mjs](authoring/build.mjs) drives the native OOXML assembly, Artifact Tool validation/import and PDF export. [authoring/assemble_poc.py](authoring/assemble_poc.py) preserves the existing package and copies the evidence slides' notes, chart and workbook relationships. It asserts that unaffected existing parts remain byte-identical apart from named page-counter changes. It uses the existing `archive-slides.py` helpers without modifying them.

Set `RUNTIME_NODE_MODULES`, `RUNTIME_PYTHON`, `RUNTIME_BIN_DIR` and `PRESENTATIONS_SKILL_DIR` from Codex's bundled workspace dependencies, then run `build.mjs` with the bundled Node executable. `POC_BUILD_ROOT` optionally selects a fresh private build directory and `POC_PITCH_ROOT` locates the parent pitch directory. `POC_SKIP_PDF=1` omits PDF export. Inputs must match the pinned hashes; inspect a changed source before updating the plan. Manual edits to the final PowerPoint must be reflected in the inputs or integration plan before rebuilding.

Build receipts and temporary render comparisons stay outside the repository. The build manifest records source/output identities and slide mapping; it is not an additional semantic-validation certificate.
