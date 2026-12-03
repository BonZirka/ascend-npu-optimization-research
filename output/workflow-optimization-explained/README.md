# Workflow optimization explained

An English learning deck explaining workflow optimization through worked requests, returned records, code changes and specific checks. This is separate from the broader field overview and proprietary-presentation reference companion.

[Editable PowerPoint](workflow-optimization-explained.pptx) · [PDF](workflow-optimization-explained.pdf) · [Full reading explanations](explanation.md)

The PowerPoint speaker notes contain the same fuller explanations as the reading document. All text, code, diagrams and five tables are native editable objects. Source titles on the final slide and relevant source footers are clickable in both the PPTX and PDF.

## Learning sequence

1. Workflow optimization explained
2. One request, five records, one answer
3. One unnecessary model call, removed
4. Generated code, executed with new data
5. Parallel research with concrete assignments
6. Reuse playlist IDs instead of fetching them again
7. An invoice becomes fields, arithmetic and a check
8. FlowCompile returns concrete model assignments
9. A concrete tool call rejected before execution
10. What the research artifacts look like
11. Checks on the worked examples
12. One candidate, explicit execution and feedback
13. Sources and deeper reading

## Example provenance

| Slides | Evidence and limits |
| --- | --- |
| 2–4 | Agent JIT Appendix F supplies the restaurant-counting task and code-plan examples. Store names and review counts are illustrative fixtures. Slide 3 isolates the final formatting change, rather than asserting equivalence of the paper's complete plans. |
| 5 | An authored comparison assignment using real facts from CAKE and Agent JIT. Anthropic's Research account supplies the parallel investigation pattern. This is not a captured multi-agent run. |
| 6 | AgentPRO §4.4 supplies the restricted playlist-read replacement. Song IDs are illustrative. The ID view preserves the supported consumer, rather than every field of a playlist response. |
| 7 | A constructed invoice and purchase order illustrate allocating extraction to a model and exact checks to code. This is not a reported FlowCompile deployment. |
| 8 | Exact model/budget assignments transcribed from FlowCompile Figure 1. They are the authors' example configurations, not measured timing or accuracy results. |
| 9 | Agent JIT Appendix F supplies the rejected page-state pattern. The navigation correction is an adapted excerpt satisfying that particular state requirement. |
| 10 | Abbreviated artifacts from the versioned sources, including Stanford/Gimlet Figure 7. They are not runnable inputs to a shared compiler. |
| 11 | Constructed counterexamples exercise the stated conditions of the worked examples. This is not an executed evaluation suite. |
| 12 | An illustrative procedure and failure diagnostic connect the lesson to compiler investigation. They declare neither implementation status nor settled validation/metric policy. |

No cited experiment was reproduced and no performance gains were measured for this deck. [Example data](authoring/examples.json) records the fixtures and transcribed FlowCompile assignments. Detailed URLs and source versions are retained in the notes and authoring source. For original figures and implementation reviews, open the [reference companion](../ai-performance-reference-companion/README.md).

## Authoring and export

`authoring/content.mjs` contains the slide text, explanations and references. `authoring/build.mjs` imports the current PPTX, rewrites the slides with native editable objects, validates the PPTX and generates `explanation.md` from the speaker-note source. It preserves the imported slide/layout structure. A missing input starts a new deck.

Use Codex `load_workspace_dependencies` to locate the bundled Node executable/package directory and Python runtime. Set `RUNTIME_NODE`, `RUNTIME_NODE_MODULES`, `RUNTIME_PYTHON` and `PRESENTATIONS_SKILL_DIR`, then run from `authoring/`:

```sh
export PITCH_BUILD_ROOT="$(mktemp -d)"
"$RUNTIME_NODE" build.mjs
soffice --headless --convert-to pdf --outdir "$PITCH_BUILD_ROOT/final" "$PITCH_BUILD_ROOT/final/workflow-optimization-explained.pptx"
```

The current PPTX beside `authoring/` is the default import source. Set `PRESENTATION_SOURCE` to import another path. The content source rewrites slide content, so reconcile manual PowerPoint edits with the source before rebuilding. Keep temporary previews and validation receipts outside the vault. Inspect every rendered slide before replacing final outputs.
