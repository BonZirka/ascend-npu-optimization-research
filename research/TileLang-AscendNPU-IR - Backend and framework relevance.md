# TileLang-AscendNPU-IR — Backend and framework relevance

**Resource type:** TileLang frontend/backend adapter for AscendNPU-IR. **Reviewed:** 2026-11-25. **Snapshot:** [`tile-ai/tilelang-mlir-ascend@be0515e6d40cfacfcb093b5bd918a34835518a07`](https://github.com/tile-ai/tilelang-mlir-ascend/tree/be0515e6d40cfacfcb093b5bd918a34835518a07), default branch `main`. **Scope:** README, lowering, JIT/compiler helper, build/dependency configuration, environment guide and a vector-add fixture; not installed, compiled or executed.

This is the route referred to as `tilelang-ascend-npu-ir` in our discussion. The official separate repository is **tile-ai/tilelang-mlir-ascend**. The `npuir` branch of `tile-ai/tilelang-ascend` remains linked from project documentation; that branch and this repository must be pinned independently rather than assumed identical.

## Purpose and compilation route

The adapter compiles TileLang kernels through an MLIR/AscendNPU-IR interface. Examples select `target="npuir"`. The inspected lowering generates MLIR using Expert or Developer code-generation paths. For non-A5 devices it additionally runs canonicalization and `adapt-triton-kernel`; the A5 path explicitly skips that Python MLIR pass pipeline. [Lowering][lower]

```text
TileLang kernel + schedule/mode
  → TVM/TileLang lowering
  → MLIR text, with mode/device-dependent preparation
  → bishengir-compile
  → device object + workspace/launch metadata
  → NPU runtime wrapper
```

This is the most direct of the two reviewed routes for investigating the same downstream compiler as our Triton experiments. Sharing the compiler family does not establish identical input dialects, pipeline options or binary interfaces.

## Inputs and outputs

| Boundary | Input | Output |
| --- | --- | --- |
| Kernel task | TileLang function, shapes/dtypes, tile/schedule parameters and output contract. | Specialized kernel submitted for lowering. |
| MLIR generation | Lowered TVM module, `target="npuir"`, Expert/Developer mode and device context. | MLIR text; optional printed TVM/MLIR snapshots. |
| Compiler handoff | MLIR, selected compiler executable and resolved options. | Device object plus auxiliary artifacts used for workspace and launch setup. |
| Execution/checking | Compiled kernel, wrapper, tensors and reference contract. | Observable results and measurements produced by the chosen fixture. |

The example vector-add fixture checks against PyTorch with explicit tolerances; it is an example-specific test, not a general equivalence checker. [Example][example]

## Material worth studying

The inspected code exposes several concrete integration references:

| Entry point | Why it matters |
| --- | --- |
| `tilelang/engine/lower.py` | Obtains generated MLIR with `get_source()`; `TILELANG_DUMP_IR` prints TVM IR, initial MLIR and, where applicable, prepared MLIR. |
| `compiler_npu._npuir_to_bin_enable_npu_compile()` | Writes `kernel.npuir`, invokes the compiler helper, reads workspace information and loads `kernel.o` bytes. It identifies a candidate capture/reinjection boundary. |
| `tilelang/contrib/bishengir.py` | Builds compiler and `bishengir-opt` command arguments; retains command/stdout/stderr in typed outcomes/errors. The helper depends only on Python's standard library. |
| `install_npuir.sh` | Supports an existing compiler through `--bishengir-path`; its bundled-build route selects different compiler dependencies for A2/A3 and A5. |

Sources: [lowering][lower], [JIT handoff][jit], [command helper][helper], [build script][install]. These are candidate mechanisms to study or adapt, not an implemented framework adapter.

The helper forwards auto-multi-buffer and HIVM synchronization options, enables Triton-kernel/HIVM compilation, and adds a tensor-compile restriction in Expert mode. Those options make mode and resolved flags part of the experiment identity. Compiler selection first searches `PATH`, then uses a configured toolchain fallback. [Compiler options and discovery][helper]

## Connection to TileFoundry and our framework

TileFoundry permits runtime twins implemented through TileLang. This adapter is a candidate way to execute an Ascend version and capture its downstream IR. It does not automatically supply TileFoundry's Ascend cost models, target instruction declarations or representation mapping. No compatible end-to-end port was demonstrated in this review. See [[research/approaches/TileFoundry]].

For our framework, this is a potential additional **fixture/frontend source**: generate kernels with different tiling, buffering and synchronization choices, then investigate AscendNPU-IR at a chosen checkpoint. Reusing the existing compiler is promising because the build/JIT contracts already expose a handoff. Whether we can resume after an arbitrary checkpoint or swap the result back into the wrapper remains untested.

The current source recognizes A5/950 and contains corresponding compiler-build and lowering branches. The README still lists A2/A3 as tested hardware. Keep these two evidence levels distinct; neither establishes compatibility with our particular compiler installation. [JIT device handling][jit] [Dependencies][modules] [Build][install] [README][readme]

## Open questions

1. Can the selected revision use our exact compiler build and target the installed Ascend950 environment?
2. Which generated dialects and checkpoints correspond to those in our Triton captures?
3. Which compiler flags, launch ABI, workspace data and runtime artifacts must accompany a captured module?
4. Can compilation and editing happen without NPU access, with execution resumed later on the NPU machine? Current device detection and wrapper initialization need inspection/testing for that workflow.
5. Which kernels provide new transformation families rather than repeating the same initialization edit?
6. What changes are needed for a TileFoundry runtime twin, and which analyses could be reused without a new Ascend model?

Related: [[questions/Q08 - Compilation continuation and validation routes]], [[questions/Q06 - Metrics for assessing LLVM IR and MLIR improvements]], [[questions/Q09 - Agent prompt construction and information delivery]] and [[research/TileLang-AscendC - Backend and framework relevance]].

## Sources

All repository files below use the pinned `main` snapshot. Historical routes and earlier review snapshots remain in [[research/TileLang-Ascend - Routes and framework relevance]].

[readme]: https://github.com/tile-ai/tilelang-mlir-ascend/blob/be0515e6d40cfacfcb093b5bd918a34835518a07/README.md
[lower]: https://github.com/tile-ai/tilelang-mlir-ascend/blob/be0515e6d40cfacfcb093b5bd918a34835518a07/tilelang/engine/lower.py
[jit]: https://github.com/tile-ai/tilelang-mlir-ascend/blob/be0515e6d40cfacfcb093b5bd918a34835518a07/tilelang/jit/jit_npu.py
[helper]: https://github.com/tile-ai/tilelang-mlir-ascend/blob/be0515e6d40cfacfcb093b5bd918a34835518a07/tilelang/contrib/bishengir.py
[install]: https://github.com/tile-ai/tilelang-mlir-ascend/blob/be0515e6d40cfacfcb093b5bd918a34835518a07/install_npuir.sh
[modules]: https://github.com/tile-ai/tilelang-mlir-ascend/blob/be0515e6d40cfacfcb093b5bd918a34835518a07/.gitmodules
[example]: https://github.com/tile-ai/tilelang-mlir-ascend/blob/be0515e6d40cfacfcb093b5bd918a34835518a07/examples/elementwise/vec_add_1d.py
