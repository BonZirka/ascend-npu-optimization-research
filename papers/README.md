# Relevant papers

Each paper has a note following [[templates/Paper]] and a versioned PDF stored in `attachments/papers/`. Notes distinguish published claims, our interpretation and open questions. None of the paper experiments has been reproduced by us.

| Paper | Focus for this project | Review state |
| --- | --- | --- |
| [[papers/LPO]] | Missed LLVM peephole optimizations, static screening and refinement checking. | Initial note plus detailed workflow/artifact review. |
| [[papers/PRAGMA]] | Profiling feedback for iterative kernel optimization. | Initial note plus detailed workflow review. |
| [[papers/CAKE]] | Agent-facing IR, localized compiler feedback, static screening and compiler-harness evolution. | Full paper and appendices reviewed; selected upstream PR descriptions checked on 2026-11-19. |

Further source analysis: [[research/LPO and PRAGMA - Workflow and diagram analysis]]. Candidate applications and unresolved questions are recorded in each paper note; inclusion here does not select an implementation approach.

## Related software

- [[research/TileFoundry - Scope and optimization heuristics|TileFoundry]]: input/output boundaries, implementation-optimization scope, and analyses/heuristics worth studying for Ascend. Source review pinned to commit `178e470`, 2026-11-19; not executed.
