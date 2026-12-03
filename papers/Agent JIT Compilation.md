---
title: "Agent JIT Compilation for Latency-Optimizing Web Agent Planning and Scheduling"
authors: [Caleb Winston, Ron Yifeng Wang, Azalia Mirhoseini, Christos Kozyrakis]
year: 2026
version: "arXiv:2605.21470v2 - 29 May 2026"
source: https://arxiv.org/abs/2605.21470v2
reading_status: initial-review-not-reproduced
---

# Agent JIT Compilation for Latency-Optimizing Web Agent Planning and Scheduling

## Files and links

- PDF: [[attachments/papers/Agent-JIT-Compilation-2605.21470v2.pdf]].
- Publication: [versioned record](https://arxiv.org/abs/2605.21470v2); Stanford authors, ICML 2026.
- Code: [README at `ad6df6b8d19573efa4a1155951c6a838f6b1b4d7`](https://github.com/agent-jit-compilation/agent-jit-compilation/blob/ad6df6b8d19573efa4a1155951c6a838f6b1b4d7/README.md); [project page](https://agent-jit-compilation.github.io/).
- Review, **2026-12-03**: sections 3-5, Figure 2, tool contract and public overview. Not executed.

## Problem addressed

Avoid a fresh model decision between every deterministic browser action, and choose an efficient execution strategy for the resulting task.

## Approach

JIT-Planner generates/checks/ranks code plans over reusable tools. JIT-Scheduler compares serial, parallel and hedged execution using sampled latency distributions. Tools specify input/output schemas and pre/postconditions, with optional runtime predicates. This is task-time plan compilation, not a CPU instruction JIT. Figure 2, **PDF p.2**, shows both caches and the executor.

The **planner cache stores reusable action code**; the **scheduler cache stores latency distributions associated with page-schema elements**. Neither should be described merely as a cache of complete plans or finished schedules.

## Evidence and results

The authors report 10.4x speedup for JIT-Planner versus Browser-Use and 2.4x for JIT-Scheduler versus OpenAI CUA across five web applications. These are separate comparisons under their benchmark settings, not one universal agent speedup. Table 1 and sections 4-5 retain model/method distinctions.

## Limitations

Declared tool contracts and reusable browser actions constrain the evaluation. They do not prove arbitrary tool semantics or make duplicate side-effecting actions safe. Planner generation, profiling and execution strategy selection have costs.

## Relevance to our research

Potential reference for explicit tool contracts, deterministic sequences between model decisions and resource-aware scheduling in a harness. Reusing it for compiler investigations remains a separate experiment. See [[research/Workflow optimization - Resource map]].

## Open questions

- Which build/check/measure sequences can execute without another model decision?
- Which operations are safe to parallelize, retry or hedge under device contention and external effects?
- What provenance and environment identity must accompany cached tool code and latency distributions?
