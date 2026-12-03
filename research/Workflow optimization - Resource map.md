# Workflow optimization - Resource map

**Review date:** 2026-12-03. **Purpose:** source material for the upcoming internal presentation. These resources broaden the context; they do not change the framework's selected implementation scope. Paper versions, PDFs and inspection limits are recorded in the linked notes. No experiment was reproduced.

## What is being compiled?

An agent workflow is a program of model calls, tools, state and control flow. Optimizing it can change how much reasoning happens, when deterministic work executes, and where components run. Compiling the tensors inside a model is a different optimization level.

```mermaid
flowchart TB
    W[Agent workflow: model calls, tools, state and control flow]
    W --> C[Workflow configuration and plan optimization]
    W --> H[Placement across heterogeneous resources]
    C --> R[Executable harness and runtime]
    H --> R
    R --> M[Model execution: operator graphs and device kernels]
    R --> T[Tool execution: builds, tests, retrieval and other services]
```

This is our organizing diagram, not a reproduction of one paper's implementation.

## Identified resources and boundaries

| Resource | Optimization object and mechanism | When | What we can use it to explain |
| --- | --- | --- | --- |
| [[papers/Agentic Heterogeneous Systems|Stanford/Gimlet: Efficient and Scalable Agentic AI with Heterogeneous Systems]] | Represent mixed agent tasks and decompose model execution for cost-aware heterogeneous placement. | Planning plus runtime resource feedback in the proposed design. | The strongest match to the requested Stanford MLIR graph reference; distinguish its system proposal and modeled preliminary study from a validated compiler release. |
| [[papers/FlowCompile]] | Search model choices, reasoning budgets and optional stages using measured sub-agent profiles and an approximate composition model. | Before deployment; select a compiled configuration later. | "Compile once" can mean producing a reusable accuracy-latency frontier, not generating machine code. Joint UMass/MIT/MIT-IBM work. |
| [[papers/Agent JIT Compilation|Stanford: Agent JIT Compilation]] | Generate and check executable tool plans; choose serial, parallel or hedged scheduling using latency distributions. | Task-time compilation, supported by previously collected tools/profiles. | Removing unnecessary model round trips and choosing execution strategies. It is separate from the Stanford MLIR paper. |
| [[papers/AgentPRO]] | Coordinate generation-region and concrete-operation transformations using plans, current observations and past traces. | JIT, adaptive checks and PGO at different points. | A direct reference for optimizing while execution information becomes available. The prototype implements bounded mechanisms, not its entire proposed adaptive compiler. |
| [[research/Agentic MLIR - LLVM Colombia|LLVM Colombia: Compiling Agentic AI Programs for Dataflow Execution]] | An agent DSL/AIS dialect, effects/dependencies, passes and a serialized execution DAG. | Compilation to a runtime artifact. | A concrete MLIR-oriented workshop example. It is not Stanford work and its illustrated prompt fusion is not a semantic-equivalence result. |

## Three meanings of runtime optimization

1. **Compile a task at arrival:** use known tools/contracts to produce a cheaper executable plan. Stanford Agent JIT is the clearest reference here.
2. **Adapt unfinished work after observations arrive:** examine generated actions/current state, apply eligible guarded changes and retain fallbacks. AgentPRO is relevant, with its implementation boundary explicitly noted.
3. **Select among previously compiled choices:** choose a model/budget/workflow configuration for a deployment preference or incoming query. This is a documented FlowCompile use; it is not recompilation of every task.

These can coexist. Caching a tool implementation, caching a latency distribution, selecting a configuration and recompiling a workflow are distinct mechanisms.

## Where the harness fits

The harness owns execution interfaces, state, resource limits, validation, recovery and observations. A workflow compiler can consume those contracts and produce a plan that the harness runs. Conversely, a coding agent running inside a harness can optimize a completely different object, such as a kernel.

[[research/approaches/CAKE]], [[research/approaches/Hyperloom]] and [[research/approaches/KernelForge]] belong to that latter discussion: their agents search implementations or execution settings. They should be linked as already reviewed examples, rather than relabeled workflow compilers.

## Candidate presentation material

| Point to make | Original visual/source | Qualification to retain |
| --- | --- | --- |
| Expose more levels of an agent graph. | Stanford/Gimlet Figure 7, [[attachments/papers/Agentic-Heterogeneous-Systems-2507.19635v1.pdf#page=16|PDF p.16]]; visually inspected. | Illustrative MLIR-like decomposition, not a drop-in released dialect. |
| Profile components and search a reusable trade-off set. | FlowCompile Figure 1, [[attachments/papers/FlowCompile-2605.13647v1.pdf#page=4|PDF p.4]]; visually inspected. | Models/budgets may change answer quality; this is not an equivalence-preserving rewrite. |
| Separate plan generation, scheduling and tool contracts. | Agent JIT Figure 2, [[attachments/papers/Agent-JIT-Compilation-2605.21470v2.pdf#page=2|PDF p.2]]; visually inspected. | Planner cache holds action code; scheduler cache holds latency distributions. |
| Distinguish generation fusion from tool-operation reuse. | AgentPRO Figures 2 and 4, PDF pp.4 and 6; Table 3 distinguishes implementation from extensions. | Do not present the general proposed adaptive recompilation mechanism as implemented. |
| Lower an agent IR into an execution artifact. | LLVM Colombia slide 14, [[attachments/papers/Agentic-MLIR-LLVM-Colombia-2026-01.pdf#page=14|PDF p.14]]; visually inspected. | Workshop design, with production-data validation listed as future work. |

## Questions retained for later work

- Which workflow operations have trustworthy effect, dependency and validity contracts? The ability to encode them in MLIR does not supply those contracts automatically.
- Which compiler-investigation steps can run deterministically between model decisions, and when does fresh evidence require another decision?
- Can reusable profiles reduce investigation cost after counting profile collection, compilation, invalidation, failures and recovery?
- Which quality or success measure accompanies latency/token savings? Faster failed investigations are not useful findings.

The separate device-execution context is [[research/Fusion and cross-layer execution - Resource map]]. No presentation files are changed by this resource review.
