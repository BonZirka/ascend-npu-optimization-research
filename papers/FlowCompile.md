---
title: "FlowCompile: An Optimizing Compiler for Structured LLM Workflows"
authors: [Junyan Li, Zhang-Wei Hong, Maohao Shen, Yang Zhang, Chuang Gan]
year: 2026
version: "arXiv:2605.13647v1 - 13 May 2026"
source: https://arxiv.org/abs/2605.13647v1
reading_status: initial-review-not-reproduced
---

# FlowCompile: An Optimizing Compiler for Structured LLM Workflows

## Files and links

- PDF: [[attachments/papers/FlowCompile-2605.13647v1.pdf]].
- Publication: [versioned record](https://arxiv.org/abs/2605.13647v1), [HTML](https://arxiv.org/html/2605.13647v1).
- Code: [README at `f20680447b71f98ffd0a9f4fb9c1035c6bffaeaa`](https://github.com/UMass-Embodied-AGI/FlowCompile/blob/f20680447b71f98ffd0a9f4fb9c1035c6bffaeaa/README.md); [documentation](https://umass-embodied-agi.github.io/FlowCompile/).
- Review, **2026-12-03**: paper sections 3-4, Figure 1 and repository overview. Not executed. This is joint **UMass Amherst, MIT and MIT-IBM Watson AI Lab** work.

## Problem addressed

Choose sub-agent models, reasoning budgets and optional workflow stages without exhaustively running every complete configuration.

## Approach

Compile before deployment: collect reference traces, induce/filter component-level examples, profile model/budget choices, compose profiles with a graph-aware proxy, then retain a Pareto set. Deployment selects among compiled configurations. The documented artifact is `flowcompile.compiled.v2`; this is configuration compilation, not native kernel lowering. Figure 1, **PDF p.4**, depicts the pipeline.

## Evidence and results

Section 4 evaluates four benchmarks with Qwen3 configurations on one H100 using vLLM. The paper evaluates proxy ranking/frontier agreement and held-out accuracy-latency trade-offs. Its main execution model runs LLM calls sequentially; graph branches do not automatically imply concurrent GPU execution.

## Limitations

Component supervision includes reference-model traces and judge filtering. The proxy approximates component interactions and requires empirical validation. Changing models/budgets can change answers: this is a quality-performance trade-off, rather than a semantics-preserving compiler rewrite. Profiling has a cost to amortize.

## Relevance to our research

The useful analogy is measured component profiles supporting cheaper global search. Applying it to our harness would require identifying reusable measurements and validating the ranking model; no speedup or reduction in runs follows automatically. See [[research/Workflow optimization - Resource map]].

## Open questions

- Which parts of an optimization investigation have sufficiently stable, composable costs?
- How would model, prompt, input-distribution and hardware changes invalidate profiles?
- What quality contract would protect the usefulness of findings under a cheaper agent configuration?
