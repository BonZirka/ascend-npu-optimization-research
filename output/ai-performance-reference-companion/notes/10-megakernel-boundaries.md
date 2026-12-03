# Megakernels: which boundaries should remain?

**Open when the main discussion mentions:** “NV MegaKernel,” fusing a whole model, streaming inference or cross-phase resource sharing.

## Open first

[Original paper, Figures 1–2 on PDF p.1](https://arxiv.org/pdf/2610.35336v1#page=1) · [Figure 3 on PDF p.3](https://arxiv.org/pdf/2610.35336v1#page=3) · [Local paper](../../../attachments/papers/Megakernel-Boundaries-2610.35336v1.pdf) · [Existing review](../../../papers/Megakernel%20Boundaries.md)

**Work:** Chatterjee, Joseph and Chauhan, *One Megakernel is Not Enough: Predicting Where to Cut for Streaming Inference* (2026), version 1. The authors list NVIDIA affiliations. This does not confirm the identity of the unnamed megakernel example in the proprietary presentation.

## Example to examine: one model, several partitions

![Original Figure 1 comparing six NH-TTS execution layouts](../assets/megakernel-figure1.png)

*Source: the authors' Figure 1, cropped from PDF p.1. Representative layouts from their supported design space, not a universal fusion ladder.*

The model's phases have different execution frequency and publication dependencies. A monolith, several specialized megakernels and a conventional graph expose different resource and scheduling choices.

![Original Figure 3: prefill plus two specialized recurring megakernels with different CTA budgets](../assets/megakernel-figure3.png)

*Source: the authors' Figure 3, cropped from PDF p.3. The 88/44 CTA split belongs to this NH-TTS batch-32 case.*

The point is the preserved phase boundary and different resource budgets. Do not map these phase names onto another model without checking its structure.

## Inputs, outputs and control

| Question | What the paper's planner uses/produces |
| --- | --- |
| Input | Conventional-graph profiles, standalone service measurements and supported implementation/resource contracts. |
| Search space | Supported contiguous region compositions and applicable serial/fixed/dynamic sharing policies. |
| Intermediate models | Region graph, tile/service model and an event graph for first publication. |
| Output | Ranked composition/policy choices. It does not synthesize arbitrary fused kernels. |
| Measurement economy | Rank compositions without running every candidate end to end; baseline/component measurements are still required. |

Follow §§III–IV to see which estimates come from measurements and which come from declared contracts. The method is not hardware-free, and its score is not an exact p95 predictor.

## A reported result, with its conditions

![Original Figure 2: NH-TTS first-audio and throughput comparison](../assets/megakernel-figure2.png)

*Source: the authors' Figure 2, cropped from PDF p.1.*

For **NH-TTS, batch 32, H100 NVL**, the reported three-megakernel composition has **21.4% lower first-audio time than one monolith**. Section VI defines the main latency statistic as the mean of per-batch request-p95 TTFA. This is a first-publication objective, not a generic claim about all execution time.

The paper evaluates supported/qualified implementations and reports correct best-selection outcomes across 13 model/batch cases. That evidence does not establish the same split on another model/device or include every conceivable kernel. No benchmark was reproduced in this review.

## Discussion prompts

- Is the objective total work, first output, steady-state output spacing or aggregate throughput?
- Which resource lifetime or launch geometry makes a boundary valuable?
- What must be measured before the planner can avoid full-candidate measurements?
- When someone says “NVIDIA megakernel,” do they mean this study, another NVIDIA component or simply a kernel running on NVIDIA hardware?

**Related distinctions:** [Fusion toolchains](08-fusion-toolchains.md) separates library, engine and compiler roles. [TileRT](09-tilert.md) illustrates a different persistent-execution system. The [resource map](../../../research/Fusion%20and%20cross-layer%20execution%20-%20Resource%20map.md) retains the unresolved identity of the proprietary example.
