# Megakernel boundaries

The paper *One Megakernel is Not Enough* asks which boundaries should remain in streaming inference. It gives a useful counterexample to treating maximum fusion as a universal objective.

## 1. Define the output that must arrive first

For speech generation, time to the first audio output matters before the full response is finished. A plan that minimizes total work is not automatically the plan that publishes that first useful output earliest.

The paper considers supported execution layouts for its models. These are implementations to choose among, not arbitrary fused kernels synthesized from scratch.

![Original megakernel Figure 1 execution layouts](../assets/megakernel-figure1.png)

*Original Figure 1, PDF p.1. Representative NH-TTS layouts from the paper's design space.*

## 2. Follow the phases in the concrete NH-TTS example

![Original three-megakernel phase and CTA diagram](../assets/megakernel-figure3.png)

*Original Figure 3, PDF p.3. The 88/44 CTA split belongs to this NH-TTS batch-32 case.*

The diagram separates a prefill megakernel that runs once from two recurring stages that run M times. Stage 0 uses 88 CTAs; stage 1 uses 44. A CTA is a cooperative thread block and part of the launch/resource allocation.

Preserving the boundary lets the phases have different resource budgets. A monolithic launch has different resource-lifetime and scheduling constraints. This is a more specific explanation than “splitting adds parallelism”: the useful boundary depends on the phase and its publication dependencies.

## 3. Estimate choices from reusable measurements

The planner consumes conventional-graph profiles, standalone service measurements and supported implementation/resource contracts. It constructs region/tile and event models to rank compositions and applicable sharing policies for first publication.

```text
Baseline/component measurements
    + supported region and resource contracts
    → estimate candidate first-publication behavior
    → rank supported compositions
    → validate the selected implementation.
```

The intended economy is avoiding an end-to-end run of every candidate during selection. This is not hardware-free search: baseline and component measurements are inputs. It is also not an exact predictor of every p95 behavior. [Paper §§III–IV](https://arxiv.org/abs/2610.35336v1)

## 4. Read the result with its objective attached

![Original NH-TTS result comparison](../assets/megakernel-figure2.png)

*Original Figure 2, PDF p.1.*

For NH-TTS, batch 32 on H100 NVL, the three-megakernel design reports 21.4% lower mean batch-p95 time to first audio than the evaluated monolith. The planner selects the measured best supported design in all thirteen evaluated model/batch cases. Those are bounded results over the evaluated implementation set, not a statement that every model needs three kernels. [Paper, evaluation](https://arxiv.org/abs/2610.35336v1)

## 5. Relate this back to the other chapters

Like FlowCompile, this work reuses component evidence to rank combinations. The measured components and composed model are different. Like TileRT, it concerns persistent/tiled device execution, but its objective includes deciding where boundaries remain useful.

The authors list NVIDIA affiliations. That does not identify every unnamed “NVIDIA megakernel” reference in another presentation as this exact work. The original proprietary example's identity remains unconfirmed.

Further reading: [local review](../../../papers/Megakernel%20Boundaries.md), [original paper](https://arxiv.org/abs/2610.35336v1).
