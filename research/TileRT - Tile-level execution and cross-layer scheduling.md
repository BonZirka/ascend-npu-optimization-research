# TileRT - Tile-level execution and cross-layer scheduling

**Resource type:** inference runtime, selected public wrapper source and authors' architecture articles. **Review:** 2026-12-03; not installed, benchmarked or audited as a complete compiler. Repository snapshot: `tile-ai/TileRT@0ea19371f120977761bfa0cf6a2d08415d8fce0e`.

## Sources

- [Pinned overview](https://github.com/tile-ai/TileRT/blob/0ea19371f120977761bfa0cf6a2d08415d8fce0e/README.md), [backend loader](https://github.com/tile-ai/TileRT/blob/0ea19371f120977761bfa0cf6a2d08415d8fce0e/tilert/__init__.py), [packaging](https://github.com/tile-ai/TileRT/blob/0ea19371f120977761bfa0cf6a2d08415d8fce0e/pyproject.toml).
- [Speed as the Next Scaling Law](https://www.tilert.ai/blog/speed-as-the-next-scaling-law.html), 2026-05-21: architecture, persistent execution and tile scheduling; unversioned page inspected on review date.
- [Two Leaps to 1000 Tokens/s on a 1T-Parameter Model](https://www.tilert.ai/blog/breaking-1000-tps.html), 2026-06-08: authors' model-system co-design account.
- [TileRT x vLLM disaggregation](https://www.tilert.ai/blog/tilert-vllm-disaggregation.html), 2026-07-13: integration boundaries and request routing.

## What it optimizes

TileRT targets per-request decode latency. Its overview describes decomposing operators into tile tasks and overlapping computation, I/O and multi-device communication. The architecture article describes persistent execution, tile pipelines and specialized workers as ways to reduce gaps between short computations. These are authors' descriptions, not a reconstruction from a fully inspected compiler implementation.

## Input, output and integration

The documented route takes supported model weights and generation settings, converts weights into device-specific shards and executes through a prebuilt backend. The loader source selects a model-specific shared library and checks PyTorch version/flavor compatibility. A public Python API does not establish public availability of the underlying compiler or kernels.

The vLLM integration retains its prefill/serving facilities and uses TileRT for selected decode traffic through a connector and separate pool. This is a concrete example of cross-layer cooperation, not an assertion that the whole serving system becomes one kernel.

## Evidence to preserve

The README distinguishes ordinary decoding from MTP and reports hardware/model/context settings. Any future numerical slide must retain those settings, batch/concurrency and the baseline. The high-speed MiMo example includes model-system co-design; its gain cannot be assigned solely to fusion. No result was reproduced here.

## Implications for discussion

The optimization object grows from one operator to **tile dependencies, resource residency and compute/communication overlap**. A lower standalone kernel time can leave the request's critical path unchanged. Conversely, faster execution may come from orchestration or overlap without fewer arithmetic operations.

For our framework, this raises questions about which IR checkpoint exposes the relevant choices and which changes require runtime or graph support. It does not establish an Ascend backend, a reusable open compiler or transferability of the reported gains.

Related: [[research/Fusion and cross-layer execution - Resource map]], [[research/Graph compilers and fusion - TensorRT MLIR Inductor CUTLASS]], [[papers/Megakernel Boundaries]], [[research/TileLang - Compiler tools and scheduling]].
