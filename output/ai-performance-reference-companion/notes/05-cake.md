# CAKE: schedules, feedback and compiler evolution

**Open when the main discussion mentions:** an agent-facing IR, compiler-agent co-design, structured feedback or an evolving compiler environment.

## Open first

[Original paper, Figure 1 on PDF p.2](https://arxiv.org/pdf/2608.12629v1#page=2) · [Schedule example on PDF p.4](https://arxiv.org/pdf/2608.12629v1#page=4) · [Local paper](../../../attachments/papers/CAKE-2608.12629v1.pdf) · [Detailed review](../../../research/approaches/CAKE.md)

**Work:** Ye et al., *CAKE: Compiler-Agent Co-Design for Frontier Kernel Evolution* (2026), version 1. The independently named `cake-ir` GitHub project is not the implementation identified by this paper.

## Example to examine: two loops

![Original CAKE Figure 1 separating kernel evolution from compiler-harness evolution](../assets/cake-figure1.png)

*Source: the authors' Figure 1, cropped from PDF p.2.*

Trace the blue/kernel side before the red/compiler side:

1. The agent authors schedules in a representation exposing physical decisions.
2. The evaluation harness returns construction/static findings, supported performance estimates and execution evidence.
3. Repeated capability gaps can motivate changes to **CAKE's own** primitives, lowering, analyses or calibration. Those changes have corpus tests and human merge gates.

“The compiler evolves” therefore does not mean rewriting NVIDIA's compiler, or automatically admitting an arbitrary new operation during every kernel attempt. The outer maintenance loop changes the agent's CAKE compiler environment. [Source: §§3–4 and Appendix A](https://arxiv.org/abs/2608.12629v1).

## Example to examine: what the agent edits

![Original CAKE Figure 3 with resources, roles, pipeline stages and an explicit producer-consumer handoff](../assets/cake-figure3.png)

*Source: the authors' Figure 3, cropped from PDF p.4. A schedule fragment, not a complete runnable benchmark.*

Look for named shared/tensor storage, warp roles, pipeline depth and the barrier connecting producer and consumer. Lowering derives mechanical details such as descriptor encoding and barrier phases. The exposed representation makes useful decisions visible while keeping some hardware bookkeeping in the compiler.

## Inputs, outputs and control

| Boundary | Input | Output/control |
| --- | --- | --- |
| Kernel search | Specification/reference, shapes, dtypes, numerical contract, hardware and budget. | Candidate physical schedules and their history. |
| Compiler interface | Typed schedule and target. | Localized diagnostics, supported estimates/hints and generated CUDA/PTX. |
| Evaluation | Executable candidate and fixed external task contract. | Output checks and timing/profiling evidence. |
| Compiler maintenance | Recurring capability gaps and corpus/runtime evidence. | Reviewed changes to CAKE's environment. |

The inner-loop agent does not choose the correctness oracle or relax the benchmark contract. A one-shape win and a dispatched kernel family need different validation. [Source: §§4 and 6](https://arxiv.org/abs/2608.12629v1).

## Evidence and limits

Table 2 compares three clean-start runs per representation on one Flash-KMeans `assign` shape, B200, with the same model/scaffold and an 80-million-token budget. Median best speedup versus tuned FlashML is **1.144× for CAKE IR** and **0.928× for direct CUDA/PTX**. Median active evolution time is **1.89 versus 3.73 hours**.

These are authors' results for that experiment. They do not isolate the benefit of every analysis, prove an NPU transfer or measure compiler-engineer time saved. Static checks cover supported invariants; runtime tests remain necessary. This review did not inspect/execute the complete compiler and harness.

## Discussion prompts

- Which schedule choices are visible here that would be hidden in a higher-level kernel DSL?
- Which feedback rejects a candidate, which ranks it and which is merely advisory?
- What specifically changes in the compiler-maintenance loop?
- If Ascend already has the necessary IR, can selected facts/diagnostics be exposed without inventing a new language? That is a design question, not an established transfer result.

**Next useful comparison:** [Hyperloom](06-hyperloom.md) controls a serving-stack investigation; [KernelForge](07-kernelforge.md) controls campaigns over existing implementation toolchains.
