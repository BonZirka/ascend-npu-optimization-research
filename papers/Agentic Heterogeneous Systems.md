---
title: "Efficient and Scalable Agentic AI with Heterogeneous Systems"
authors: [Zain Asgar, Michelle Nguyen, Sachin Katti]
year: 2025
version: "arXiv:2507.19635v1 - 25 July 2025"
source: https://arxiv.org/abs/2507.19635v1
reading_status: initial-review-not-reproduced
---

# Efficient and Scalable Agentic AI with Heterogeneous Systems

## Files and links

- PDF: [[attachments/papers/Agentic-Heterogeneous-Systems-2507.19635v1.pdf]].
- Publication: [versioned record](https://arxiv.org/abs/2507.19635v1), [HTML](https://arxiv.org/html/2507.19635v1).
- Code / supplementary material: a complete public implementation was not located in this review.
- Review, **2026-12-03**: selected sections 2.4, 3, 4 and 5; Figure 7 inspected visually. Not executed. Affiliations include Stanford, Gimlet Labs and Intel.

## Problem addressed

How should an agent workflow containing model inference, retrieval, tool calls, memory and control flow be placed across heterogeneous hardware under cost and service constraints?

## Approach

The paper proposes a graph representation, cost-aware planner and heterogeneous compilation/orchestration stack. Section 4.2 maps tasks into MLIR operations/subgraphs, then exposes finer structure such as prefill, decode and expert/tensor parallelism. Runtime resource information informs placement. Figure 7, **PDF p.16**, is the strongest match to the requested Stanford reference: high-level orchestration becomes progressively decomposed MLIR-like graphs.

## Evidence and results

Section 5 explicitly calls results preliminary. The voice-agent study concentrates on the LLM component; it combines empirical inputs and roofline modeling, and simulates a continuous workload with unconstrained hardware availability. Its cost comparisons are modeled deployment studies, not demonstrations of every proposed compiler transformation.

## Limitations

The figure's illustrative syntax is not a released dialect/API specification. Generic MLIR infrastructure does not by itself establish the legality of transformations involving tools, external state or model-output changes. Comprehensive system validation was still underway in the reviewed version.

## Relevance to our research

Useful background for widening the optimization unit beyond a kernel. It supplies a presentation example of multiple representation levels, not a replacement implementation for our framework. See [[research/Workflow optimization - Resource map]].

## Open questions

- Which dialect, effect contracts and lowerings are available as executable code?
- Which system-level findings remain after accounting for communication, deployment constraints and measured workload distributions?
- How would a workflow preserve tool effects and task success when changing decomposition or placement?
