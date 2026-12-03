# AI systems: discussion reference index

Open [the browser companion](index.html) next to the main presentation. Choose whichever topic is mentioned. Figures enlarge on click, and each entry links to the original evidence.

## Workflow optimization

| When the discussion mentions | Open |
| --- | --- |
| MLIR agent graphs, heterogeneous placement | [Stanford / Gimlet](notes/01-workflow-ir.md) |
| FlowCompile, model selection, reasoning budgets | [FlowCompile](notes/02-flowcompile.md) |
| Task-time JIT, planning, latency caches, hedging | [Agent JIT](notes/03-agent-jit.md) |
| Adaptive workflow changes, observation reuse, PGO | [AgentPRO](notes/04-agentpro.md) |

## Agents optimizing implementations

| When the discussion mentions | Open |
| --- | --- |
| Agentic IR, schedule editing, compiler co-evolution | [CAKE](notes/05-cake.md) |
| AMD Hyperloom, serving-stack investigation, GEAK/Forge routing | [Hyperloom](notes/06-hyperloom.md) |
| Kernel campaigns, protected measurement, assembly rewrite | [KernelForge](notes/07-kernelforge.md) |

## Execution and fusion

| When the discussion mentions | Open |
| --- | --- |
| CUTLASS, TensorRT, Inductor, MLIR-TensorRT, fusion | [Compiler/library roles and a source example](notes/08-fusion-toolchains.md) |
| TileRT, persistent workers, tile dependencies, serving integration | [TileRT](notes/09-tilert.md) |
| NVIDIA megakernel research, where to cut, first-output latency | [Megakernel boundaries](notes/10-megakernel-boundaries.md) |

## Common entry structure

1. Original source/page to open.
2. A concrete figure, code or artifact path and its reading walkthrough.
3. Inputs, outputs and control responsibilities.
4. Evidence and limits.
5. Questions for discussion and links to related entries.

The exact identity of unnamed Stanford/NVIDIA examples in the proprietary deck remains unconfirmed. No experiment was reproduced; implementation details and reported results retain their source/version limits.
