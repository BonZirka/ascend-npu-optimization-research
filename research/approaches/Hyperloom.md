# Hyperloom approach review

**Template:** [[templates/Approach Review]]. **Review date:** 2026-11-25. **Source version:** `AMD-AGI/Hyperloom@40b68c4b6f5becd51919855d9e9b283fa07f4602`. **Review scope:** README, runtime-loop and component documentation, session/knowledge contracts, selected phase/router source, and one linked upstream PR; no execution or audit of the kernel backends' internals.

Hyperloom organizes optimization of an inference workload across serving configuration, framework source and GPU kernels. Its distinctive relevance is the controlled investigation around the agents: measured baselines, executable actions, integration checks and retained experience.

Detailed follow-up: [[research/approaches/KernelForge]] audits the bundled kernel subsystem at the same source revision, with [[research/approaches/KernelForge - Interface inventory|CLI, schema and source indexes]]. The narrower inspection limits of this original outer-runtime review remain as stated above.

## 1. Problem and scope

The direct user supplies an inference workload and wants better serving performance within its requirements. The implementation targets AMD GPUs and serving frameworks including vLLM and SGLang. Its scope includes configuration and host/framework behavior as well as kernels; it is not limited to rewriting a compiler IR. [Overview][readme]

A successful session can yield a configuration, a source patch, a kernel integration or a combination. The performance objective concerns the workload after integration. A finding about an Ascend compiler transformation would be a narrower outcome requiring its own evidence.

## 2. Inputs and outputs

| Boundary | Inputs | Outputs |
| --- | --- | --- |
| Session | Model/workload, serving backend, hardware, objective, evaluation settings and budget. | A measured accepted stack, report and reusable session information. |
| Profiling | Workload execution traces and associated environment/measurement context. | Bottleneck breakdowns and analysis reports. |
| Candidate action | Configuration variants, a proposed source patch or a kernel-backend request. | Execution outcome, checks, measurements and acceptance/rejection evidence. |
| Persisted record | Mission, attempts, state, artifacts and decision history. | Machine-readable session breakdown and retained recipes/lessons. |

The output contract records the baseline and final outcome together with timeline and attempt information. A final throughput number without that context is not the full result. [Session schema][sessions]

## 3. Representation and permitted changes

The agent-facing object is an optimization mission and its current state, rather than one mandatory kernel IR. Configuration proposals explore server arguments or environment settings. Specialists can author framework patches; selected kernel backends develop lower-level changes.

The coordinator admits structured actions and controls their execution. Critic decisions and policy checks affect which proposed changes proceed. This is distinct from granting an agent unrestricted control over an installed serving environment. [Intent routing][router]

Hyperloom drives existing frameworks and toolchains. The reviewed workflow does not require an outer loop that evolves a new compiler language. The kernel backend determines the actual kernel-editing representation.

## 4. Responsibilities

| Actor | Responsibility |
| --- | --- |
| Orchestration LLM | Propose next investigation actions using the supplied mission, state and tool-accessible evidence. |
| Critic and specialists | Review proposals; investigate or author patches within assigned tasks. |
| Python coordinator | Enforce phase transitions, admission, resource ownership, action execution and persisted outcomes. |
| Profiling/benchmark tools | Produce measurements and workload analysis under the session protocol. |
| Kernel backend | Perform the selected kernel-optimization task and return results for integration. |
| Operator/human reviewers | Supply the environment and workload requirements, choose operating scope, and review resulting changes where required. |

**Important distinction:** kernel requests are routed through programmatic handlers; that does not mean the downstream optimization backend contains no agents. The default GEAK route owns a whole kernel-phase investigation, while the explicit Forge route has a different execution ladder. A component named `kernel_agent` is not sufficient evidence of an independent LLM role. [Kernel execution path][kernel]

## 5. Workflow and concrete example

The documented phase progression is Prelude → Enablement when needed → Framework optimization → Kernel optimization → Cycle end → Close. A later cycle can revisit the framework layer when budget and useful work remain. Phase transitions settle running work and preserve a reason for continuing or stopping. [Phase implementation][machine]

The session establishes a baseline, profiles the workload, considers changes, executes checks and measurements, and integrates successful outcomes. Kernel results are re-measured in the surrounding workload. Close produces final artifacts. [Runtime contract][loop]

**Inspected example:** SGLang PR #45295 changes detection and memory handling for models mixing sliding-window and full attention. The PR attributes discovery to Hyperloom and explicitly records human review, writing and testing. It reports Gemma 3 12B throughput increasing from 670 to 766 output tokens/s at 12,288 input / 2,048 output tokens and concurrency 128 on MI325X. Other workloads show smaller or negligible gains, and backend exceptions preserve correctness. This is a framework/memory-capacity result, not an IR peephole optimization. The PR was confirmed merged; its benchmark was not reproduced. [PR motivation, tests and measurements][case]

## 6. Analyses and feedback

TraceLens consumes execution traces and produces hierarchical timing, roofline information and communication analysis. Hyperloom can present that analysis as context for selecting where to investigate. [TraceLens integration][tracelens]

The coordinator reconstructs an agent's state projection and provides read-only access to detailed outcomes, failures and analysis. The source router checks proposed intents before execution. This separates the model's narrative from the controller's authority. [Runtime context][loop] [Intent routing][router]

The session persists `manifest.json`, `state.json`, `storage/coordinator.db` and attempt artifacts. A resumed orchestration turn rebuilds its context from recorded state. This is not evidence of unattended recovery: the detailed contract requires an explicit operator `--resume-from` decision after a stopped session. [Persistence and resume][loop]

Knowledge storage retains configurations and lessons with workload/environment identity. Local and remote recipe modes have different persistence and replay behavior. Past results are useful priors whose compatibility must be checked, rather than universal optimization rules. [Knowledge contract][knowledge]

## 7. Correctness and performance assessment

A proposed gain or backend result is not the final acceptance measurement. The documented integration path evaluates the resulting workload; acceptance depends on the configured objective and applicable correctness/accuracy requirements. Enablement has a different purpose: making a failing workload runnable with acceptable accuracy. [Integration rules][loop]

These are empirical workload checks, not proofs that an arbitrary source patch preserves all behavior. The concrete PR's passkey tests and backend exclusions illustrate why throughput alone is insufficient. Its numerical results apply to specified models, configurations and hardware.

Session artifacts retain evaluation outcomes and their baseline/final context. The record should be read with its schema version and workload identity. [Session schema][sessions]

## 8. Evidence and limitations

The pinned documentation and selected source establish the intended phase/action architecture. The README lists reported upstream contributions; this review confirmed one linked PR and examined its stated test conditions. It does not establish an aggregate success rate, causal benefit of multiple agents or savings in human effort. [Project reports][readme]

Kernel-backend behavior is configuration-dependent. A diagram that presents every backend or specialist as simultaneously active would misdescribe the documented execution path. [Backend dispatch][kernel]

The general overview uses broader branding and component descriptions than the detailed runtime contract. For an architectural discussion, the pinned phase, handler and output contracts are the firmer basis. Successful AMD serving optimizations do not establish Ascend compiler integration or ranking accuracy.

## 9. Relevance to AscendNPU-IR

**Candidate adaptations:** explicit investigation state, structured executable actions, controlled experiment scheduling and reusable lessons tied to their conditions.

A bounded study could compare our direct sequential search with a controller that uses recorded failures and engineer rejections to choose the next boundary or candidate. Measure useful findings, repeated dead ends, review burden and resource use. A second study could compare full conversation replay with a reconstructed evidence-based state projection.

Adapting the complete serving optimizer would add model serving, deployment and framework integration to our scope. We can investigate individual orchestration mechanisms while retaining reproducible compiler findings as our output. Related: [[questions/H03 - What is new in our approach]], [[questions/Q09 - Agent prompt construction and information delivery]] and [[directions/D06 - Suppressing engineer-rejected optimization candidates]].

## 10. Open questions

- Which controller actions are useful for our smaller compiler investigation?
- What workload, compiler and hardware identity makes an old lesson reusable?
- How do rejection records avoid both repeated failures and over-broad suppression?
- Which decision needs an LLM, and which should be a deterministic procedure?
- What evidence separates benefits of orchestration, profiling, backend quality and accumulated knowledge?
- Can checkpoint and remote-execution contracts be adapted independently of the AMD serving stack?

## 11. Material for internal discussion

**Distinction to explain:** end-to-end workload optimization governed by a controller, with configuration, framework and kernel actions.

**Concrete material:** the documented phase order; one action's path from proposal to measured integration; PR #45295 as an example of a useful improvement outside kernel rewriting. The architecture images are starting references and should be checked against the pinned execution contract.

**Supported discussion:** investigation control and retained experience as research options. **Withhold:** claims that all components are LLM agents, that more agents cause the reported gains, or that Hyperloom already supplies our Ascend/compiler adapters.

## 12. Sources

Repository sources use commit `40b68c4b6f5becd51919855d9e9b283fa07f4602`; the PR is a separate upstream artifact. Other reviews: [[research/approaches/CAKE]] and [[research/approaches/TileFoundry]].

[readme]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/README.md
[sessions]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/docs/reference/session-breakdown.md
[router]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/hyperloom/orchestrator/loop/intent_router.py
[kernel]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/docs/reference/kernel-execution-path.md
[machine]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/hyperloom/orchestrator/phases/machine.py
[loop]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/docs/conceptual/optimization-loop.md
[case]: https://github.com/sgl-project/sglang/pull/45295
[tracelens]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/docs/components/tracelens.md
[knowledge]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/docs/knowledge-plane-phase1.md
