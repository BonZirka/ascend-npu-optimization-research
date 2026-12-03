# AI performance across the stack

For the current topic-indexed materials to use beside the proprietary presentation, open the [reference companion](../ai-performance-reference-companion/README.md). This standalone deck is retained as the earlier iteration.

A separate English presentation introducing workflow compilation, agent-assisted optimization and cross-layer execution. It follows the agreed pitch order and leaves the existing Ascend pitch and approach-comparison deck unchanged.

[Editable PowerPoint](ai-performance-field-overview.pptx) · [PDF](ai-performance-field-overview.pdf) · [Sources and evidence limits](authoring/evidence.md)

## Slide order

1. AI performance across the stack
2. Three optimization objects
3. Agent workflows as programs
4. FlowCompile: configuration before deployment
5. Agent JIT: plans for an incoming task
6. Workflow optimization during execution
7. The optimization harness
8. CAKE: a compiler interface for kernel search
9. Hyperloom: optimization across the serving stack
10. Operator fusion and intermediate traffic
11. Compiler and library roles in fusion
12. Tile dependencies expose scheduling freedom
13. TileRT: decode execution and serving integration
14. Useful boundaries between megakernels
15. An optimization finding needs a clear scope
16. References: workflow and optimization tools
17. References: fusion and execution

Full source links and explanatory notes accompany the relevant slides. The evidence note records which diagrams are conceptual, which mechanisms are proposed and which result comes from a published experiment. No cited benchmark was reproduced for this deck.

## Editing and rebuilding

Text, diagrams, tables and the chart are native editable PowerPoint objects. The chart includes an embedded data workbook. The cover has no visible page number. Other slides use the physical slide number and a total of 17.

`authoring/build.mjs` builds the presentation through the Codex Artifact Tool. `authoring/content.mjs` contains the slide content and source notes. Use Codex `load_workspace_dependencies` to locate the bundled Node runtime, Node modules and Python runtime. Set `RUNTIME_NODE`, `RUNTIME_NODE_MODULES`, `RUNTIME_PYTHON` and `PRESENTATIONS_SKILL_DIR` accordingly, then run from `authoring/`:

```sh
export PITCH_BUILD_ROOT="$(mktemp -d)"
"$RUNTIME_NODE" build.mjs
soffice --headless --convert-to pdf --outdir "$PITCH_BUILD_ROOT/final" "$PITCH_BUILD_ROOT/final/ai-performance-field-overview.pptx"
```

The builder checks slide count, native table/chart coverage, fonts, package integrity and re-import. Render and inspect the resulting PDF before replacing these outputs. Keep previews, temporary builds and validation receipts outside the vault.

Rebuilding creates a fresh deck from the authoring source. Before a later revision, inspect the current PPTX for manual edits and preserve them. Do not overwrite manual edits with an older source version.
