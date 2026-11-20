---
title: "The MLIR Transform Dialect. Your compiler is more powerful than you think"
authors:
  - Martin Paul Lücke
  - Oleksandr Zinenko
  - William S. Moses
  - Michel Steuwer
  - Albert Cohen
year: 2025
version: "arXiv:2409.03864v2 — 9 September 2024; published at CGO 2025"
source: https://arxiv.org/abs/2409.03864v2
reading_status: metadata-and-abstract
---

# The MLIR Transform Dialect. Your compiler is more powerful than you think

## Files and links

- PDF: [[attachments/papers/MLIR-Transform-Dialect-2409.03864v2.pdf]].
- Supplied resource: [Moonlight literature review](https://www.themoonlight.io/en/review/the-mlir-transform-dialect-your-compiler-is-more-powerful-than-you-think). This is a secondary summary; technical claims should be checked against the paper and implementation.
- Publication: [versioned arXiv record](https://arxiv.org/abs/2409.03864v2); [CGO 2025 paper](https://doi.org/10.1145/3696443.3708922).
- Code / supplementary material: [authors' artifact](https://github.com/martin-luecke/cgo25_transform_artifact); [official Transform dialect documentation](https://mlir.llvm.org/docs/Dialects/Transform/).
- Reading state, 2026-11-20: metadata, abstract and supplied summary checked; detailed paper/artifact reading queued.

## Problem addressed

Providing fine-grained control over compiler transformations beyond coarse pass pipelines and flags.

## Approach

Represent transformation control as MLIR operations that compose existing compiler functionality and act on a separate payload program.

## Evidence and results

The abstract reports five case studies. Detailed results and their scope remain to be reviewed.

## Limitations

Pending full-paper and implementation review, particularly transformation coverage and compatibility with our deployed AscendNPU-IR build.

## Relevance to our research

A candidate reference for structured agent edits and experiments with transformation sequencing. Related: [[questions/Q10 - Agent tools and editing constraints]], [[questions/Q08 - Compilation continuation and validation routes]] and [[research/CAKE transcript - IR views and feedback]].

## Open questions

- Which relevant operations and interfaces exist in our compiler build?
- How does this editing interface compare with ordinary textual IR edits on our cases?
- What checks remain necessary after applying a transform script?
