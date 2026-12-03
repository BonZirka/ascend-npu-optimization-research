# Fusion: CUTLASS, TensorRT, Inductor and MLIR-TensorRT

**Open when the main discussion groups these names under:** operator fusion, large kernels, graph compilation or cross-layer optimization.

## Open first

[TensorRT fusion catalog](https://docs.nvidia.com/deeplearning/tensorrt/latest/performance/fusion-catalog.html) · [CUTLASS operator API](https://docs.nvidia.com/cutlass/4.8.1/media/docs/operators/overview.html) · [Pinned Inductor scheduler](https://github.com/pytorch/pytorch/blob/caed88e4045a5c647c9e09505bfa7bbb08137f5b/torch/_inductor/scheduler.py) · [MLIR-TensorRT overview](https://github.com/NVIDIA/TensorRT-Incubator/blob/e5b2b59572155f4259cf8bc8a9d220600f054949/mlir-tensorrt/README.md) · [Detailed review](../../../research/Graph%20compilers%20and%20fusion%20-%20TensorRT%20MLIR%20Inductor%20CUTLASS.md)

## Example to examine: an output-processing boundary

```text
Separate implementation:
    GEMM -> intermediate A -> bias -> intermediate B -> activation

Eligible fused implementation:
    GEMM with supported bias/activation epilogue -> output
```

*Conceptual reading aid based on documented epilogue/fusion support. This is not a runnable API, a measured speedup or a newly found Ascend optimization.*

The relevant change is the removal of eligible intermediate writes/reads and launch boundaries. Tensor shapes, layout, precision, side uses and implementation support determine whether the substitution applies. Global-address-space traffic may hit cache; do not assume every illustrated access reaches HBM.

## Inputs, outputs and control

| System | Main input/decisions | Typical output |
| --- | --- | --- |
| CUTLASS / CuTe | Kernel construction: tile/layout, pipelines and supported epilogues. | A specialized kernel implementation. |
| TensorRT | Inference network and build configuration: tactics and supported graph/layer fusion. | An inference engine containing selected kernels. |
| TorchInductor | Captured tensor computations: lowering, scheduling and kernel fusion. | Generated implementation code for the captured graph. |
| MLIR-TensorRT | Tensor IR such as StableHLO: backend clusters, bufferization, host/runtime lowering. | Executable artifacts spanning selected compiler backends. |

One engine or backend cluster need not become one GPU kernel. CUTLASS is an implementation substrate rather than a whole-model partitioner. TensorRT-LLM is a separate serving/runtime stack, not another name for the TensorRT compiler. [Sources: the official documentation linked above](https://docs.nvidia.com/deeplearning/tensorrt/latest/performance/fusion-catalog.html).

## Example to examine: eligibility and profitability are distinct

Open these two source locations in the pinned TorchInductor revision:

- [`can_fuse`, line 11077](https://github.com/pytorch/pytorch/blob/caed88e4045a5c647c9e09505bfa7bbb08137f5b/torch/_inductor/scheduler.py#L11077): admissibility, graph/memory checks and rollback of speculative loop mutations.
- [`speedup_by_fusion`, line 7959](https://github.com/pytorch/pytorch/blob/caed88e4045a5c647c9e09505bfa7bbb08137f5b/torch/_inductor/scheduler.py#L7959): profitability-related path, with template-specific conditions and configuration-dependent measurement.

```python
# Excerpt from speedup_by_fusion; preceding special cases omitted.
if not config.benchmark_fusion and not is_multi_template:
    return FusionResult.fuse(True)
```

*PyTorch source, BSD-style license. This branch alone is not the whole fusion decision. It demonstrates why “Inductor benchmarks every fusion” would be an inaccurate summary.*

## Evidence and limits

This entry is based on documentation and selected source, not execution or a full audit. The pinned source revisions are recorded in the linked review. The example establishes available decision layers, not that any particular unfused graph is a bug or a profitable missed optimization.

## Discussion prompts

- Is the missing capability a supported kernel, a graph rewrite, a profitability decision or a backend boundary?
- Would fusion lose a better library implementation or create more resource pressure?
- Which output would we inspect: graph, generated source, PTX/binary or the engine's execution trace?
- What evidence shows an opportunity survives downstream compilation and matters at the workload level?

**Next useful comparison:** [TileRT](09-tilert.md) changes execution scheduling and residency beyond ordinary operator fusion. [Megakernel boundaries](10-megakernel-boundaries.md) illustrates why some boundaries can remain useful.
