# Agentic MLIR - LLVM Colombia

**Resource:** *Compiling Agentic AI Programs for Dataflow Execution: An MLIR Approach*. Miguel Cardenas, Rafael A Herrera Guaitero, Isaac Bermudez and Jose M. Monsalve Diaz; LLVM Colombia, Tenth LLVM Performance Workshop at CGO, 2026-01-30.

**Review, 2026-12-03:** extracted slide text and visually inspected slides 13-14. No implementation was run. This is a separate workshop resource, not the Stanford paper.

## Sources

- [Official workshop program](https://llvm.org/devmtg/2026-01/).
- [Original slides](https://llvm.org/devmtg/2026-01/slides/compiling-agentic-ai-dataflow-mlir.pdf).
- Local PDF: [[attachments/papers/Agentic-MLIR-LLVM-Colombia-2026-01.pdf]].

## Mechanism shown

Slides 6-7 describe an AIS agent DSL/dialect with model, memory, tool, control-flow and synchronization operations. Slide 14 extracts data/effect/control dependencies and serializes an `ExecutionDag v3` for an execution engine. Slide 11 describes operation-tier/cost annotations for scheduling. These are agent-workflow operations, rather than tensor instructions inside an LLM.

Slide 13 illustrates merging two sequential `ask` prompts into one call. The slide's time ranges are not a controlled benchmark with specified model/workload repetitions. Prompt concatenation changes the interaction structure; it does not by itself establish output equivalence or preserved answer quality. Slide 15 lists quality-aware optimization and production-dataset testing as future work.

## Why retain it

It gives the presentation a concrete language/IR/artifact example, alongside the broader [[papers/Agentic Heterogeneous Systems|Stanford/Gimlet proposal]]. It also exposes the essential research gap: an IR can represent dependencies, but effect and quality contracts determine which transformations are valid.

The operation list and examples are slides, not a stable public dialect specification. Some examples have duplicated SSA names; use them as design illustrations rather than executable MLIR fixtures. A complete source release, verification coverage and measured benefits remain to be checked.

Related: [[research/Workflow optimization - Resource map]], [[papers/AgentPRO]], [[papers/Agent JIT Compilation]].
