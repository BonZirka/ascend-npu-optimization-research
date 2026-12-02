# Optimization approach reviews

These independent reviews follow [[templates/Approach Review]]. They provide source material for the next internal discussion, before deciding which findings belong in the presentation or which mechanisms to implement.

| Approach | Main optimization object | Mechanism examined |
| --- | --- | --- |
| [[research/approaches/TileFoundry]] | A kernel or model implementation. | An external coding agent uses representations, performance analyses and implementation tools. |
| [[research/approaches/Hyperloom]] | An inference workload across serving configuration, framework code and kernels. | A controller coordinates agent proposals, measured experiments, integration and retained experience. |
| [[research/approaches/KernelForge]] | A checked operator/kernel implementation inside a protected Git campaign. | Domain-specific coding agents, optional hardware profiling, repeated timing, assembly capture/rebinding, acceptance and recovery. Includes a [[research/approaches/KernelForge - Interface inventory|detailed interface inventory]]. |
| [[research/approaches/CAKE]] | Kernel schedules and, in a separate workflow, CAKE's compiler environment. | An agent-facing schedule language exposes decisions for compiler analysis, feedback and lowering. |

Each review covers the same twelve topics: scope, inputs/outputs, editable representation, responsibilities, workflow/example, feedback, validation, evidence, Ascend relevance, open questions, internal-discussion material and sources. Source versions and inspection limits are stated at the top of each note.

## How to use the reviews

Read each approach independently before comparing them. Keep these distinctions when selecting discussion material:

- A documented mechanism, an authors' benchmark and our own reproduced result are different kinds of evidence.
- A faster workload implementation does not by itself identify a reusable missing compiler transformation.
- Proposed Ascend studies are unanswered options, rather than selected architecture or demonstrated benefits.

The reviews identify concrete examples and visual sources for later slides. No presentation changes are included in this iteration.

Related: [[papers/README]], [[papers/CAKE]] and [[research/TileFoundry - Scope and optimization heuristics]].
