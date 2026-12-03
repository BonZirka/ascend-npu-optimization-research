---
title: "One Megakernel is Not Enough: Predicting Where to Cut for Streaming Inference"
authors: [Aditya Chatterjee, Anand Joseph X M, Sanjay Singh Chauhan]
year: 2026
version: "arXiv:2610.35336v1 - 26 October 2026"
source: https://arxiv.org/abs/2610.35336v1
reading_status: initial-review-not-reproduced
---

# One Megakernel is Not Enough: Predicting Where to Cut for Streaming Inference

## Files and links

- PDF: [[attachments/papers/Megakernel-Boundaries-2610.35336v1.pdf]].
- Publication: [versioned record](https://arxiv.org/abs/2610.35336v1).
- Code / supplementary material: a complete public planner/benchmark implementation was not located in this review.
- Review, **2026-12-03**: sections I-IV and evaluation scope. Not executed. All three authors list **NVIDIA** affiliations. This is an identified NVIDIA-authored reference, not confirmation that it is the proprietary presentation's exact "NV MegaKernel" example.

## Problem addressed

How much computation should share a persistent kernel, and which boundaries should remain for a streaming inference objective?

## Approach

The planner combines conventional-graph profiles, standalone service measurements and supported implementation contracts. Region, tile and event models rank compositions and serial/fixed/dynamic resource-sharing policies without timing every composition end to end. Its objective is first publication, not just total compute time.

## Evidence and results

The paper reports selecting the measured best implementation in 13 model/batch cases covering NH-TTS, Qwen3-TTS and Llama-1B on H100 NVL. In the NH-TTS batch-32 example, three specialized overlapping megakernels outperform a monolith. Figures 1-3 illustrate the boundary choices; section VI defines the measured publication metrics.

## Limitations

The ranking model requires baseline profiling, standalone benchmarks and source-declared implementation/resource contracts. It is not hardware-free, does not generate arbitrary fused kernels and selects from a supported pool. Its score is not an exact latency-distribution or p95 prediction. Results do not establish the same partition for every model, batch size or device.

## Relevance to our research

A useful counterweight to "fuse everything": compiler/runtime resource lifetimes and publication dependencies influence the best boundary. It also illustrates using cheaper component evidence to reduce full-candidate runs. See [[research/Fusion and cross-layer execution - Resource map]].

## Open questions

- Which service/resource measurements could rank our candidates reliably?
- Which missed opportunities concern a single IR rewrite versus graph partitioning, launch geometry or runtime policy?
- What deployment-level metric should judge an otherwise faster local kernel?
