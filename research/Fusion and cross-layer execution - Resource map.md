# Fusion and cross-layer execution - Resource map

**Review date:** 2026-12-03. **Purpose:** background and source material for the next internal presentation. Related workflow work is in [[research/Workflow optimization - Resource map]]. This is an expansion of relevant resources, not a decision to change our MVP or a claim of reproduced gains.

## Motivation

When individual operations are short, launch, memory, synchronization and communication overhead can occupy a substantial part of the request critical path. A useful optimization may therefore concern several operations and their scheduling, rather than one isolated kernel. Low latency and high aggregate throughput are separate objectives; fusion can help either under suitable conditions, but neither follows simply from making the kernel larger.

## From local fusion to broader execution control

This is a map of increasing optimization scope, **not a strict historical sequence or a claim that later techniques replace earlier ones**.

| Scope | Concrete change | Resources | What must still be checked |
| --- | --- | --- | --- |
| Within a kernel | Combine output processing with a matrix operation; choose tile, layout and pipeline. | [[research/Graph compilers and fusion - TensorRT MLIR Inductor CUTLASS|CUTLASS / CuTe]]. | Supported data types/layouts and numerical contract; register/shared-memory pressure and performance. |
| Across operators | Fuse supported chains or independent work; remove eligible intermediate traffic and launches. | Same note: TensorRT and Inductor. | Dependency/effect constraints, backend support, profitability and competing library implementations. |
| Across compiler backends | Choose clusters, host/device boundaries and executable/runtime lowering. | Same note: MLIR-TensorRT. | Transfers, fallback costs, dynamic shapes and integration. Clustering does not imply a single kernel. |
| Across tile dependencies | Coordinate tile production/consumption and data movement beyond whole-operator boundaries. | [Welder](https://www.usenix.org/conference/osdi23/presentation/shi); [[research/TileRT - Tile-level execution and cross-layer scheduling|TileRT]]. | Which data can remain local, which dependencies require communication and what the implementation exposes. |
| Persistent execution | Resident workers execute many operations/tasks and software coordinates readiness. | [Stanford Hazy megakernel](https://hazyresearch.stanford.edu/blog/2025-05-27-no-bubbles); TileRT architecture account. | Residency, synchronization, per-phase geometry, resource lifetime and the cost of the internal scheduler. |
| Across regions/devices/serving | Preserve useful boundaries, overlap communication and cooperate with a serving stack. | [[papers/Megakernel Boundaries]]; TileRT x vLLM integration. | First-token/audio deadlines, batch/concurrency, communication rounds and request-level results. |

The Welder paper and Hazy article are linked contextual resources; this iteration does not add a complete implementation review of either. The linked toolchain/TileRT notes state their more specific inspection scopes.

## What "NV MegaKernel" can refer to

The exact example intended in the proprietary presentation is **unresolved**. Three distinct references should not be conflated:

1. **NVIDIA-authored research:** [[papers/Megakernel Boundaries|One Megakernel is Not Enough]] studies composition and boundary selection. Its authors list NVIDIA affiliations.
2. **A megakernel running on NVIDIA hardware:** Stanford Hazy's [Llama-1B article](https://hazyresearch.stanford.edu/blog/2025-05-27-no-bubbles), 2025-05-27, is a concrete author-written design account. It is Stanford work, not a product named "NVIDIA MegaKernel."
3. **Specialized multi-operation fusion in NVIDIA's stack:** [cuDNN/Transformer Engine/Megatron MoE fusion](https://developer.nvidia.com/blog/boosting-moe-training-throughput-with-advanced-fusion-kernels) is a source for cross-layer integration, but concerns the documented MoE training paths, not a universal whole-model inference engine.

TensorRT, MLIR-TensorRT, Inductor and CUTLASS are complementary references at different compiler/library levels. Their existence does not identify the presentation's exact megakernel implementation.

## Technical distinctions to retain

- **CUDA Graph replay and fusion:** replay reduces host submission overhead while retaining a graph of kernels. Fusion changes kernel/operator boundaries; persistent execution additionally changes who schedules the work.
- **Persistence and data locality:** resident workers do not automatically keep every intermediate on chip. Buffers, register pressure, synchronization and inter-device transfers still determine costs.
- **Boundaries and concurrency:** a useful boundary can permit different launch geometry, resource usage or overlap. Independent kernels can also overlap when streams/dependencies permit it; not every kernel boundary is a device-wide barrier.
- **Model/runtime co-design and compiler gains:** changes to precision, model structure, MTP or serving policy cannot be credited solely to a compiler rewrite.
- **Discovery and deployment:** an agent can find a better implementation or schedule without identifying a reusable missing compiler pass. Our finding needs to name the changed decision and its layer.

## Evidence and visual material for later slides

| Intended point | Primary source to revisit | Claim boundary |
| --- | --- | --- |
| A real tile-execution picture. | TileRT [architecture article](https://www.tilert.ai/blog/speed-as-the-next-scaling-law.html): tile tasks and worker specialization. | Authors' architecture illustration; backend/compiler implementation was not fully audited. |
| A concrete compute/communication/serving division. | TileRT [vLLM integration article](https://www.tilert.ai/blog/tilert-vllm-disaggregation.html). | Prefill and decode pools remain separate; API/routing and KV transfer matter. |
| Broader fusion is not always the best partition. | NVIDIA-authored paper, Figures 1-3 and section VI, [[attachments/papers/Megakernel-Boundaries-2610.35336v1.pdf]]. | Supported composition pool, measured hardware/model/batch and first-publication metric. |
| A smaller, familiar real fusion example. | TensorRT fusion catalog and CUTLASS epilogue documentation in the toolchain note. | Supported pattern with its restrictions; no invented speedup. |

For any numerical comparison preserve: model/version, shape/context, precision/quantization, MTP status, device count/type, batch/concurrency, baseline, warmup, latency statistic and quality checks. Single-user tokens/s is not system QPS, and a lower mean is not a tail-latency guarantee.

## Questions retained for our framework

- Which missed opportunities are local rewrites, and which need new partitioning, scheduling, communication or runtime capabilities?
- Which static/resource estimates can rank candidates cheaply enough to reduce device runs, and how do we validate that ranking?
- How should a report separate useful IR changes from changes that survive lowering and improve a deployment metric?
- Which comparisons preserve the workload and numerical contract while varying only the claimed optimization?

Existing agent/toolchain coverage remains [[research/approaches/CAKE]], [[research/approaches/Hyperloom]], [[research/approaches/KernelForge]] and [[research/approaches/TileFoundry]]. These sources provide context for choosing experiments; they do not resolve those questions for AscendNPU-IR.
