# Stanford / Gimlet: agent graphs and MLIR

**Open when the main discussion mentions:** representing an agent workflow as a program, heterogeneous placement or an MLIR graph of agent tasks.

## Open first

[Original paper, Figure 7 on PDF p.16](https://arxiv.org/pdf/2507.19635v1#page=16) · [Local paper](../../../attachments/papers/Agentic-Heterogeneous-Systems-2507.19635v1.pdf#page=16) · [Existing review](../../../papers/Agentic%20Heterogeneous%20Systems.md)

**Work:** Asgar, Nguyen and Katti, *Efficient and Scalable Agentic AI with Heterogeneous Systems* (2025), §§4–5. This is the Stanford/Gimlet reference identified in our review; the exact identity of the unnamed item in the proprietary deck remains unconfirmed.

## Example to examine

![Original Figure 7: orchestration, agent-level representation and decomposed model execution](../assets/workflow-ir-figure7.png)

*Source: the authors' Figure 7, cropped from PDF p.16. The image preserves the original representation rather than substituting a new pipeline.*

Read the figure from panel (a), through (b), to (c):

1. The high-level program names an agent, tools and memory. That interface hides most execution decisions.
2. The agent-level representation exposes model calls, tool invocations and state dependencies. These are workflow operations, rather than tensor arithmetic inside one model.
3. The decomposed representation exposes expert routing, prefill/decode and collectives. A scheduler can now reason about different resource requirements below the original `llm.call`.

The vertical relationship is a change of abstraction. It does not imply that prefill and decode can run independently or that every tool can execute concurrently.

## Inputs, outputs and control

| Question | What this work describes |
| --- | --- |
| Input | An agent workload with model, tool, memory and control-flow operations, plus resource/cost information. |
| Representation | Successively more detailed graph/MLIR-like views. |
| Decisions | Decomposition and heterogeneous placement of the exposed work. |
| Intended output | A deployment/execution arrangement across resources. Figure 7 itself is an architectural illustration, not an exported runnable artifact. |

Encoding a task as an operation gives a compiler an interface to work with. It does not supply the task's effects, dependency rules or trustworthy cost model automatically. Those contracts are part of the design problem. [Source: §§4–5](https://arxiv.org/abs/2507.19635v1).

## Evidence and limits

The paper calls its evaluation preliminary. Section 5 combines empirical inputs with theoretical roofline modeling, and comprehensive validation was still underway. Do not describe the figure as a released, general-purpose agent dialect or an already validated production compiler.

For another concrete MLIR-oriented artifact, the vault contains a separate [LLVM Colombia workshop example](../../../research/Agentic%20MLIR%20-%20LLVM%20Colombia.md). It is not Stanford work and should retain its own implementation/evaluation qualifications.

## Discussion prompts

- What new placement decision becomes possible when a model invocation is decomposed?
- Which dependencies are explicit, and which would still need effect/state contracts?
- Are we discussing an agent workflow, the model's tensor graph or the runtime scheduling both? Which graph does the current example actually represent?

**Next useful comparison:** [FlowCompile](02-flowcompile.md) compiles configuration choices; [Agent JIT](03-agent-jit.md) compiles an incoming task into an executable plan.
