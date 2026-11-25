# CAKE approach review

**Template:** [[templates/Approach Review]]. **Review date:** 2026-11-25. **Source version:** `arXiv:2608.12629v1`, 12 August 2026. **Review scope:** the paper and appendices, building on [[papers/CAKE]] and its selected upstream-kernel checks. The complete compiler/agent harness was not inspected or executed. The independent GitHub project named `cake-ir` is not the authors' implementation.

CAKE co-designs a kernel representation, compiler feedback and an agent workflow. Its distinctive proposal is to expose physical scheduling decisions in a form the compiler can analyze and the agent can revise, while also improving the compiler environment when it lacks a capability.

## 1. Problem and scope

The target is a competitive GPU kernel or kernel family. CAKE argues that kernel search is difficult when high-level abstractions hide performance decisions or low-level code exposes too much hardware bookkeeping. Compiler errors and one runtime number often provide insufficient guidance. (§§1–2.)

The evaluated hardware is NVIDIA, with most performance evidence on B200. The approach has its own schedule language and compiler support. Our task concerns opportunities in an existing AscendNPU-IR compiler; that difference affects which components and results can transfer.

## 2. Inputs and outputs

| Boundary | Inputs | Outputs |
| --- | --- | --- |
| Workload/search task | Specification or permitted reference, target shapes/dtypes, correctness oracle, tolerances, hardware and search budget. | Candidate schedules and their evaluation history. |
| Agent/compiler interface | A typed CAKE IR schedule and target configuration. | Diagnostics, modeled costs/hints and generated CUDA/PTX for supported cases. |
| Evaluation | Executable candidates and the fixed external workload contract. | Output comparisons, timing/profiling and retained candidates. |
| Generalization | Successful per-shape schedules and a declared domain. | Guarded dispatch routes and fallback with broader validation. |
| Compiler evolution | Repeated capability gaps, failures or model inaccuracies. | Reviewed changes to CAKE's primitives, lowering, analyses or calibration. |

The inner-loop agent does not control the oracle, tolerances or benchmark rules. Generalization to a library is a separate activity from winning on one shape. (§§4, 6.)

## 3. Representation and permitted changes

CAKE IR is a typed schedule representation exposed through a Python DSL. It names memory resources, execution roles, staged buffers, pipelines, barriers and operations. An agent can change the physical schedule using those constructs. Concrete storage and access decisions remain available to compiler checks. (§2; Figure 3; Appendix B.)

Lowering derives mechanical details such as barrier addresses/phases, tensor-memory offsets and descriptor encodings before emitting CUDA/PTX. The downstream NVIDIA toolchain still produces the executable.

Two scopes must stay distinct. Kernel evolution composes schedules using supported constructs. Compiler evolution changes **CAKE's own compiler environment** when recurring evidence motivates new support. The paper does not describe automatically adding arbitrary operations during a single kernel attempt or rewriting NVIDIA's compiler. (§3.2; Appendix A.)

## 4. Responsibilities

| Actor | Responsibility |
| --- | --- |
| Kernel agent | Author and revise schedules, inspect feedback and test alternative implementation choices. |
| Search/evaluation harness | Maintain the workload contract, arrange candidate screening and evaluation, and retain evidence. |
| Compiler and analyses | Check modeled invariants, expose localized feedback, estimate supported costs and lower supported schedules. |
| Hardware evaluation | Supply numerical and measured performance evidence. |
| Compiler developers and human reviewers | Review extensions and corpus tests before compiler changes are merged. |

The compiler participates as a source of information about choices visible in the representation. This is more specific than the generic advice to give a model additional documentation. (§§3–4.)

## 5. Workflow and concrete example

The inner workflow generates structurally different schedules, applies construction/static checks and cost ranking, compiles and evaluates survivors, then revises them using the evidence. Repeated failures can also expose a harness or language limitation. The outer workflow turns selected recurring gaps into tested compiler changes. (§§3–4; Figures 1 and 4.)

**Paper example:** Figure 3 expresses a FlashAttention schedule using staged shared storage, explicit execution roles, barriers and matrix operations. This is a language illustration, not a complete standalone benchmark. It shows the information the agent controls and the bookkeeping delegated to lowering.

**Reported production example:** TinyGEMM search considers pipeline depth and launch variants, followed by shape-generalization and serving evaluation. The paper reports 18–23% geometric-mean kernel-time reduction over 35 canonical shapes; the separate serving result reaches 7.6% higher throughput at TP1 and is within noise at TP4. Those scopes should remain attached to the numbers. (§5.1.)

## 6. Analyses and feedback

| Feedback | Intended role | Evidence boundary |
| --- | --- | --- |
| Safety and hardware conformance | Reject modeled hazards or unsupported combinations before device evaluation. | Coverage is incomplete. |
| Data consistency and schedule checks | Identify mismatched representations, resources or schedule invariants. | Not unrestricted semantic equivalence. |
| Target-calibrated performance analysis | Rank candidates and identify modeled bottlenecks. | Estimates can disagree with execution. |
| Optimization hints | Suggest changes without necessarily blocking compilation. | Advisory guidance. |
| Output tests and profiling | Assess the executable and guide revisions. | Evidence for the tested contract and conditions. |

The distinguishing interface is feedback tied to a resource, role, operation or stage. The paper permits false positives and negatives and retains runtime evaluation. Timing models are calibrated for B200 and H100; other target coverage must be reported separately. (§3.1; Table 1; Appendices B.5 and C.)

## 7. Correctness and performance assessment

Static legality, numerical correctness and measured performance answer different questions. CAKE checks output agreement against an external reference under a specified numerical contract; it does not supply an Alive2-style refinement proof for arbitrary GPU rewrites.

Single-shape candidates are evaluated under a fixed task and benchmark. A dispatched family additionally needs held-out shapes, boundaries/tails, route overlap/gap and fallback checks. End-to-end improvements are separate evidence from isolated kernel acceleration. (§6.)

These distinctions apply directly to our results: a compiling edit and changed binary are useful observations, but establish neither preserved behavior nor faster execution by themselves.

## 8. Evidence and limitations

The controlled comparison uses one Flash-KMeans `assign` shape on B200, three runs per representation, the same model/scaffold and an 80-million-token budget. Median best speedup versus tuned FlashML is **1.144× for CAKE IR** and **0.928× for direct CUDA/PTX**. Median active evolution time is **1.89 versus 3.73 hours**. These are authors' results for that experiment. They are not a measured saving in compiler-engineer time, GPU-hours or NPU evaluations. (§§4–5; Table 2.)

Representation and compiler assistance are evaluated together; the study does not isolate the contribution of each analysis or compiler-evolution mechanism. The paper also reports production kernels and wider corpus checks, but complete implementation coverage, cost equations and exact runtime prompt assembly cannot be reconstructed from the paper alone.

The reviewed material supports a substantial design reference, not a demonstrated Ascend component. Complete experiment conditions and additional results are retained in [[papers/CAKE]].

## 9. Relevance to AscendNPU-IR

**Candidate adaptations:** explicit scheduling facts, localized diagnostics and a clear distinction between hard checks, estimates and hints.

A bounded comparison could keep our textual editing baseline and add selected compiler facts or an annotated view. Test whether the extra information improves checked findings, feedback recovery or resource use on the same kernels/model/budget. A separate comparison could evaluate structured transforms against file editing where the compiler exposes suitable controls.

A new schedule language or automatic compiler-maintenance loop would be a larger scope decision. Neither follows automatically from the paper. Our main output remains a reproducible improvement opportunity for Ascend engineers; implementing or generalizing a pass can follow later. Related: [[questions/Q09 - Agent prompt construction and information delivery]], [[questions/Q10 - Agent tools and editing constraints]] and [[questions/Q06 - Metrics for assessing LLVM IR and MLIR improvements]].

## 10. Open questions

- Which physical and semantic decisions does our chosen checkpoint expose or hide?
- Which existing Ascend diagnostics can already identify the relevant resource or operation?
- What information would an agent-facing view omit, and how would the agent recover it?
- Can cheap screening reduce evaluation cost without excluding useful candidates?
- Which compiler/harness artifacts can be obtained for more direct implementation study?
- What evidence turns a faster specialized schedule into a reusable compiler opportunity?

## 11. Material for internal discussion

**Distinction to explain:** a language/compiler interface designed for an agent, with separate kernel-search and compiler-evolution workflows.

**Concrete material:** Figure 1 for the two workflows; Figure 3 for explicit schedule decisions; Figure 4 for evidence feeding compiler changes; Table 2 for the controlled result with its baseline and search budget.

**Supported discussion:** whether a more informative editing environment improves our fixed-compiler investigations. **Withhold:** claims that CAKE proves a new IR is necessary, supplies a general GPU equivalence checker, isolates each component's benefit, or establishes Ascend performance/resource savings.

## 12. Sources

- [[attachments/papers/CAKE-2608.12629v1.pdf|User-supplied paper, version 1]]: §§2–4 for the mechanism, §5/Table 2 for controlled results, §6 for generalization, and Appendices A–C for evolution, language and check coverage.
- [Versioned publication](https://arxiv.org/abs/2608.12629v1) and [HTML](https://arxiv.org/html/2608.12629v1).
- [[papers/CAKE]]: detailed paper review and selected upstream checks.
- [[research/CAKE transcript - IR views and feedback]]: a separate AI discussion whose proposals are not paper evidence.
- [[papers/MLIR Transform Dialect]] and [[papers/MLIR Formal Theories]]: additional references; detailed paper reviews remain queued in those notes.
- Other approach reviews: [[research/approaches/TileFoundry]] and [[research/approaches/Hyperloom]].
