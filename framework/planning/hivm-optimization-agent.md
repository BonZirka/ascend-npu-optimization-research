# Open-ended optimization of HIVM IR with an editing agent

This brief specifies step 3 of the [Triton–Ascend rewrite prototype](triton-hivm-prototype.md). An engineer supplies a kernel case. The agent receives the whole freshly lowered HIVM module and chooses both **where to edit** and **what transformation to try**. The engineer can start the experiment without identifying a hot path, naming an optimization, or supplying a reference rewrite.

## One invocation

The Python script starts one editing session per captured module. It keeps the original outside the agent’s writable directory and initializes `candidate.mlir` as an exact copy. Give the agent ordinary file-reading and editing tools. It can inspect the module and revise its working copy several times before submitting one candidate. The script owns compilation, NPU execution, measurements and the final diff.

| Supply to the agent | Contents |
|---|---|
| Module and checkpoint | The complete `candidate.mlir`, the entry symbol, and the point in the pipeline at which the module was captured. Supply a small enough kernel that the agent can inspect the whole module. |
| Case and target | The Ascend target, specialization constants, argument types and shapes, and any behavior assumptions guaranteed by the fixture or kernel interface. Distinguish facts about the kernel contract from values chosen for one test run. |
| Dialect references | Read-only definitions or documentation from the matching compiler revision for the operations in the module. Record which references were available. |

Use the same neutral task prompt across kernels. Giving a hint such as “remove the second copy in this loop” would answer the discovery question for the agent.

## Starter prompt

> Inspect `candidate.mlir` and find one change you expect would reduce the work required to execute this kernel on the supplied target. Choose the region and the transformation yourself. Any kind of rewrite is eligible if you can explain its benefit and preserve the kernel’s behavior for the stated contract.
>
> Apply the change directly to `candidate.mlir`. Preserve the entry interface, observable memory effects and synchronization semantics. In your response, identify the changed function or operations, the work you expect to save, and what facts make the rewrite valid. If those facts depend on an assumption, point to its source in the IR, the case contract or the dialect reference.
>
> If you cannot justify a useful change, leave the file as supplied and return `no_proposal` with a short reason.

## Handoff to the comparison run

- **Candidate.** Save the edited module, the exact prompt, context references, model identifier and the agent’s public response. Compute the diff against the captured original. Feed the saved candidate into step 4 of the prototype. Keep the agent’s predicted benefit next to the measured outcome so the engineer can compare them.
- **No proposal.** Record the reason and finish the attempt before allocating NPU time. If the agent claims an edit but the file is unchanged, or returns `no_proposal` with changed bytes, record the inconsistency and keep the artifacts for inspection.
- **Agent failure.** A timeout, interrupted edit or unreadable result gets its own diagnostic. Only a completed submission enters the compiler. A later compile error or output mismatch belongs to the comparison report.

## Acceptance for the first implementation

Start with a real captured fixture and the starter prompt. Check that an engineer can launch the agent without a rewrite hint, locate its chosen change in the generated diff, and replay the saved candidate through the existing comparison without calling the model again. For a successful discovery demonstration, the diff must show a concrete change in the work performed and the two variants must agree on the exercised outputs. A later compiler pass may already recover the same optimization, so equal runtime is an acceptable result.

The initial design uses one general-purpose editing agent and one submitted candidate. The choice of provider is an implementation detail. Experiments with additional analyses, restricted editors or feedback from failed attempts can build on this baseline. [Prompt and context research](<../../questions/Q09 - Agent prompt construction and information delivery.md>) · [Agent tools and editing constraints](<../../questions/Q10 - Agent tools and editing constraints.md>)
