# FlowCompile: search a configuration frontier

**Open when the main discussion mentions:** “MIT FlowCompile,” model selection, reasoning budgets or compiling a workflow before deployment.

## Open first

[Original paper, Figure 1 on PDF p.4](https://arxiv.org/pdf/2605.13647v1#page=4) · [Local paper](../../../attachments/papers/FlowCompile-2605.13647v1.pdf#page=4) · [Pinned implementation overview](https://github.com/UMass-Embodied-AGI/FlowCompile/blob/f20680447b71f98ffd0a9f4fb9c1035c6bffaeaa/README.md) · [Existing review](../../../papers/FlowCompile.md)

**Work:** Li et al., *FlowCompile: An Optimizing Compiler for Structured LLM Workflows* (2026), Figure 1 and §§3–4. Joint UMass Amherst, MIT and MIT-IBM Watson AI Lab work.

## Example to examine

![Original FlowCompile Figure 1: design space, component profiling, compositional estimates and frontier search](../assets/flowcompile-figure1.png)

*Source: the authors' Figure 1, cropped from PDF p.4.*

Follow the upper diagram first: a workflow structure and a set of model/budget choices become several deployment configurations. Then inspect the lower row:

1. **Profile components.** Reference traces and judge-filtered examples support accuracy/latency profiles for sub-agent choices.
2. **Compose estimates.** A graph-aware proxy estimates workflow behavior from those profiles. The dependency structure affects composition.
3. **Search the trade-off.** Keep configurations offering different accuracy/latency operating points, rather than claiming one universal winner.

The deployment decision can then reuse the compiled frontier. It need not rerun the complete configuration search for every request. [Source: §§3.2–3.4](https://arxiv.org/abs/2605.13647v1).

## Inputs, outputs and control

| Question | Concrete boundary |
| --- | --- |
| Input | Structured workflow, validation/problem data, candidate models, reasoning budgets and optional stages. |
| Search object | Assignment/configuration of the existing sub-agents and supported structural choices. |
| Search guidance | Empirical component profiles and an approximate composition model. |
| Output | A reusable set of configurations across an accuracy–latency frontier; the documented artifact format is `flowcompile.compiled.v2`. |
| Deployment | Choose a suitable compiled configuration for the operating preference. |

“Compilation” here means preparing reusable workflow configurations. It does not mean lowering the entire agent into GPU instructions.

## Evidence and limits

The paper evaluates four benchmarks with Qwen3 configurations on one H100 using vLLM. Its main execution model runs LLM calls sequentially. Branches in a workflow drawing do not independently establish concurrent GPU execution. [Source: §4](https://arxiv.org/abs/2605.13647v1).

Changing models or reasoning budgets can change the answer. The quality axis therefore belongs in every comparison. The proxy's ranking must be checked empirically, and profile collection is a real cost to amortize. The review did not reproduce these experiments.

## Discussion prompts

- Which expense is paid during compilation, and which expense remains at deployment?
- When do profiles become invalid after a model, prompt, input distribution or hardware change?
- If we borrowed this idea for an optimization harness, which component costs would actually compose? That transfer is an experiment, not a demonstrated result of this paper.

**Next useful comparison:** [Agent JIT](03-agent-jit.md) uses task-specific plans and scheduling; [megakernel boundary selection](10-megakernel-boundaries.md) also ranks global candidates using component evidence, in a different domain.
