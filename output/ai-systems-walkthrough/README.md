# AI systems: worked walkthroughs

Open [the illustrated walkthrough](index.html). It is a reading document with sequential chapters and previous/next navigation, not a slide deck. It preserves the full FlowCompile explanation from our discussion and applies the same concrete approach to the other technologies.

[Continuous Markdown](walkthrough.md) · [Chapter sources](chapters/) · [Original reference companion](../ai-performance-reference-companion/index.html)

## Reading order

1. A request, a workflow, a kernel: the corrected quotation example and terminology.
2. FlowCompile: task, profiles, composition arithmetic, frontier, selection and evidence.
3. Agent JIT: restaurant task, checked code plans, unnecessary model work, scheduling and caches.
4. CAKE: the paper's schedule fragment and separate kernel/compiler maintenance loops.
5. Hyperloom: a serving mission, documented SGLang example and backend handoff.
6. KernelForge: the contrast with CAKE, a concrete Gluon softmax layout edit, then the Triton-to-assembly vector-add path and host acceptance.
7. AgentPRO: current playlist observations and guarded read reuse.
8. Stanford/Gimlet: progressively exposed agent/model work and heterogeneous placement.
9. Fusion: a worked matrix/bias/ReLU example and compiler/library roles.
10. TileRT: tile dependencies and a request through vLLM/TileRT integration.
11. Megakernel boundaries: NH-TTS phases, measurements and first-output selection.
12. Comparison by the artifact each system changes.

## Use and evidence

The HTML embeds every image and needs no server, external script or stylesheet. Source links need internet access. Vault links require this directory to remain in its repository location. Click figures to enlarge; each chapter has a step index on desktop. “Read all chapters” provides continuous reading. Browser Print includes all chapters.

Published artifacts, constructed input values and reported results are labelled separately. No cited benchmark was reproduced. The examples do not select a new research direction or mark project questions as solved. Pinned versions and inspection limits are retained in the chapters and underlying vault reviews. Third-party figures retain their original attribution.

Prepared 2026-12-04 from the existing reference companion, the paper/source reviews named in each chapter and the FlowCompile explanation developed in discussion. The separate `eminsk/agentjit` project is distinguished from the Stanford Agent JIT paper.

## Editing

Edit `chapters/*.md` for the text. `authoring/chapters.json` controls chapter order. `authoring/style.css` and `authoring/behavior.js` define the reading interface. Using the bundled Node executable and package directory:

```sh
RUNTIME_NODE_MODULES=/path/to/bundled/node_modules /path/to/bundled/node authoring/build.mjs
```

The builder creates `index.html` and `walkthrough.md` without downloading sources. `authoring/figure-sources.json` records figure provenance. Keep inspection screenshots and other temporary checks outside the repository. The earlier reference companion and presentation remain separate artifacts.
