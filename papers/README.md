# Relevant papers

Each paper has a note following [[templates/Paper]] and a versioned PDF stored in `attachments/papers/`. Notes distinguish published claims, our interpretation and open questions. None of the paper experiments has been reproduced by us.

| Paper | Focus for this project | Review state |
| --- | --- | --- |
| [[papers/LPO]] | Missed LLVM peephole optimizations, static screening and refinement checking. | Initial note plus detailed workflow/artifact review. |
| [[papers/PRAGMA]] | Profiling feedback for iterative kernel optimization. | Initial note plus detailed workflow review. |
| [[papers/CAKE]] | Agent-facing IR, localized compiler feedback, static screening and compiler-harness evolution. | Full paper and appendices reviewed; selected upstream PR descriptions checked on 2026-11-19. |
| [[papers/MLIR Formal Theories]] | Formal foundations for MLIR abstractions, analyses and staged lowering. | Metadata and abstract checked; detailed reading queued. |
| [[papers/MLIR Transform Dialect]] | Fine-grained transformation control, composition and possible agent editing tools. Includes the supplied Moonlight summary. | Metadata, abstract and summary checked; detailed reading queued. |

Further source analysis: [[research/LPO and PRAGMA - Workflow and diagram analysis]]. Candidate applications and unresolved questions are recorded in each paper note; inclusion here does not select an implementation approach.

## Structured approach reviews

[[research/approaches/README|TileFoundry, Hyperloom and CAKE]] now have independent reviews using [[templates/Approach Review|one common structure]]. They cover mechanisms, evidence, unresolved questions and candidate Ascend studies for the next internal discussion. These complement the paper and software notes below.

## Related software

- [[research/TileFoundry - Scope and optimization heuristics|TileFoundry]]: input/output boundaries, implementation-optimization scope, and analyses/heuristics worth studying for Ascend. Source review pinned to commit `178e470`, 2026-11-19; not executed.

- [[research/TileLang - Compiler tools and scheduling|TileLang]]: kernel language, compiler inspection tools, scheduling examples and upstream Ascend 950 backend. Documentation snapshot reviewed on 2026-11-19; not executed.
- [[research/TileLang-AscendC - Backend and framework relevance|TileLang AscendC/PTO backend]]: `tile-ai/tilelang-ascend`, source generation and Bisheng/CANN compilation; candidate kernels and implementation references. Source review pinned to `9b5ac50`, 2026-11-25; not executed.
- [[research/TileLang-AscendNPU-IR - Backend and framework relevance|TileLang AscendNPU-IR backend]]: `tile-ai/tilelang-mlir-ascend`, generated MLIR, `bishengir-compile` handoff and runtime wrapper; candidate additional frontend/capture route. Source review pinned to `be0515e`, 2026-11-25; not executed.
- [[research/TileLang-Ascend - Routes and framework relevance|TileLang-Ascend route overview]]: links both backend reviews and retains the earlier 2026-11-19 documentation snapshots.

## Related discussion

- [[research/CAKE transcript - IR views and feedback]]: supplied AI discussion read on 2026-11-19; proposals and unsupported claims distinguished from paper evidence and approved design.

## Related reading

- [Moonlight review of The MLIR Transform Dialect](https://www.themoonlight.io/en/review/the-mlir-transform-dialect-your-compiler-is-more-powerful-than-you-think): supplied secondary summary; primary paper, PDF and official documentation are linked in [[papers/MLIR Transform Dialect]].
