# Relevant papers

Each paper has a note following [[templates/Paper]] and a versioned PDF stored in `attachments/papers/`. Notes distinguish published claims, our interpretation and open questions. None of the paper experiments has been reproduced by us.

| Paper | Focus for this project | Review state |
| --- | --- | --- |
| [[papers/LPO]] | Missed LLVM peephole optimizations, static screening and refinement checking. | Initial note plus detailed workflow/artifact review. |
| [[papers/PRAGMA]] | Profiling feedback for iterative kernel optimization. | Initial note plus detailed workflow review. |
| [[papers/CAKE]] | Agent-facing IR, localized compiler feedback, static screening and compiler-harness evolution. | Full paper and appendices reviewed; selected upstream PR descriptions checked on 2026-11-19. |
| [[papers/MLIR Formal Theories]] | Formal foundations for MLIR abstractions, analyses and staged lowering. | Metadata and abstract checked; detailed reading queued. |
| [[papers/MLIR Transform Dialect]] | Fine-grained transformation control, composition and possible agent editing tools. Includes the supplied Moonlight summary. | Metadata, abstract and summary checked; detailed reading queued. |
| [[papers/Agentic Heterogeneous Systems]] | Stanford/Gimlet proposal for MLIR-based agent graphs and heterogeneous placement. | Initial selected-section review; preliminary/model-based evidence qualified. |
| [[papers/FlowCompile]] | Compile-time configuration search over models, reasoning budgets and workflow structure. | Initial paper/overview review; joint UMass/MIT/MIT-IBM work. |
| [[papers/Agent JIT Compilation]] | Stanford task-time code-plan compilation, tool contracts and cost-aware scheduling. | Initial selected-section review; distinct from the Stanford MLIR paper. |
| [[papers/AgentPRO]] | JIT, adaptive and profile-guided transformations of agent workflows. | Initial review; implemented mechanisms separated from proposed extensions. |
| [[papers/Megakernel Boundaries]] | NVIDIA-authored study of persistent-kernel boundaries and streaming publication metrics. | Initial review; supported candidate pool and measurement prerequisites retained. |

Further source analysis: [[research/LPO and PRAGMA - Workflow and diagram analysis]]. Candidate applications and unresolved questions are recorded in each paper note; inclusion here does not select an implementation approach.

## Broader context for the upcoming presentation

- [[research/Groq TSP - Static scheduling walkthrough|Groq TSP: static scheduling, illustrated]]: self-contained HTML with worked timing examples, original/source figures, the BERT mapping, distributed synchronization and archived foundational sources.

- [[research/Workflow optimization - Resource map]]: identified workflow papers, optimization timing, harness boundaries, candidate figures and unresolved questions.
- [[research/Fusion and cross-layer execution - Resource map]]: operator fusion, tile dependencies, persistent execution and serving integration; distinguishes the latency and throughput objectives.

- [[research/Heterogeneous inference and co-design - Software work and resources|NVIDIA/Groq, Intel/SambaNova, AMD/Taalas and OpenAI Jalapeno]]: software opportunities and initiative-specific technical reading, with historical compiler references, publicly available code and unresolved access limits.

These are contextual resources, not additions to the selected MVP scope. Individual notes distinguish sources archived in `attachments/papers/` from external reading leads, and retain source versions and inspection limits.

## Structured approach reviews

[[research/approaches/README|TileFoundry, Hyperloom, KernelForge and CAKE]] have independent reviews using [[templates/Approach Review|one common structure]]. They cover mechanisms, evidence, unresolved questions and candidate Ascend studies for the next internal discussion. These complement the paper and software notes below.

## Related software

- [[research/TileFoundry - Scope and optimization heuristics|TileFoundry]]: input/output boundaries, implementation-optimization scope, and analyses/heuristics worth studying for Ascend. Source review pinned to commit `178e470`, 2026-11-19; not executed.

- [[research/TileLang - Compiler tools and scheduling|TileLang]]: kernel language, compiler inspection tools, scheduling examples and upstream Ascend 950 backend. Documentation snapshot reviewed on 2026-11-19; not executed.
- [[research/TileLang-AscendC - Backend and framework relevance|TileLang AscendC/PTO backend]]: `tile-ai/tilelang-ascend`, source generation and Bisheng/CANN compilation; candidate kernels and implementation references. Source review pinned to `9b5ac50`, 2026-11-25; not executed.
- [[research/TileLang-AscendNPU-IR - Backend and framework relevance|TileLang AscendNPU-IR backend]]: `tile-ai/tilelang-mlir-ascend`, generated MLIR, `bishengir-compile` handoff and runtime wrapper; candidate additional frontend/capture route. Source review pinned to `be0515e`, 2026-11-25; not executed.
- [[research/TileLang-Ascend - Routes and framework relevance|TileLang-Ascend route overview]]: links both backend reviews and retains the earlier 2026-11-19 documentation snapshots.

- [[research/TileRT - Tile-level execution and cross-layer scheduling|TileRT]]: tile-level persistent execution, model-specific binary backends and vLLM prefill/decode integration; selected public-source/documentation review on 2026-12-03, not executed.
- [[research/Graph compilers and fusion - TensorRT MLIR Inductor CUTLASS|TensorRT, MLIR-TensorRT, TorchInductor and CUTLASS]]: compiler/library boundaries, concrete fusion mechanisms and pinned selected source references; not built or benchmarked.

## Related discussion

- [[research/CAKE transcript - IR views and feedback]]: supplied AI discussion read on 2026-11-19; proposals and unsupported claims distinguished from paper evidence and approved design.

## Related reading

- [[research/Agentic MLIR - LLVM Colombia|Compiling Agentic AI Programs for Dataflow Execution]]: official CGO 2026 workshop slides, local PDF, AIS dialect/execution-DAG example and evidence limits. This is not the Stanford reference.

- [Moonlight review of The MLIR Transform Dialect](https://www.themoonlight.io/en/review/the-mlir-transform-dialect-your-compiler-is-more-powerful-than-you-think): supplied secondary summary; primary paper, PDF and official documentation are linked in [[papers/MLIR Transform Dialect]].
