# AgentPRO: optimize as evidence arrives

**Open when the main discussion mentions:** adaptive workflow optimization, generation fusion, reusing observations or profile-guided workflow changes.

## Open first

[Original paper, Figure 2 on PDF p.4](https://arxiv.org/pdf/2611.00628v1#page=4) · [Implementation-status Table 3 on PDF p.11](https://arxiv.org/pdf/2611.00628v1#page=11) · [Local paper](../../../attachments/papers/AgentPRO-2611.00628v1.pdf) · [Existing review](../../../papers/AgentPRO.md)

**Work:** Ren and Wang, *AgentPRO: Coordinating Compiler Optimizations for LLM Agent Workflows* (2026), Figures 2/4, §4.4 and Table 3.

## Example to examine

![Original AgentPRO Figure 2: generation-region grouping and a guarded playlist-read replacement](../assets/agentpro-figure2.png)

*Source: the authors' Figure 2, cropped from PDF p.4.*

The top and bottom halves change different things:

1. **Region grouping:** several compatible duties share a generation region. This changes model-generation boundaries.
2. **Operation rewrite:** freshly generated code would fetch playlist data to extract IDs. Current membership information can replace that restricted read under the stated guard.
3. **Preserved work:** ID processing and the 79 song-detail reads remain. The observation does not justify deleting the rest of the task.

The figure records four planned playlist reads becoming zero dispatches, while a fresh S6 model call remains. It explicitly does **not** claim a generated-token or model-call saving from this operation rewrite alone.

## Inputs, outputs and control

| Entry point | Evidence available | Possible change |
| --- | --- | --- |
| JIT | Initial plan and tool contracts. | Guarded grouping of pending generation work. |
| Adaptive checks | Fresh generated code and current observations. | Eligible operation reuse or boundary changes. |
| PGO | Prior execution traces, rechecked against current conditions. | Reuse useful choices from earlier runs. |

The prototype uses a hierarchical workflow representation, restricted AST/backend checks, guarded rewrites and fallbacks. An unchanged authorization/snapshot and appropriate downstream consumers are substantive conditions, not formatting details. [Source: §4](https://arxiv.org/abs/2611.00628v1).

## A second diagram to open

![Original AgentPRO Figure 4: shared infrastructure, execution ledger and proposed extensions](../assets/agentpro-figure4.png)

*Source: the authors' Figure 4, cropped from PDF p.6. The bottom box labels proposed extensions explicitly.*

Use this diagram to separate information timing from implementation scope. A shared pass library does not imply arbitrary safe recompilation at every point in an agent run.

## Evidence and limits

Section 4.4 and Table 3 state that the general safe-point adaptive recompilation design is not implemented by the prototype. Its guarded transformations are narrower than a general effect-aware optimizer.

The broader evaluation selects 115 tasks from successful historical AppWorld baselines and reports 110 completions. Its aggregate token/component-time results and the one-task operation example are different evidence. Failed attempts, recovery and profile collection matter when comparing total cost. No experiment was reproduced here.

## Discussion prompts

- What new fact becomes available between plan creation and tool dispatch?
- Which guard permits the replacement, and what triggers fallback?
- Did an edit remove a model call, a tool call or only repeated context? Which metric should reflect that change?
- Which part of the architecture is implemented, and which is a proposed extension?

**Next useful comparison:** [CAKE](05-cake.md) uses an agent to optimize implementation schedules. The optimization object changes at that boundary.
