# {{Approach}} approach review

**Template purpose:** analyze one approach independently using the same questions as the other reviews. These are research notes for discussion, not slide drafts or implementation decisions.

**Review date:** YYYY-MM-DD. **Source version:** paper version or repository commit. **Review scope:** name the inspected documents, code and artifacts, and any execution performed. Link the primary sources in section 12.

Open with a short description of what the system optimizes and its main mechanism. Keep source observations, authors' reported results, our interpretation and open questions distinguishable throughout.

## 1. Problem and scope

Describe the intended user, objective, optimization unit, hardware and software scope. State how this relates to finding opportunities in an existing compiler.

## 2. Inputs and outputs

Identify external task inputs, machine-readable inputs, required environment and resulting artifacts. Record the workload/correctness/performance contract and who supplies it.

## 3. Representation and permitted changes

Explain what the agent reads and edits, what remains fixed within an investigation, and which compiler or runtime decisions are exposed. Distinguish input-program changes from compiler-source evolution.

## 4. Responsibilities

Describe the roles of the agent, controller/harness, compiler and analysis tools, and human. Use actual mechanisms rather than inferring implementation from component names.

## 5. Workflow and concrete example

Describe the search and evaluation sequence, including rejection and stopping. Include a sourced example. Label an illustrative reconstruction if it is not an observed trace.

## 6. Analyses and feedback

Explain the specific information returned to the agent or controller, how it is obtained, and what decisions it can inform. Distinguish static estimates, measured signals, diagnostics and suggestions.

## 7. Correctness and performance assessment

Separate structural legality, behavioral checks and performance evidence. Record baselines, tolerances, measurement scope, generalization and acceptance rules where known.

## 8. Evidence and limitations

Identify what has been inspected or reproduced and what the authors report. Preserve workload, hardware, metric and baseline with numerical claims. Record material limitations, missing coverage and ambiguities.

## 9. Relevance to AscendNPU-IR

Explain candidate adaptations and their prerequisites. Propose bounded comparisons with our baseline; do not select an architecture or promise benefit merely by documenting it.

## 10. Open questions

Retain unanswered questions for this approach and link existing question/direction documents where appropriate. Do not mark questions resolved solely because another system contains a related component.

## 11. Material for internal discussion

Identify the specific distinction colleagues should understand, a concrete example or visual source, claims supported for discussion, and claims to withhold. This is source material for later slides, not a slide layout.

## 12. Sources

List versioned primary sources, exact relevant sections/files, local detailed notes and adjacent approach reviews. Keep substantive claims traceable to their sources.
