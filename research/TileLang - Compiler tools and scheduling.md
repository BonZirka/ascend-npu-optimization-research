# TileLang — Compiler tools and scheduling

**Resource type:** language/compiler implementation and documentation. **Review:** 2026-11-19, official README and Ascend backend guide; not installed or executed. Snapshot: [`tile-ai/tilelang@b1367a59ce10ae4939d26821f4ed8a82457fb004`](https://github.com/tile-ai/tilelang/tree/b1367a59ce10ae4939d26821f4ed8a82457fb004), `main`.

## Sources

- [Repository and versioned overview](https://github.com/tile-ai/tilelang/blob/b1367a59ce10ae4939d26821f4ed8a82457fb004/README.md).
- [Documentation](https://tilelang.com/); [language basics](https://tilelang.com/programming_guides/language_basics.html).
- [Ascend 950 backend guide](https://github.com/tile-ai/tilelang/blob/b1367a59ce10ae4939d26821f4ed8a82457fb004/tilelang/ascend/README.md).
- Associated paper: [TileLang: A Composable Tiled Programming Model for AI Systems](https://arxiv.org/abs/2504.17577). Recorded for subsequent reading; the paper has not been reviewed here.

## Input, output and scope

TileLang is a Python-embedded, tile-level kernel language built on TVM infrastructure. Kernel authors specify tile operations, storage and scheduling choices. JIT compilation specializes a kernel for supplied arguments and produces an executable callable through a selected backend. The overview's GEMM example combines `T.Pipelined`, `T.gemm` and a parallel epilogue.

This makes TileLang a candidate source of kernels, optimization examples and compiler tooling for our investigation. A faster TileLang implementation would still need to be related to a concrete transformation in AscendNPU-IR before it constitutes a finding about that compiler.

## Material worth investigating

| Resource | Why it may help our framework |
| --- | --- |
| [IR Lower Trace](https://github.com/tile-ai/tilelang/pull/2725), [Pass Diff](https://github.com/tile-ai/tilelang/pull/2375), [Pass Visualizer](https://github.com/tile-ai/tilelang/pull/2449) | References for collecting, comparing and presenting changes through lowering. Their applicability to AscendNPU-IR needs investigation. |
| [Source-aware diagnostics](https://github.com/tile-ai/tilelang/pull/2751) | A reference for connecting errors to the code the agent can edit. |
| [GEMM examples](https://github.com/tile-ai/tilelang/tree/b1367a59ce10ae4939d26821f4ed8a82457fb004/examples/gemm) and documented autotuning | Starting points for studying tiling, pipelining and configuration search. |
| [Backend integration skill](https://github.com/tile-ai/tilelang/blob/b1367a59ce10ae4939d26821f4ed8a82457fb004/.agents/skills/tilelang-backend/SKILL.md) | A candidate domain-specific agent-instruction example for Q09; its contents have not yet been analyzed. |

The overview lists these tools; this review does not establish their implementation coverage or effectiveness for our workload.

## Ascend boundary and open questions

Upstream TileLang now documents Ascend 950 with `target="ascend"` for AscendC and `target="pto"` for PTO. The guide identifies Bisheng/toolchain and runtime requirements. This route must be distinguished from the MLIR-based AscendNPU-IR adapter: see [[research/TileLang-Ascend - Routes and framework relevance]].

- Can a selected route expose a stable capture/reinjection boundary compatible with our installed compiler? See [[questions/Q08 - Compilation continuation and validation routes]].
- Which diagnostics, traces and source locations would help an agent without overwhelming its context? See [[questions/Q09 - Agent prompt construction and information delivery]].
- Which examples provide useful transformations beyond our current initialization edits, and how should they be assessed? See [[research/Candidate optimization families]] and [[questions/Q06 - Metrics for assessing LLVM IR and MLIR improvements]].

Integration and tool selection remain open.
