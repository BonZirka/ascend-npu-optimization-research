# Groq TSP: static scheduling, explained

Open `index.html` in a browser. It is a self-contained illustrated document: styles, scripts, twelve original SVG diagrams and four cropped paper figures are embedded. No image CDN, external font or JavaScript dependency is required. The HTML remains readable with JavaScript disabled; enlargement, navigation highlighting, the timing widget and clock simulation use JavaScript.

The walkthrough covers the historical 2020 single-chip TSP, 2022 scheduled multi-chip system, and 2022 BERT mapping. Explanatory timing examples are labelled; they are not simulations of undocumented hardware or new benchmark results. Modern product specifications are not mixed into the historical architecture.

## Source archive and provenance

All PDFs below were retrieved on 2026-12-08. Their vault copies are linked in the HTML. Existing source copyright notices are retained; reproduced figures have individual attributions.

| Vault PDF | Retrieval source | Use |
| --- | --- | --- |
| `attachments/papers/Groq-TSP-ISCA-2020.pdf` | `http://pkamath.com/publications/papers/tsp-isca20.pdf` | Author-hosted copy; title/DOI checked. HTTPS certificate verification failed, so the public HTTP archive was used. Figure 4 stream map and Figure 5 die were rendered from PDF p.4 and cropped without surrounding prose. |
| `attachments/papers/Groq-TSP-Multiprocessor-ISCA-2022.pdf` | `https://cdn.sanity.io/files/chol0sk5/production/81d0c45ed70a10f1804bbd82f2d0076af1186ff0.pdf` | Public copy; title/DOI checked. Figure 12 software stack cropped from PDF p.9. |
| `attachments/papers/Groq-Answer-Fast-BERT-2022.pdf` | `https://arxiv.org/pdf/2206.11062` | arXiv v1. Figure 2 matrix/nonlinear overlap cropped from PDF p.3. |
| `attachments/papers/Groq-TSP-Hot-Chips-2022.pdf` | `https://hc34.hotchips.org/assets/program/conference/day2/Machine%20Learning/HotChips34%20-%20Groq%20-%20Abts%20-%20final.pdf` | Official 69-slide deck; selected slides used to cross-check architectural explanations. No slide image is reproduced in this HTML. |

The document also links the official LATTE 2022 keynote abstract and NVIDIA's NVLink Fusion article, with narrower stated uses. Primary sources support architecture and published measurements; original diagrams explain the mechanisms rather than reproducing a production compiler's internal pipeline.

## Checks

Rendered and inspected at desktop and mobile widths. Verified that all embedded images load, internal anchors resolve, SVG labels stay within their canvases, and no duplicate IDs or JavaScript errors occur. Exercised both valid and invalid timing configurations, reset, figure enlargement/zoom/Escape, and mobile contents navigation. Reading and interacting with the HTML made no network requests. A browser print rendering was inspected; a PDF is not a separate deliverable of this iteration.


## Worked stream chaining (2026-12-08)

Chapter **03b - Worked stream chaining** (`#chaining`) adds a numerical ADD → ReLU → SXM permutation → MUL example. It tracks seven symbolic operand/result streams, eastward and westward transport, three input SRAM reads and one final SRAM write. The SXM inset explicitly moves lane 16 to lane 0 across a superlane boundary.

The diagram preserves the relative resource-region order and shows the trip from central VXM to east SXM and back. Rows outside the inset organize operations rather than physical lane coordinates. Eight selectable dependency events highlight the relevant operations and stream paths; a matching table explains issued instructions versus automatic hops. Event numbers are not hardware cycles or a complete issue order, and the independent C read may overlap earlier work.

Checked the numerical result `[66, 0, 88, 110]`, all event selections and previous/next controls, figure enlargement, desktop/mobile layout, no-JavaScript fallback, anchors, SVG bounds and a print rendering. This is a constructed teaching example, not an executed device program or validated compiler mapping.


## Walkthrough layout revision (2026-12-09)

The chaining chapter now keeps the event selector, previous/next buttons, current symbolic instruction and result in one persistent toolbar directly above a compact landscape diagram. Longer explanation and the full input calculation are expandable. The diagram's height adapts to the available viewport. A focus view expands the same live study panel, retains its controls and selected event, and returns it to the article without losing the reading position. Narrow layouts pan locally to the selected operation. Other source-figure enlargement remains available.

Checked co-visibility of controls and the diagram viewport at 1440×900, 1366×768, 1280×720, 1024×768, 1200×650 and 390×844. All event changes kept the desktop page stationary. Checked full-diagram fit in desktop focus view, focus close/return state, mobile operation visibility after local panning, no-JavaScript fallback, internal anchors, duplicate IDs, SVG text bounds and JavaScript errors. Printing from focus view restores the diagram to its article position before rendering. The example's graph, values and architectural qualifications are unchanged.


## Clock-by-clock topology model (2026-12-09)

Chapter **03c - Clock-by-clock topology** (`#ticks`, live panel `#tick-study`) adds a deterministic 20-tick teaching simulation of the same ADD → ReLU → permutation → MUL calculation. Previous/next tick, reset and a boundary selector show register contents at seven fixed model locations, eastward/westward transport, the instruction wavefront across two superlanes, modeled SXM staging and explicit SRAM writes. The display includes selected lanes 0, 1, 16 and 17. Faded used operands keep propagating. D is partially stored at tick 19 and complete at tick 20. Controls stay above the topology; focus view retains state and returns to the same article position.

The simulation computes the trace from the inputs, permutation and fixed instruction schedule, rather than selecting prewritten event pictures. Each step reads the previous boundary, shifts tracked values and publishes new results simultaneously. Missing scheduled operands and modeled stream collisions are checked. The arithmetic and permutation produce D = `[66, 0, 88, 110]`.

**Evidence boundary:** this is a reduced teaching machine, not Groq assembly, a validated mapping or a cycle-accurate Groq simulator. Horizontal streaming, staggered instruction execution, VXM chaining and SXM permutation are source-backed mechanisms. The seven positions, one-tick operations and permutation input/output timing are invented. The visible permutation staging is explanatory state, not a claim about SXM's actual internal buffers. CAPTURE and EMIT identify phases of one modeled PERMUTE, not two ISA instructions. Fetch/decode, actual stream allocation and wider operand packing are omitted. Rules and the fixed schedule are expandable in the chapter.

Checked all 20 next-tick transitions, previous/reset/jump, exact operand meetings, arithmetic/permutation results, unchanged input SRAM and partial/final D writes. Checked layout and co-visibility at 1440×900, 1366×768, 1280×720, 1024×768, 1200×650, 390×844 and 320×740. On phones the diagram pans inside its viewport. Checked focus state/scroll restoration, all-state SVG text bounds, print restoration from focus, existing event controls/source-figure zoom, unique IDs, anchors, initial topology with JavaScript disabled, and no JavaScript errors or runtime network requests. A small glossary wrapping adjustment also prevents document-wide overflow at 320px.
