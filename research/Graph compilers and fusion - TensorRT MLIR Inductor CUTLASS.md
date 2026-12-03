# Graph compilers and fusion - TensorRT, MLIR-TensorRT, Inductor and CUTLASS

**Review:** 2026-12-03. Official documentation and the selected pinned source files below; not built or executed. This note establishes their different roles, rather than claiming complete implementation coverage.

## TensorRT

[Official performance guide](https://docs.nvidia.com/deeplearning/tensorrt/latest/performance/best-practices.html) and [fusion catalog](https://docs.nvidia.com/deeplearning/tensorrt/latest/performance/fusion-catalog.html), inspected on the review date. TensorRT builds optimized inference engines, selecting implementations and applying supported graph/layer fusions. The catalog documents concrete patterns and restrictions. An engine normally remains a scheduled collection of kernels, not a single persistent whole-model kernel.

For discussion: eliminate intermediate writes/reads or launch boundaries in a supported chain, then measure the engine. Engine-level tactics, precision and shapes remain part of the comparison. TensorRT-LLM is a separate serving/runtime stack and should not be used as a synonym for this compiler.

## MLIR-TensorRT

The public project is named **MLIR-TensorRT**, inside `NVIDIA/TensorRT-Incubator`, not a separate product identified solely by "TensorRT-MLIR".

- [Overview at `e5b2b59572155f4259cf8bc8a9d220600f054949`](https://github.com/NVIDIA/TensorRT-Incubator/blob/e5b2b59572155f4259cf8bc8a9d220600f054949/mlir-tensorrt/README.md).
- [TensorRT dialect component](https://github.com/NVIDIA/TensorRT-Incubator/blob/e5b2b59572155f4259cf8bc8a9d220600f054949/mlir-tensorrt/tensorrt/README.md).

The documented pipeline accepts StableHLO/other MLIR, canonicalizes/refines it, clusters operations across TensorRT, a GPU-kernel backend and host execution, bufferizes and lowers host code. Outputs include executor `.rtexe`, generated C++, and an experimental LLVM host route. The `tensorrt` dialect models the TensorRT builder API; the kernel backend is documented as lowering through Linalg/Transform IR to NVVM/PTX.

For discussion: **backend partitioning, fusion and host/runtime lowering are different decisions**. One cluster is not necessarily one GPU kernel. These interfaces do not constitute an arbitrary-MLIR equivalence validator.

## TorchInductor

[PyTorch 2 paper](https://docs.pytorch.org/assets/pytorch2-2.pdf), section 4, and selected [scheduler source at `caed88e4045a5c647c9e09505bfa7bbb08137f5b`](https://github.com/pytorch/pytorch/blob/caed88e4045a5c647c9e09505bfa7bbb08137f5b/torch/_inductor/scheduler.py).

Inductor lowers captured tensor computations and schedules generated kernels. Relevant source boundaries are `can_fuse` (**L11077**), `score_fusion_key` (**L12364**) and `speedup_by_fusion` (**L7959**). The inspected code distinguishes admissibility and ranking/profitability; benchmarking is configuration/path dependent, not mandatory for every fusion. The paper explains lowering-time inlining and scheduler-level fusion, including horizontal combinations.

For discussion: a missed fusion can involve graph shape, scheduling constraints, implementation support or profitability. Identifying an unfused pair does not establish a compiler bug or a useful improvement.

## CUTLASS / CuTe

[Repository at `fec108a57c92430cf2802ca970302ba12fe01e5d`](https://github.com/NVIDIA/cutlass/blob/fec108a57c92430cf2802ca970302ba12fe01e5d/README.md), [efficient GEMM](https://github.com/NVIDIA/cutlass/blob/fec108a57c92430cf2802ca970302ba12fe01e5d/media/docs/cpp/efficient_gemm.md), [operator API documentation](https://docs.nvidia.com/cutlass/4.8.1/media/docs/operators/overview.html).

CUTLASS supplies composable kernel building blocks, layouts, pipelines, schedules and epilogues. The documented operator API supports custom epilogue fusion through CuTe DSL's EFC machinery for supported kernels. An illustrative use is attaching output processing to GEMM instead of launching separate output kernels. CUTLASS is a kernel implementation substrate, not a general model-graph partitioner or agent-workflow compiler.

## Questions this exposes for our project

- Is an opportunity expressible at the captured IR stage, or does it require changing graph boundaries, generated kernel templates or the runtime?
- Which admissibility, cost and implementation-support facts would help the agent?
- How do we compare a larger fused candidate fairly against an already tuned library path?
- Which effects survive downstream compilation and change the intended request-level metric?

The broader narrative is [[research/Fusion and cross-layer execution - Resource map]]. Agent-based search over these decisions is separately covered by [[research/approaches/CAKE]] and [[research/approaches/Hyperloom]].
