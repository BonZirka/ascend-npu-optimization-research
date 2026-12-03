# Workflow optimization explained

Reading notes corresponding to the presentation.

## 1. Workflow optimization explained

A workflow is the sequence of actions used to complete a task. In an AI application it can contain model calls, tool/API calls and ordinary software. Workflow optimization changes the organization of those activities or the resources assigned to them while evaluating whether the task still succeeds. This explanation uses food-price comparison, company research, a music-library task and an illustrative invoice service. The examples distinguish research benchmarks, a production engineering account and our own illustrations. No reported benchmark was reproduced.

## 2. A workflow is the route from request to result

Consider a request to compare food prices. The application must interpret the request, retrieve data, compare the offers and return an answer. Only some of that work needs a language model. A tool call runs an existing capability such as reading a menu or querying a database. Ordinary code can calculate a minimum or validate a field. All of those operations, together with their dependencies, form the workflow. A model decision is one step in that process. Changing where model decisions happen can improve the overall process even when the underlying model stays the same. This diagram is an explanatory example, not a trace from a measured run.

Sources:

- https://arxiv.org/abs/2605.21470v2
- https://arxiv.org/abs/2611.00628v1

## 3. Food comparison: fewer model round trips

The request is to find the cheapest fries among five restaurants. A stepwise browser agent can ask the model what to do after each observation. That produces repeated model/tool transitions. If known tools return comparable structured offers, the model can instead generate a program that retrieves the offers and computes the minimum. A model call is not inherently required between every retrieval and comparison. The upper row sketches a repeated decision loop and shows only part of it; it is not an exact count of calls in the paper. The lower row shows the program-based alternative. The task occurs in the Agent JIT benchmark, using a simulated food-delivery website. Our diagram is a teaching schematic, not a reproduced trace.

Sources:

- https://arxiv.org/html/2605.21470v2#S1
- https://arxiv.org/html/2605.21470v2#A4

## 4. A program can use data the model has not seen

A model can write a loop without knowing the values that the loop will later receive. In this illustrative program it knows that read_offer takes a restaurant and returns an offer with a comparable price. The executor retrieves the actual data, stores it and computes the minimum. That removes the need to show every intermediate value to the model merely so it can request the next predictable step. This requires suitable tool interfaces and handling for missing offers or errors. If menu interpretation or an exceptional decision genuinely needs the model, that call can remain in the generated program. The pseudocode is a teaching example and does not claim to be the paper's exact API.

Sources:

- https://arxiv.org/abs/2605.21470v2

## 5. Research: overlap independent investigations

Anthropic describes a deployed Research system with a lead agent and parallel research agents. A concrete task is identifying board members across companies. One agent could visit all companies sequentially; separate agents can instead research assigned sets concurrently and return findings for synthesis. The sets A, B and C in this diagram are our explanatory grouping, not the authors' exact partition. The benefit comes from overlapping independent work and passing condensed findings back to the lead. Coordination and additional agents cost tokens and resources. Parallel execution can reduce elapsed time while increasing total cost, and tightly dependent tasks offer less opportunity. This is an engineering account of a production system, not an automatic workflow-compiler benchmark.

Sources:

- https://www.anthropic.com/research/multi-agent-research-system

## 6. Music library: reuse information already obtained

The AgentPRO example asks for four most-played R&B songs across saved songs, albums and playlists. During the task, current playlist membership information is already available. Freshly generated code would fetch playlist data again just to recover song IDs. Under the stated completeness, authorization, snapshot and consumer conditions, the optimizer can use the available IDs instead. The song-detail requests and ranking still execute. Figure 2 reports four planned playlist reads becoming zero dispatches with 79 song-detail reads unchanged. That operation-level rewrite does not itself remove the fresh model call. The diagram simplifies the data-reuse mechanism; it is not the whole application. If assumptions fail, the original operation remains available as fallback.

Sources:

- https://arxiv.org/html/2611.00628v1#S2
- https://arxiv.org/html/2611.00628v1#S4.SS4

## 7. Invoices: choose an appropriate executor

This invoice-processing service is an illustrative business example, not a reported deployment of FlowCompile. An expensive design might ask a large model to do every step. A more deliberate design uses a model where unstructured interpretation helps, ordinary arithmetic for exact calculations, a database and comparison code for exact fields, and stronger reasoning or human review for unresolved ambiguity. Some extraction work may also have deterministic implementations; the table is one possible allocation, not a universal recipe. Changing the allocation must preserve required task quality. FlowCompile supplies a narrower research analogy: it searches choices of model, reasoning budget and supported workflow structure. It does not demonstrate automatically replacing arbitrary invoice operations with ordinary software.

Sources:

- https://arxiv.org/abs/2605.13647v1

## 8. FlowCompile: choose configurations before deployment

A structured workflow exposes several sub-agents or model calls. FlowCompile profiles different model and reasoning-budget choices for those components, then composes estimates to search combinations without executing every full workflow. It retains configurations representing useful accuracy/latency trade-offs. Deployment can choose among those prepared configurations. The artifact is therefore a reusable set of choices, rather than one fixed fastest answer to every request. A smaller model or reduced reasoning budget may affect correctness of the answer, so held-out task quality belongs in evaluation. The paper evaluates math, question-answering and coding workflows. The invoice example on the previous slide only makes the allocation idea familiar.

Sources:

- https://arxiv.org/abs/2605.13647v1

## 9. How a workflow optimizer works

A developer can redesign a workflow manually. Workflow-optimization systems attempt to select or apply changes systematically. They need an explicit account of steps, dependencies and tool behavior, plus observations about cost and task quality. The output may be executable code, an execution plan, placement decisions or a selected configuration. Rules, cost models and agents are different possible implementation mechanisms. MLIR is one way to represent operations and dependencies in the Stanford/Gimlet proposal; it does not by itself supply accurate effects or cost contracts. The diagram is an organizing explanation spanning several approaches, not one unified implementation already released by these papers. The Stanford/Gimlet system is a proposal with preliminary evaluation.

Sources:

- https://arxiv.org/abs/2507.19635v1
- https://arxiv.org/abs/2605.21470v2
- https://arxiv.org/abs/2605.13647v1
- https://arxiv.org/abs/2611.00628v1

## 10. Four research approaches, different decisions

The shared word optimization hides different outputs. Stanford/Gimlet exposes agent tasks and lower-level work for heterogeneous placement. FlowCompile prepares a reusable set of model/budget/workflow configurations. Agent JIT turns an incoming task into checked executable tool plans and an execution strategy. AgentPRO transforms generation regions and eligible operations as plan, current-state or historical information is available. These approaches can be complementary, but they are not one interchangeable compiler or a maturity ranking. The table preserves important evidence limits: a preliminary architecture, a quality/performance trade-off, a tool-contract-based planner and a bounded guarded prototype.

Sources:

- https://arxiv.org/abs/2507.19635v1
- https://arxiv.org/abs/2605.13647v1
- https://arxiv.org/abs/2605.21470v2
- https://arxiv.org/abs/2611.00628v1

## 11. The improvement must survive the whole task

A workflow change should be judged against the complete task. Parallel search can reduce elapsed time while increasing total requests or model tokens. Combining model-generation duties can reduce repeated context but make a larger request harder, increasing repair cost. Reusing a record saves a read only while its validity assumptions hold. Selecting a cheaper model can change answer quality. For each candidate workflow, measure task success or quality together with end-to-end time and total resource cost, including failed attempts, recovery and any preparation cost that must be amortized. The table lists potential effects to evaluate, not universal wins or measured results of this deck.

Sources:

- https://arxiv.org/abs/2605.21470v2
- https://arxiv.org/abs/2611.00628v1
- https://arxiv.org/abs/2605.13647v1
- https://www.anthropic.com/research/multi-agent-research-system

## 12. The connection to our compiler investigation

There are two separate optimization objects in our project context. Improving a candidate IR/kernel concerns the performance of generated code. Improving the investigation workflow concerns the resources needed to search and evaluate candidates. For example, once the next build/check/measurement sequence is determined, the framework could run eligible deterministic stages without a fresh model decision between each one. Failures return diagnostics; measurements run only when the configured checks make them eligible. An agent can still decide what IR edit to try next. This slide is an illustrative design connection, not a claim that a new feature is implemented or that a particular validation/metric policy has been settled. Any saving must be tested with the quality of findings and total investigation cost.

## 13. Sources and deeper reading

The deck simplifies the examples for learning. Agent JIT and AgentPRO supply benchmark tasks in simulated application environments. Anthropic supplies a production engineering account. FlowCompile supplies model/budget configuration search over evaluated benchmark workflows. The Stanford/Gimlet paper supplies the heterogeneous graph/MLIR proposal with preliminary evaluation. Invoice allocation and the Ascend investigation sequence are explicitly our illustrations. Open the reference companion in the repository for original figures, pinned implementation reviews and additional questions. No cited benchmark was reproduced.

Sources:

- https://arxiv.org/abs/2605.21470v2
- https://arxiv.org/abs/2611.00628v1
- https://www.anthropic.com/research/multi-agent-research-system
- https://arxiv.org/abs/2605.13647v1
- https://arxiv.org/abs/2507.19635v1
