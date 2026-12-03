---
title: "AgentPRO: Coordinating Compiler Optimizations for LLM Agent Workflows"
authors: [Jie Ren, Zheng Wang]
year: 2026
version: "arXiv:2611.00628v1 - 31 October 2026"
source: https://arxiv.org/abs/2611.00628v1
reading_status: initial-review-not-reproduced
---

# AgentPRO: Coordinating Compiler Optimizations for LLM Agent Workflows

## Files and links

- PDF: [[attachments/papers/AgentPRO-2611.00628v1.pdf]].
- Publication: [versioned record](https://arxiv.org/abs/2611.00628v1), [HTML](https://arxiv.org/html/2611.00628v1).
- Code / supplementary material: no complete implementation was located in this review.
- Review, **2026-12-03**: sections 2-4, implementation boundaries and evaluation overview. Not executed. Authors are affiliated with Shaanxi Normal University and University of Leeds; this is not the Stanford MLIR reference.

## Problem addressed

Reduce unnecessary model-generation boundaries and redundant tool/context work as execution information becomes available.

## Approach

A hierarchical representation distinguishes intended duties, generation regions and concrete operations. JIT groups suitable pending generation work; adaptive checks examine generated operations/current observations; PGO transfers useful choices from previous runs. Guarded rewrites retain fallbacks. Example: replace a restricted playlist-ID read with current membership information while preserving the other required reads. Figures 2 and 4 explain the two transformation levels and shared path.

## Evidence and results

On 115 tasks selected from successful historical AppWorld baselines, the paper reports 41.85% lower mean token use, 6.61% lower mean component time and 110 completed tasks. Its single-task adaptive example removes reads but does not independently establish net token/latency savings.

## Limitations

Table 3 separates implemented mechanisms from proposed extensions. Section 4.4 explicitly says the prototype does not implement the general safe-point recompilation design. Restricted AST/backend-contract checks are not a general equivalence checker; profile collection, recovery and failed attempts matter.

## Relevance to our research

This is the closest additional reference for **in-execution workflow optimization**. It helps state why initial plans, current evidence and history expose different opportunities. It does not establish a production MLIR-based adaptive optimizer. See [[research/Workflow optimization - Resource map]].

## Open questions

- Which facts can justify an equivalent tool-result reuse in our environment?
- How should state/version guards invalidate old observations?
- Can reduced model work be demonstrated while preserving finding quality and counting failed attempts/recovery?
