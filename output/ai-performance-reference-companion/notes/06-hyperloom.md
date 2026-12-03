# Hyperloom: a serving-stack investigation

**Open when the main discussion mentions:** AMD Hyperloom, optimization across configuration/framework/kernel layers, or the relationship to GEAK and KernelForge.

## Open first

[Pinned runtime contract](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/docs/conceptual/optimization-loop.md) · [Kernel execution routes](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/docs/reference/kernel-execution-path.md) · [Detailed review](../../../research/approaches/Hyperloom.md)

**Snapshot:** `AMD-AGI/Hyperloom@40b68c4b6f5becd51919855d9e9b283fa07f4602`. Static inspection of selected source/contracts; no session was run.

## Example to examine: the original route diagram

![Original Hyperloom documentation diagram showing a control plane, GEAK handoff and returned artifacts](../assets/hyperloom-route.png)

*Source: `docs/images/Hyperloom_optimization_loop.png` at the pinned revision. This documentation image illustrates the GEAK route. Its labels are not a universal executable phase map for every configured backend.*

Read across the handoff boundary rather than treating every box as an independent agent:

1. The outer investigation has a workload, baseline, objective and budget.
2. It can change serving configuration or framework code as well as request kernel work.
3. A selected kernel backend receives context and returns artifacts/evidence for integration.
4. A kernel improvement must be re-evaluated in the surrounding workload. A backend's local speedup is not the final deployment result.

For exact execution, follow the pinned contracts/source. The reviewed progression is Prelude, optional Enablement, Framework optimization, Kernel optimization, Cycle end and Close. Backend selection changes the kernel route. GEAK is not another name for KernelForge. [Sources: runtime contract and kernel routes above](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/docs/reference/kernel-execution-path.md).

## Inputs, outputs and control

| Question | Concrete boundary |
| --- | --- |
| Input | Model/workload, serving backend, hardware, objective, evaluation settings and budget. |
| Search object | Server settings, framework source and selected kernel implementations. |
| Model roles | Propose investigation actions; specialists investigate or author changes. |
| Coordinator | Admit structured actions, own execution/resources, settle phases and persist outcomes. |
| Output | Measured accepted stack, report and session information, with baseline/final context and attempt history. |

The session retains `manifest.json`, `state.json`, `storage/coordinator.db` and attempt artifacts. The documented stopped-session resume requires an operator `--resume-from` choice; persistence alone is not evidence of unattended recovery. [Source: runtime contract](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/docs/conceptual/optimization-loop.md).

## A concrete result to open separately

[SGLang PR #45295](https://github.com/sgl-project/sglang/pull/45295) changes detection/memory handling for models mixing sliding-window and full attention. It attributes discovery to Hyperloom and records human review, writing and testing. This is a framework/memory-capacity example, not an IR peephole rewrite. Inspect its model, context, concurrency, hardware and test conditions before discussing its throughput result.

## Evidence and limits

The source establishes orchestration contracts and inspected integration paths, not an aggregate success rate or the causal benefit of multiple agents. Optional TraceLens analysis can supply workload timing/roofline/communication context; not every attempt necessarily collects every counter. Successful AMD serving results do not establish an Ascend compiler adapter.

## Discussion prompts

- Is the proposed improvement in a configuration, framework, kernel or several of them?
- Which component owns the acceptance measurement?
- What is persisted, and what must be rechecked after changing the environment?
- Does the diagram show the configured route we are discussing, or only one documented example?

**Next useful comparison:** [KernelForge](07-kernelforge.md) traces the narrower kernel campaign and its canonical acceptance gate.
