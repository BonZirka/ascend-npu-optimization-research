# Agent JIT: plans and scheduling

**Open when the main discussion mentions:** task-time compilation, planner/scheduler caches, reducing model round trips or hedged tool execution.

## Open first

[Original paper, Figure 2 on PDF p.2](https://arxiv.org/pdf/2605.21470v2#page=2) · [Local paper](../../../attachments/papers/Agent-JIT-Compilation-2605.21470v2.pdf#page=2) · [Pinned implementation overview](https://github.com/agent-jit-compilation/agent-jit-compilation/blob/ad6df6b8d19573efa4a1155951c6a838f6b1b4d7/README.md) · [Existing review](../../../papers/Agent%20JIT%20Compilation.md)

**Work:** Winston et al., *Agent JIT Compilation for Latency-Optimizing Web Agent Planning and Scheduling* (2026), §3 and Figures 1–2. A separate Stanford project from the heterogeneous-agent MLIR proposal.

## Example to examine

![Original Agent JIT Figure 2 showing planner, scheduler, two caches, execution and trace feedback](../assets/agent-jit-figure2.png)

*Source: the authors' Figure 2, cropped from PDF p.2.*

Read the two halves separately:

1. **Planner:** the incoming task becomes several code plans over reusable tools. A verifier screens plans; an estimator ranks them.
2. **Scheduler:** compare serial, parallel and hedged strategies under resource constraints, using sampled latency distributions.
3. **Executor:** run the selected combination and retain traces that inform later decisions.

The caches are different: the planner cache holds reusable action code; the scheduler cache holds latency distributions associated with page-schema elements. Neither is simply a cache of completed schedules. [Source: §3](https://arxiv.org/abs/2605.21470v2).

## Inputs, outputs and control

| Boundary | Input | Output |
| --- | --- | --- |
| Planning | Natural-language task, reusable tool implementations and contracts. | Checked/ranked code plans. |
| Scheduling | Plan, latency distributions and resource constraint. | A selected execution strategy. |
| Execution | Selected plan/strategy, tools and browser state. | Task output and execution traces. |

Tools declare schemas and pre/postconditions, with optional runtime predicates. Those declarations constrain valid composition; they do not prove arbitrary tools correct. Duplicate side-effecting actions need particular care under parallel or hedged execution.

## Evidence and limits

The authors report a **10.4× planner speedup versus Browser-Use** and a separate **2.4× scheduler speedup versus OpenAI CUA** across their five web applications. These are different comparisons, not multiplicative factors or a general promise for any agent. Retain the benchmark/method conditions in Table 1 and §§4–5. No run was reproduced in this review.

The reusable browser tools and their contracts are central to the result. Plan generation, profile collection, speculation and cache invalidation all have costs.

## Discussion prompts

- Which tool sequences can execute without asking the model to decide after every step?
- What justifies serial, parallel or hedged execution for this particular task?
- Which cache is useful when the code stays the same but the latency distribution changes?
- Would a build/check/measure workflow have the same concurrency assumptions as browser actions?

**Next useful comparison:** [AgentPRO](04-agentpro.md) considers newly generated code and observations during execution. [KernelForge](07-kernelforge.md) is an agent optimizing a kernel, rather than a compiler optimizing the agent's plan.
