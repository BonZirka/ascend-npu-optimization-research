# Technical deck authoring

`technical-deck.mjs` builds the technical presentation, including its appendix with native PowerPoint text, shapes, connectors and tables through the Codex Artifact Tool. It retains speaker notes and source references. This is the source for `../ascend-optimization-technical.pptx`.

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

## Removed slides and appendix

From the former slide 9 onward, move removed or rejected main-talk slides to the appendix instead of deleting them. Preserve their native editable content and speaker notes. Use a single unnumbered divider containing only the centered word **APPENDIX**, append newly removed slides after the existing archived slides, and insert new main-talk slides before the divider.

`archive-slides.py` reorders the existing PPTX while preserving the original slide bodies and package resources. It changes visible page counters to match the new order and total, leaving the divider unnumbered. Select slides by their current main-talk positions; repeat `--slide` to move several slides:

```sh
"$RUNTIME_PYTHON" archive-slides.py \
  --base ../ascend-optimization-technical.pptx \
  --slide 9 \
  --output "$PITCH_BUILD_ROOT/archived-candidate.pptx" \
  --report "$PITCH_BUILD_ROOT/archive-report.json"
```

For the first removal only, supply `--divider-source` pointing to an Artifact Tool-authored PPTX with a word-only, asset-free APPENDIX divider. Later removals reuse the existing divider. The helper requires `lxml` and writes a new output file. Its report supplies the new slide mapping, total count and native-table positions for finalization.

Keep `technical-deck.mjs` aligned: main-slide blocks first, divider block next, archived blocks last. Mark the divider `unnumbered` in the source metadata. Update the Markdown outline and finalizer counts/table positions, finalize the candidate, export its PDF, and check that all existing slide bodies and notes are preserved. Keep frozen backups unchanged.

## Focused slide replacements

For a change to one native diagram, keep the current delivered PPTX as the base. A complete generation can normalize formatting on unrelated slides. Build the authored revision in a fresh temporary directory, then copy only the requested slide and its speaker notes into a new candidate:

```sh
"$RUNTIME_PYTHON" replace-native-slide.py \
  --base ../ascend-optimization-technical.pptx \
  --authored "$PITCH_BUILD_ROOT/final/ascend-optimization-technical.pptx" \
  --slide 7 \
  --output "$PITCH_BUILD_ROOT/focused-candidate.pptx"
```

The helper resolves the presentation's slide order rather than assuming that file numbers equal slide positions. It preserves every other package part byte for byte. It supports native slides with the existing layout and speaker-note relationships; resource-bearing objects need an import workflow instead. The authored content still comes from Artifact Tool.

For several focused changes, run the helper sequentially, using each resulting candidate as the next base. Unchanged speaker-note content is allowed. Run the finalizer on the completed candidate, export that finalized PPTX to PDF and review the result before replacing the canonical files. Compare every unaffected package part and rendered PDF page against the base. Keep the Markdown outline and builder source aligned with the edited slides.
