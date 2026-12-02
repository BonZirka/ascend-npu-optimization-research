# Technical deck authoring

`technical-deck.mjs` builds the technical presentation and its appendix through the Codex Artifact Tool, using native PowerPoint text, shapes, connectors and tables. It retains speaker notes and source references. This is the source for `../ascend-optimization-technical.pptx`.

## Dependencies

Use Codex `load_workspace_dependencies` for the bundled Node executable, node_modules and Python executable. Set these paths as `RUNTIME_NODE`, `RUNTIME_NODE_MODULES` and `RUNTIME_PYTHON`. Set `PRESENTATIONS_SKILL_DIR` to the installed Presentations skill directory containing `container_tools/artifact_tool_utils.mjs` and its validators. The original build used Artifact Tool 2.8.146.

LibreOffice (`soffice`) exports the finalized PPTX to PDF. The design uses Arial and Courier New. The reviewed PDF embeds Liberation Sans/Mono substitutions supplied by the export environment.

## Build in a new temporary directory

Run from this authoring directory after setting the four dependency variables above:

```sh
export PITCH_BUILD_ROOT="$(mktemp -d)"
"$RUNTIME_NODE" technical-deck.mjs
soffice --headless --convert-to pdf --outdir "$PITCH_BUILD_ROOT/final" "$PITCH_BUILD_ROOT/final/ascend-optimization-technical.pptx"
```

`PITCH_OUTPUT` optionally selects a different absolute PPTX output path. The finalizer requires a new output/receipt path; use a fresh build directory for each revision.

The script writes a private draft, finalization receipt and `technical-outline.json` under the build directory. It validates slide count, geometry, fonts, editable table ownership and Artifact Tool re-import before writing the final PPTX. Render and inspect all PDF pages before replacing committed deliverables. The JSON contains titles, speaker notes and references, not a substitute for the curated Markdown outline.

When publishing a revision, copy the finalized PPTX and its PDF together, update the curated outline, and commit the iteration. Keep temporary previews, caches and validation receipts outside the vault.

## Title and slide numbering

The cover uses native editable text on the deck's navy background. It is part of the main-deck count, with no visible number on the cover. Ordinary content-slide titles retain their existing typography and margins.

The visible denominator counts slides before the APPENDIX divider only. The divider has no visible counter. Appendix numerators keep their physical positions and may exceed the denominator. Current examples are 31 / 31 on the last main slide and 33 / 31 on the first appendix slide. The physical PPTX/PDF contains 36 pages; finalization and package metadata still use that physical count.

Both `archive-slides.py` and `assemble-native-deck.py` derive the numbering denominator from the main section and report it as `numbering_total`. The builder uses the same convention. After additions or removals, refresh every existing counter and preview.

`2026-11-16-title-order.json` records this cover insertion against base commit `2feb507` and the 33-slide authored source. It imports authored slide 1 and preserves all 32 base slides. Earlier order files remain historical recipes for their recorded bases.

## Removed slides and appendix

From the former slide 9 onward, move removed or rejected main-talk slides to the appendix instead of deleting them. Preserve their native editable content and speaker notes. Use a single unnumbered divider containing only the centered word **APPENDIX**, append newly removed slides after the existing archived slides, and insert new main-talk slides before the divider.

`archive-slides.py` reorders the existing PPTX while preserving the original slide bodies and package resources. It changes visible page counters to match the new order and main-deck total, leaving the divider unnumbered. Select slides by their current main-talk positions; repeat `--slide` to move several slides:

```sh
"$RUNTIME_PYTHON" archive-slides.py \
  --base ../ascend-optimization-technical.pptx \
  --slide 9 \
  --output "$PITCH_BUILD_ROOT/archived-candidate.pptx" \
  --report "$PITCH_BUILD_ROOT/archive-report.json"
```

For the first removal only, supply `--divider-source` pointing to an Artifact Tool-authored PPTX with a word-only, asset-free APPENDIX divider. Later removals reuse the existing divider. The helper requires `lxml` and writes a new output file. Its report supplies the new slide mapping, total count and native-table positions for finalization.

Keep `technical-deck.mjs` aligned: main-slide blocks first, divider block next, archived blocks last. Mark the divider `unnumbered` in the source metadata. Update the Markdown outline and finalizer counts/table positions, finalize the candidate, export its PDF, and check that all existing slide bodies and notes are preserved. Keep frozen backups unchanged.

## Inserting native slides while preserving the delivered deck

`assemble-native-deck.py` imports selected asset-free native slides and their notes from an Artifact Tool-authored revision. A JSON order lists one-based presentation positions as `{"base": N}` or `{"authored": N}`. Every base slide must appear exactly once, including removed slides placed after the existing APPENDIX divider. Existing content and notes are preserved; regular page counters follow the resulting order.

```sh
"$RUNTIME_PYTHON" assemble-native-deck.py \
  --base /absolute/path/to/base.pptx \
  --authored "$PITCH_BUILD_ROOT/final/ascend-optimization-technical.pptx" \
  --order 2026-11-15-research-coverage-order.json \
  --output "$PITCH_BUILD_ROOT/assembled-candidate.pptx" \
  --report "$PITCH_BUILD_ROOT/assembly-report.json"
```

The checked-in `2026-11-15-research-coverage-order.json` is a historical recipe against base commit `4928a7c` and its 29-slide authored source; it does not describe the current order. Select the matching source/base revision or a new order for subsequent work. The helper uses `archive-slides.py` and requires compatible blank layouts, notes and table styles. Resource-bearing slides need a full import instead. Finalize the assembled candidate, render it, and compare every original slide against its new position before publication.

The builder's `researchCoverage` declaration requires a dedicated main-talk slide for each direction after the agenda and before the appendix, in the declared agenda order. Update the declaration and the outline's coverage table when changing research topics or dedicated slide titles.

## Narrative revision on 2026-11-16

`2026-11-16-narrative-order.json` records the revision against base commit `2f9ef79` and the 32-slide authored source. It keeps all 29 base slides, moves the mixed request/context and earlier evaluation slides to the appendix, and imports three new native slides.

Before assembly, apply the two focused amendments: authored slide 5 replaces base slide 5 to add the paper-to-project bridge; authored slide 11 replaces base slide 8 to clarify baseline versus refinement scope. Use `replace-native-slide.py --authored-slide` when source and destination positions differ. Then assemble with this revision's order file, finalize the candidate and export its PDF.

The outline's narrative and coverage tables describe the current main-talk sections. Keep the early experiment definition before architecture, the research block contiguous, and refinement comparisons subordinate to initial feasibility.

## Focused slide replacements

For a change to one native diagram, keep the current delivered PPTX as the base. A complete generation can normalize formatting on unrelated slides. Build the authored revision in a fresh temporary directory, then copy only the requested slide and its speaker notes into a new candidate:

```sh
"$RUNTIME_PYTHON" replace-native-slide.py \
  --base ../ascend-optimization-technical.pptx \
  --authored "$PITCH_BUILD_ROOT/final/ascend-optimization-technical.pptx" \
  --slide 7 \
  --output "$PITCH_BUILD_ROOT/focused-candidate.pptx"
```

The helper resolves the presentation's slide order rather than assuming that file numbers equal slide positions. `--slide` selects the destination; optional `--authored-slide` selects a different source position, defaulting to the destination number. It preserves every other package part byte for byte. It supports native slides with the existing layout and speaker-note relationships; resource-bearing objects need an import workflow instead. The authored content still comes from Artifact Tool.

For several focused changes, run the helper sequentially, using each resulting candidate as the next base. Unchanged speaker-note content is allowed. Run the finalizer on the completed candidate, export that finalized PPTX to PDF and review the result before replacing the canonical files. Compare every unaffected package part and rendered PDF page against the base. Keep the Markdown outline and builder source aligned with the edited slides.

## Source-backed approach comparison — 2026-12-02

`approach-comparison.mjs` adds three native slides after the existing LPO/PRAGMA slide. Their visible source footers are backed by precise claim mappings and URLs in the speaker notes. `approach-comparison-evidence.md` records reference versions, examples and limits, and identifies the Ascend studies as proposals.

`2026-12-02-approach-comparison-order.json` imports authored slides 7–9 into the delivered 33-slide base from commit `edf4dab`, preserving every base slide and its notes. The result has 36 physical slides, 31 main slides and four archived slides after the divider. All original bodies are preserved except their counters. The builder now derives slide/table requirements from authored content.

For this revision, build the 36-slide authored source, assemble with that order against the recorded base, finalize the assembled candidate, export PDF and inspect the three additions. A later revision must use its own base/order recipe.
