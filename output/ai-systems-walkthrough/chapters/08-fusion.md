# Fusion and compiler responsibilities

Fusion changes boundaries between tensor computations. A numerical example lets us discuss the possible saved work before attaching the names TensorRT, CUTLASS, Inductor or MLIR-TensorRT.

## 1. Compute the result in separate stages

Use these **constructed small matrices**:

```text
A = [[1, 2],       B = [[1, 0],       bias = [-2, 1]
     [3, 4]]            [0, 1]]

G = A @ B        = [[ 1, 2],
                       [ 3, 4]]
H = G + bias     = [[-1, 3],
                       [ 1, 5]]
Y = relu(H)      = [[ 0, 3],
                       [ 1, 5]]
```

The bias broadcasts over rows. ReLU replaces each negative value with zero. A separate implementation could materialize G and H between kernel launches.

<div class="data-flow" aria-label="Separate GEMM, bias and ReLU execution"><div><strong>GEMM</strong><span>write G</span></div><b aria-hidden="true">→</b><div><strong>Bias</strong><span>read G, write H</span></div><b aria-hidden="true">→</b><div><strong>ReLU</strong><span>read H, write Y</span></div></div>

## 2. Change the output-processing boundary

An eligible implementation can apply bias and activation as a supported GEMM epilogue before storing Y. Our final output remains `[[0, 3], [1, 5]]` under the example's arithmetic contract.

<div class="data-flow" aria-label="Fused GEMM epilogue writes the final output"><div class="wide-node"><strong>GEMM with supported bias + ReLU epilogue</strong><span>accumulate → add bias → apply ReLU → write Y</span></div></div>

This can remove intermediate global-address-space writes/reads and launch boundaries. For four-element G and H, the conceptual separate path has four writes and four reads per intermediate. Removing both avoids sixteen element transfers at that abstraction level. Cache behavior means this is not automatically sixteen HBM transfers. Nor does the arithmetic count establish a speedup.

The legal substitution depends on shapes, layouts, numerical behavior, side uses and available implementations. If another consumer needs G, simply deleting G is not valid. [TensorRT fusion catalogue](https://docs.nvidia.com/deeplearning/tensorrt/latest/performance/fusion-catalog.html), [CUTLASS operator documentation](https://docs.nvidia.com/cutlass/4.8.1/media/docs/operators/overview.html)

## 3. Place each tool at its actual decision layer

| System | In this example, what it may decide | Artifact to inspect |
| --- | --- | --- |
| CUTLASS / CuTe | Construction of a specialized kernel, including supported tiles/layouts/pipelines/epilogues | Kernel implementation |
| TensorRT | Supported network fusion and tactic selection during engine build | Inference engine and selected implementation |
| TorchInductor | Lowering, scheduling and fusion of captured tensor operations | Generated implementation code |
| MLIR-TensorRT | Backend clustering and host/runtime lowering for tensor IR | Executable artifacts across selected backends |

One engine or backend cluster can contain multiple kernels. CUTLASS provides kernel construction rather than deciding every whole-model partition. [MLIR-TensorRT overview](https://github.com/NVIDIA/TensorRT-Incubator/blob/e5b2b59572155f4259cf8bc8a9d220600f054949/mlir-tensorrt/README.md)

## 4. Separate permission to fuse from a reason to fuse

A fusion can preserve the required computation yet be slower because it loses a tuned library kernel, increases resource pressure or changes scheduling. Inductor's source separates admissibility and profitability-related paths. Its settings and template cases determine when it benchmarks; “it benchmarks every fusion” is inaccurate. [Pinned `can_fuse`](https://github.com/pytorch/pytorch/blob/caed88e4045a5c647c9e09505bfa7bbb08137f5b/torch/_inductor/scheduler.py#L11077), [pinned `speedup_by_fusion`](https://github.com/pytorch/pytorch/blob/caed88e4045a5c647c9e09505bfa7bbb08137f5b/torch/_inductor/scheduler.py#L7959)

For a missed-optimization investigation, inspect the graph, selected implementation and actual execution. An unfused source fragment alone does not establish a compiler defect. This particular example is a learning aid, not a newly found Ascend issue.

Further reading: [local source review](../../../research/Graph%20compilers%20and%20fusion%20-%20TensorRT%20MLIR%20Inductor%20CUTLASS.md).
