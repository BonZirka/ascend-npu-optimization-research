# TileLang-Ascend — Routes and framework relevance

**Resource type:** Ascend kernel-language/compiler projects. **Review:** 2026-11-19, official READMEs and upstream backend guide; not installed or executed.

## Backend-specific source reviews — 2026-11-25

The two routes now have separate resource notes, with selected lowering/runtime source inspected:

| Backend note | Official repository and reviewed revision |
| --- | --- |
| [[research/TileLang-AscendC - Backend and framework relevance|AscendC/PTO]] | `tile-ai/tilelang-ascend`, `ascendc_pto`, `9b5ac505c801ce038e31cc8ab6f1f83e14df1497`. |
| [[research/TileLang-AscendNPU-IR - Backend and framework relevance|MLIR/AscendNPU-IR]] | `tile-ai/tilelang-mlir-ascend`, `main`, `be0515e6d40cfacfcb093b5bd918a34835518a07`. |

These correspond to the `tilelang-ascend-c` and `tilelang-ascend-npu-ir` labels used in discussion. Both remain relevant to [[research/approaches/TileFoundry|TileFoundry]] as candidate execution routes for separately authored TileLang implementations. The MLIR adapter additionally exposes a direct compiler handoff for our framework. Compatibility and device execution have not been tested.

The newer source includes A5/950-specific paths beyond the README's stated A2/A3 tested coverage; the separate notes record that distinction.

## Earlier source snapshots and routes

| Resource snapshot | Documented route and relevance |
| --- | --- |
| [TileLang-Ascend](https://github.com/tile-ai/tilelang-ascend/blob/ce41146309e43fdd2d8f492f33bc469ed2a2b6e2/README.md), default branch `ascendc_pto`, commit `ce41146` | Python/TVM-based Ascend adapter, with AscendC/PTO material and links to the AscendNPU-IR route. The README lists A2/A3 as tested hardware. |
| [TileLang MLIR Ascend adapter](https://github.com/tile-ai/tilelang-mlir-ascend/blob/fa32f94bbcb65711321276cf14c67d01b13ef2ef/README.md), `main`, commit `fa32f94` | A separate repository for the MLIR/AscendNPU-IR route. Its installation instructions support building the bundled compiler or supplying `--bishengir-path=/path/to/bishengir-compile`. The README lists A2/A3 as tested hardware. |
| [Upstream TileLang Ascend 950](https://github.com/tile-ai/tilelang/blob/b1367a59ce10ae4939d26821f4ed8a82457fb004/tilelang/ascend/README.md), commit `b1367a5` | AscendC/PTO backend in upstream TileLang, with Ascend 950-specific setup and execution requirements. See [[research/TileLang - Compiler tools and scheduling]]. |

Names and some cross-links overlap. Record the exact repository, commit, backend and target for an experiment; these routes cannot be assumed interchangeable. In particular, our existing Triton experiments target Ascend950. The adapters' documented A2/A3 coverage does not establish compatibility with that environment.

## Input and output

The input is a TileLang kernel, including its tensor contract and chosen tile/schedule parameters. Compilation produces device code and a callable runtime wrapper through the selected route. In the MLIR adapter, the documented workflow compiles through AscendNPU-IR. It is therefore a candidate additional frontend for constructing AscendNPU-IR investigation cases.

The MLIR adapter includes vector-add, GEMM and attention examples and describes Developer/Expert modes. The AscendC/PTO adapter documents pipelining, vectorization, buffer reuse and synchronization features. These are references for studying user-controlled decisions and the compiler's responsibilities; their effectiveness in our setup remains untested.

## Possible uses in our framework

- **Additional input kernels:** capture another frontend's output and investigate the downstream compiler with the same framework, once the route is validated.
- **Optimization examples:** study alternative tiling, buffering and computation/data-transfer overlap on Ascend. These may suggest transformation hypotheses beyond the current guarded-fill examples.
- **Agent context:** use the language guide and concrete kernel examples to explain Ascend storage and execution concepts. This does not replace documentation of the actual dialect the agent edits.
- **Comparison implementations:** use an independently checked implementation as a reference when appropriate. Using another frontend alone establishes neither equivalence nor a fair performance baseline.

## Questions before integration

1. Which route and revision support our actual NPU, CANN and compiler build? Can the MLIR adapter use the same compiler as our Triton captures?
2. Where is its IR handed to `bishengir-compile`, and which flags, libraries and metadata must be preserved to resume compilation?
3. Which compilation decisions belong to TileLang and which to AscendNPU-IR? A faster alternative needs that distinction before attributing a missed optimization.
4. Can fixtures preserve shapes, layouts, numerical requirements and timed scope across implementations?

Track these under [[questions/Q08 - Compilation continuation and validation routes]], [[questions/Q06 - Metrics for assessing LLVM IR and MLIR improvements]] and [[questions/Q09 - Agent prompt construction and information delivery]]. Inclusion as a relevant resource does not select a new frontend or editing surface.
