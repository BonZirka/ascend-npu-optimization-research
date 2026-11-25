# TileFoundry - Scope and optimization heuristics

**Status: source review, not executed. Reviewed 2026-11-19 at commit [`178e470fea827d79dad741942d3bcef905adf25a`](https://github.com/tile-ai/TileFoundry/tree/178e470fea827d79dad741942d3bcef905adf25a).**

## Purpose and boundary

TileFoundry provides a compiler, analyses and an agent-facing tool interface for producing fast kernel and model implementations. An external coding agent uses those facilities to construct, check and improve a program.

The documented optimization loop changes the **workload implementation**. Its result is an executable implementation with correctness and performance evidence. Changing the compiler or implementing a reusable optimization pass is not a required stage or deliverable of that loop. This distinguishes its scope from [[papers/CAKE]], whose proposal explicitly includes an outer compiler-harness evolution loop.

Source: [documented two-step workflow](https://github.com/tile-ai/TileFoundry/blob/178e470fea827d79dad741942d3bcef905adf25a/docs/tutorial/index.md). This describes the reviewed workflow, rather than ruling out compiler development elsewhere in the project.

## Inputs and outputs

| Boundary | Input | Output |
| --- | --- | --- |
| External agent task | Workload/model specification, reference implementation, weights where needed, target hardware, correctness requirements and performance objective. | An executable project: implementation source, runtime integration, checks and measurements. The agent assembles this using TileFoundry and other development tools. |
| Analysis | A program authored in TileFoundry's Python DSL/HIR, its target and topology, dimension bindings and selected analysis families. | Work/traffic counts, memory and reuse information, roofline bounds or modeled timing, with text/JSON/annotated-program reporting. |
| Schedule inspection | HIR sites and target instruction declarations. | Applicable instruction alternatives and reasons for rejecting alternatives. This is feasibility information, not a fastest-instruction selection. |
| Schedule finalization | HIR with explicit instruction and scheduling choices. | Lowered, verified TIR. |
| Compilation | A TileFoundry IR module with the required target and execution context. | Generated/linked code and a callable runtime module. |
| Runtime comparison | A reference and an implementation, matching inputs/resources and caller-specified comparison bounds. | Numerical agreement or disagreement for the evaluated cases. |

The natural-language request belongs to the external agent. The compiler APIs consume TileFoundry IR; they do not directly accept an arbitrary Triton kernel or Ascend MLIR snapshot.

A separately authored implementation can be connected as a **runtime twin**: it mirrors the semantic module's interface and composition but supplies executable kernel bodies. Examples use TileLang, CuTe DSL or CUDA. Thus an agent-produced executable need not be generated entirely through TileFoundry's own lowering path.

Sources: [CLI contract](https://github.com/tile-ai/TileFoundry/blob/178e470fea827d79dad741942d3bcef905adf25a/docs/spec/cli.md), [compiler API](https://github.com/tile-ai/TileFoundry/blob/178e470fea827d79dad741942d3bcef905adf25a/src/tilefoundry/compiler/compilation.py), [runtime contract](https://github.com/tile-ai/TileFoundry/blob/178e470fea827d79dad741942d3bcef905adf25a/docs/spec/runtime.md).

## What gets optimized

The search can change fusion boundaries, tiling, instruction selection, memory placement, buffering, execution order and parallel decomposition. It can also change the orchestration of multiple kernels in a model execution path. Its scope extends beyond numerical tuning of a fixed kernel's parameters.

The normal sequence is to establish a semantic HIR reference, analyze candidate structures, select and express a schedule, produce an executable implementation, compare outputs, measure performance and revise the program. Some opportunities encountered during this work may expose compiler limitations, but identifying and generalizing those into compiler changes is additional work.

## Relevant analyses and heuristics

**Assessment: useful as a reference for search guidance and candidate assessment. Direct reuse for Ascend MLIR remains unestablished.** Analyses provide facts and estimates; the agent makes many optimization decisions.

| Mechanism | Observed behavior | Possible use in our framework |
| --- | --- | --- |
| Work and roofline estimates | Combine operation counts and memory movement with target rates to estimate limiting resources. | Prioritize changes that address a suspected bottleneck. A lower estimate alone does not establish acceleration. |
| Reuse windows | Estimate bytes that must stay resident between repeated accesses, compare with cache capacity and order windows by estimated reusable bytes. | Suggest loop ordering/grouping or data-placement hypotheses. |
| Data in flight | Cap modeled bandwidth using available parallelism, bytes in flight and memory latency; asynchronous buffer stages affect the estimate. | Investigate buffering and overlap together with their resource cost. |
| Lifetimes and capacity | Model live storage, allocation and resource limits. | Expose costs of fusion or deeper buffering that a traffic-only metric can miss. |
| Instruction matching | Enumerate registered alternatives and return constraint failures tied to the requested operation/context. | Supply concrete alternatives and repair guidance instead of relying entirely on model knowledge. |

Implementation starting points: [roofline](https://github.com/tile-ai/TileFoundry/blob/178e470fea827d79dad741942d3bcef905adf25a/src/tilefoundry/analysis/roofline.py), [memory/reuse](https://github.com/tile-ai/TileFoundry/blob/178e470fea827d79dad741942d3bcef905adf25a/src/tilefoundry/analysis/footprint.py), [target rates](https://github.com/tile-ai/TileFoundry/blob/178e470fea827d79dad741942d3bcef905adf25a/targets/nvidia/tilefoundry_nvidia/cuda/target/facts.py), [allocation](https://github.com/tile-ai/TileFoundry/blob/178e470fea827d79dad741942d3bcef905adf25a/src/tilefoundry/analysis/allocation.py), [instruction candidates](https://github.com/tile-ai/TileFoundry/blob/178e470fea827d79dad741942d3bcef905adf25a/src/tilefoundry/schedule/candidates.py).

### Heuristics illustrated by recorded experiments

The [Qwen prefill optimization record](https://github.com/tile-ai/TileFoundry/blob/178e470fea827d79dad741942d3bcef905adf25a/examples/qwen3_8_27b_prefill_short-tilelang/BENCH.md), especially §§7-9, documents:

- **Insufficient parallel work:** try split-K where an unsplit GEMM leaves units idle; account for partial-result traffic and the additional reduction.
- **Shape dependence:** choose tile configurations by workload shape; a shared plan can lose performance at other shapes.
- **Fusion tradeoffs:** compare saved traffic/launches against resources, numerical behavior and synchronization requirements. One faster fused candidate was rejected because its cross-CTA exchange could not be represented safely in the scheduled IR.

These are experimental decisions recorded by the project. They should not be described as automatic rewrite rules implemented by TileFoundry.

## Relevance and remaining questions for Ascend

The reviewed target packages cover NVIDIA and Apple; no Ascend/MLIR integration was identified. The analyses depend on TileFoundry's own operation semantics, access relations, layouts and hardware facts. Adapting an idea requires establishing the corresponding information and semantics at our selected compilation stage.

The [analysis specification](https://github.com/tile-ai/TileFoundry/blob/178e470fea827d79dad741942d3bcef905adf25a/docs/spec/analysis.md) explicitly limits the cache model: cache lines and actual miss rates are not modeled, and the parallel-reuse extension lacks hardware validation. The timing model also uses approximations. These are candidate guidance signals whose ranking value needs measurement on our target.

Questions to carry into existing research:

- Which facts can we recover reliably from the chosen Ascend IR stage? See [[questions/Q08 - Compilation continuation and validation routes]].
- Which analyses or structural indicators rank useful candidates well enough to reduce NPU evaluation cost? See [[questions/Q06 - Metrics for assessing LLVM IR and MLIR improvements]].
- How should locations, estimates, limitations and feasible alternatives reach the agent? See [[questions/Q09 - Agent prompt construction and information delivery]] and [[directions/D04 - Domain-specific agent instructions and context]].
- Which scheduling decisions can the agent change safely at that stage? Our current HIVM editing contract restricts buffer shapes/strides and synchronization edits; broader hypotheses need an appropriate editing boundary. See [[questions/Q10 - Agent tools and editing constraints]].
- After finding a faster implementation, what conditions make its transformation reusable in the compiler? This additional step is central to our purpose and is not supplied by TileFoundry's implementation result alone.

This review supplies reference material and candidate investigations. No analysis, metric or new editing interface is selected by documenting it.

**Companion approach review:** [[research/approaches/TileFoundry]] follows the shared structure used for Hyperloom and CAKE; this note retains the earlier source analysis.
