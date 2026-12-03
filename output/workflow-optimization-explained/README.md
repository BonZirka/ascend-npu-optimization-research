# Workflow optimization explained

An English learning deck answering what workflow optimization means through practical examples. This is separate from the broader field overview and proprietary-presentation reference companion.

[Editable PowerPoint](workflow-optimization-explained.pptx) · [PDF](workflow-optimization-explained.pdf) · [Full reading explanations](explanation.md)

The PowerPoint speaker notes contain the same fuller explanations as the reading document. Text, diagrams and all four tables are native editable objects. Source titles on the final slide and relevant source footers are clickable in both the PPTX and PDF.

## Learning sequence

1. Workflow optimization explained
2. A workflow is the route from request to result
3. Food comparison: fewer model round trips
4. A program can use data the model has not seen
5. Research: overlap independent investigations
6. Music library: reuse information already obtained
7. Invoices: choose an appropriate executor
8. FlowCompile: choose configurations before deployment
9. How a workflow optimizer works
10. Four research approaches, different decisions
11. The improvement must survive the whole task
12. The connection to our compiler investigation
13. Sources and deeper reading

## Example provenance

| Slides | Evidence and limits |
| --- | --- |
| 2–4 | Explanatory diagrams/pseudocode grounded in Agent JIT. The food task comes from its realistic simulated website benchmark. These are not reproduced traces, exact APIs or measured timings. |
| 5 | Anthropic's production Research engineering account. Company sets A/B/C illustrate assignment, rather than reconstructing an exact run. |
| 6 | AgentPRO's AppWorld music-library example, Figure 2. Its guarded read reuse preserves remaining required work and need not remove a model call. |
| 7 | An illustrative invoice service. This is not a reported FlowCompile deployment or an automatic rewrite demonstrated by that paper. |
| 8 | FlowCompile's model/budget/configuration search. Quality and latency remain a trade-off requiring evaluation. |
| 9–11 | An explanatory organization/comparison of the cited approaches, with their distinct implementation boundaries. |
| 12 | A possible connection to the AscendNPU-IR investigation workflow. It declares neither implementation status nor settled validation/metric policy. |

No cited experiment was reproduced. Detailed URLs and source versions are retained in the notes and authoring source. For original figures and implementation reviews, open the [reference companion](../ai-performance-reference-companion/README.md).

## Authoring and export

`authoring/content.mjs` contains the slide text, explanations and references. `authoring/build.mjs` uses the Codex Artifact Tool to create and validate the PPTX and generate `explanation.md` from the speaker-note source.

Use Codex `load_workspace_dependencies` to locate the bundled Node executable/package directory and Python runtime. Set `RUNTIME_NODE`, `RUNTIME_NODE_MODULES`, `RUNTIME_PYTHON` and `PRESENTATIONS_SKILL_DIR`, then run from `authoring/`:

```sh
export PITCH_BUILD_ROOT="$(mktemp -d)"
"$RUNTIME_NODE" build.mjs
soffice --headless --convert-to pdf --outdir "$PITCH_BUILD_ROOT/final" "$PITCH_BUILD_ROOT/final/workflow-optimization-explained.pptx"
```

Keep temporary previews and validation receipts outside the vault. Inspect every rendered slide before replacing final outputs. Before rebuilding a later revision, check the current PPTX for manual edits and preserve them.
