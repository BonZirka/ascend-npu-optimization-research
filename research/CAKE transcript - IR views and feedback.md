# CAKE transcript — IR views and feedback

**Source:** [NVIDIA CAKE Paper Explained — supplied discussion transcript](https://docs.google.com/document/d/1s--TDhNVtEiZ2QLiOjNwDwpDzKbEK-8SLif2JEzoWpI/edit?tab=t.0), read in full on 2026-11-19. This is an AI-generated discussion, not a primary research source or an approved design. Published evidence is recorded separately in [[papers/CAKE]].

## Useful topics to retain

The discussion moves from CAKE's own schedule compiler to our different problem: proposing changes to snapshots from an existing MLIR compiler and reporting their effect. Its most useful proposals for further investigation are:

| Topic | Question for our project |
| --- | --- |
| Compact IR views | Can loop, storage and synchronization summaries improve reasoning while retaining access to the exact IR? What information must remain visible for correctness? |
| Read and edit interfaces | Should summaries be read-only while the agent edits the original IR, or should some edits use structured operations? Compare those options experimentally. |
| Pass feedback | Which pass changes and rejection reasons can be collected cheaply? Does that information improve the search enough to justify instrumentation? |
| Provenance | How can a finding retain its compilation boundary and useful operation lineage through lowering? How much is possible without compiler changes? |
| Cost-model feedback | When estimates and execution are both available, can recording disagreement reveal misleading metrics or useful calibration tasks? |

These topics connect to [[questions/Q09 - Agent prompt construction and information delivery]], [[questions/Q10 - Agent tools and editing constraints]], [[questions/Q08 - Compilation continuation and validation routes]] and [[questions/Q06 - Metrics for assessing LLVM IR and MLIR improvements]]. TileLang's tracing and diagnostic tools are additional references: [[research/TileLang - Compiler tools and scheduling]].

## Claims to keep qualified

- The transcript's percentages for no-op passes and MLIR boilerplate are unsourced illustrative claims. They do not describe measurements from AscendNPU-IR.
- Its categorical recommendation against direct MLIR editing is a design hypothesis. Our current prototype demonstrates compilable textual edits; it does not yet compare editing interfaces or establish semantic correctness of the candidates.
- Structured builders or the [MLIR Transform dialect](https://mlir.llvm.org/docs/Dialects/Transform/) do not supply a blanket equivalence guarantee. Transform operations have preconditions, failure behavior and handle-invalidation rules; dialect/operation coverage must be checked for our compiler.
- A confirmed useful rewrite need not identify a culprit pass. Finding a better candidate is our immediate objective; attributing the cause and implementing a reusable compiler fix are additional work.
- Static analysis and numerical tests supply different kinds of evidence. Neither a verifier success nor a lower estimate alone establishes a correct runtime improvement.

No new representation, mutation API, provenance mechanism or compiler-maintenance loop is selected by retaining these proposals.
