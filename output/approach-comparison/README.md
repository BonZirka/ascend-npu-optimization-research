# CAKE, TileFoundry and Hyperloom — internal comparison

A separate, three-slide presentation for the second internal research discussion. It is independent of the original Ascend Optimization Finder pitch.

[Editable PowerPoint](approach-comparison.pptx) · [PDF](approach-comparison.pdf) · [Claim-to-source mapping](authoring/approach-comparison-evidence.md)

1. **Optimization scope and agent responsibilities** — what each system changes, what the agent controls and what it produces.
2. **Search guidance and acceptance evidence** — analyses, checks and concrete source examples.
3. **Experiments to evaluate in AscendNPU-IR** — proposed comparisons, with references and evaluation questions.

The source versions are recorded in the evidence note and each slide's speaker notes. Repository references use pinned commits from the 2026-11-25 reviews, rechecked on 2026-12-02. The slides distinguish documented mechanisms and reported examples from our proposed Ascend studies. No cited experiment was reproduced for this presentation.

## Authoring and export

`authoring/build.mjs` creates the deck with native editable text, tables and code through the Codex Artifact Tool. `authoring/approach-comparison.mjs` holds the content and source notes. No slide is flattened into an image.

Use Codex `load_workspace_dependencies` to set `RUNTIME_NODE`, `RUNTIME_NODE_MODULES` and `RUNTIME_PYTHON`. Set `PRESENTATIONS_SKILL_DIR` to the installed Presentations skill directory. Run from `authoring/`:

```sh
export PITCH_BUILD_ROOT="$(mktemp -d)"
"$RUNTIME_NODE" build.mjs
soffice --headless --convert-to pdf --outdir "$PITCH_BUILD_ROOT/final" "$PITCH_BUILD_ROOT/final/approach-comparison.pptx"
```

The builder validates three physical slides, native tables, geometry, fonts and re-import. Render and inspect the PDF before copying both final files here. Keep previews and validation receipts outside the vault. Commit each reviewed iteration.
