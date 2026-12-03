# Sources and evidence limits

Prepared 2026-12-03. The deck is an introduction to the field, separate from the original Ascend Optimization Finder pitch. The three sections cover different optimization objects rather than a feature ranking.

## Workflow compilation: slides 2–6

### Stanford / Gimlet heterogeneous agent systems

- [Efficient and Scalable Agentic AI with Heterogeneous Systems](https://arxiv.org/abs/2507.19635v1), §§4–5 and Figure 7.
- Slide 3 adapts the figure's agent-level operations into editable text and shows decomposition of an LLM invocation into prefill and decode.
- The code is illustrative MLIR-like syntax, not a runnable generic MLIR module. The decomposition is conceptual and does not assert that prefill and decode are independent tasks.
- The paper presents an architecture with preliminary, partly modeled evaluation. The slide retains that qualification.

### FlowCompile

- [FlowCompile: An Optimizing Compiler for Structured LLM Workflows](https://arxiv.org/abs/2605.13647v1), Figure 1 and §§3–4.
- Slide 4 summarizes component profiling, composition of estimates, configuration search and deployment selection. Its output is a configuration frontier rather than newly generated device code.
- Model assignments, reasoning budgets and optional stages can change answer quality. Evaluate quality together with latency.
- This is joint UMass Amherst, MIT and MIT-IBM Watson AI Lab work, not an MIT-only project.

### Agent JIT

- [Agent JIT Compilation for Latency-Optimizing Web Agent Planning and Scheduling](https://arxiv.org/abs/2605.21470v2), Figure 2 and §3.
- Slide 5 separates candidate plan generation/checking, ranking, scheduling and execution. Planner and scheduler caches contain different information.
- Tool schemas and state contracts constrain composition. They do not prove arbitrary tool implementations correct.

### AgentPRO

- [AgentPRO: Coordinating Compiler Optimizations for LLM Agent Workflows](https://arxiv.org/abs/2611.00628v1), Figures 2/4, §4.4 and implementation-status Table 3.
- Slide 6 describes when information becomes available and gives bounded transformation examples. General safe-point adaptive recompilation remains proposed.
- Removing tool reads alone does not establish a net latency or token saving. No unqualified adaptive speedup is claimed.

## Agent-assisted optimization: slides 7–9

### CAKE

- [CAKE: Compiler-Agent Co-Design for Frontier Kernel Evolution](https://arxiv.org/abs/2608.12629v1), Figure 3, Table 1 and §§3–4.
- Slide 8 quotes the short role/pipeline fragment from Figure 3 and distinguishes supported checks, performance guidance and execution evidence.
- Compiler checks cover modeled constructs and invariants. Runtime testing remains necessary. Neither the slide nor the generic harness diagram claims all-input semantic equivalence.

### Hyperloom / KernelForge

Reviewed source snapshot: `40b68c4b6f5becd51919855d9e9b283fa07f4602`.

- [Hyperloom optimization loop](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/docs/conceptual/optimization-loop.md)
- [Kernel execution paths](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/docs/reference/kernel-execution-path.md)
- [KernelForge scoring and acceptance](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/scoring.py)

Slide 9 distinguishes serving configuration, framework source changes and kernel implementations. Kernel routes depend on configuration. A kernel-level win still requires integration and workload evaluation.

Slide 7 is a generic organizing schematic grounded in these systems. It is not their exact module map. Failed build/check outcomes bypass timing. The harness retains evidence and feeds diagnostics/measurements back to candidate generation.

## Fusion and execution: slides 10–14

### Compiler and kernel-library roles

- [CUTLASS / CuTe operator overview, version 4.8.1](https://docs.nvidia.com/cutlass/4.8.1/media/docs/operators/overview.html)
- [TensorRT Layer Fusion Catalog](https://docs.nvidia.com/deeplearning/tensorrt/latest/performance/fusion-catalog.html)
- [PyTorch 2 paper](https://docs.pytorch.org/assets/pytorch2-2.pdf)
- [TorchInductor scheduler](https://github.com/pytorch/pytorch/blob/caed88e4045a5c647c9e09505bfa7bbb08137f5b/torch/_inductor/scheduler.py), selected admissibility/profitability paths.
- [MLIR-TensorRT overview](https://github.com/NVIDIA/TensorRT-Incubator/blob/e5b2b59572155f4259cf8bc8a9d220600f054949/mlir-tensorrt/README.md)

Slide 10 illustrates a supported fusion pattern without inventing a speedup. Intermediate writes/reads refer to global-address-space tensors, not a claim that every transaction reaches HBM rather than cache. Layout, precision and implementation support constrain eligibility.

Slide 11 describes complementary roles. An engine or backend cluster need not become one GPU kernel. Inductor profitability measurement depends on the selected path/configuration.

### TileRT

- [Speed as the Next Scaling Law](https://www.tilert.ai/blog/speed-as-the-next-scaling-law.html)
- [TileRT overview](https://github.com/tile-ai/TileRT/blob/0ea19371f120977761bfa0cf6a2d08415d8fce0e/README.md)
- [TileRT and vLLM disaggregation](https://www.tilert.ai/blog/tilert-vllm-disaggregation.html)

Slide 12 is a conceptual dependency graph. It is not a timed execution trace or a universal legal transformation. Synchronization, memory visibility and implementation contracts must permit a finer schedule.

Slide 13 abstracts the documented serving integration and distinguishes per-request output-token latency from aggregate throughput at a stated load. Selected public wrappers and prebuilt backends do not establish complete open compiler availability. No TileRT benchmark is reproduced.

### Megakernel boundaries

- [One Megakernel is Not Enough: Predicting Where to Cut for Streaming Inference](https://arxiv.org/abs/2610.35336v1), Figures 1–3 and §§III/VI.
- Slide 14 uses the authors' reported NH-TTS case: batch 32, H100 NVL GPU, three overlapping megakernels versus one monolith, mean batch-p95 time to first audio.
- The paper reports a 21.4% reduction for that comparison. The editable chart normalizes the monolith to 100 and derives the other bar as `100 × (1 − 0.214) = 78.6`.
- These are derived relative values, not newly reproduced measurements or an all-model speedup. The paper's planner uses measured implementation information and contracts; it is not hardware-free.
- This identified public study does not establish the identity of an unnamed proprietary “NV MegaKernel” example.

## Closing framing: slide 15

The AscendNPU-IR evidence checklist is project framing, not an experimental result attributed to any paper. It separates the changed decision, the layer controlling it and the evidence needed to reproduce/check an opportunity. An improved kernel does not automatically establish a reusable compiler transformation.

## Related vault notes

- [Workflow resource map](../../../research/Workflow%20optimization%20-%20Resource%20map.md)
- [Fusion and cross-layer execution resource map](../../../research/Fusion%20and%20cross-layer%20execution%20-%20Resource%20map.md)
- [CAKE analysis](../../../research/approaches/CAKE.md)
- [Hyperloom analysis](../../../research/approaches/Hyperloom.md)
- [KernelForge analysis](../../../research/approaches/KernelForge.md)
