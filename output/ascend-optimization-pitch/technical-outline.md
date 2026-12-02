# Ascend Optimization Finder — technical presentation

**Status:** revised draft for technical expert review. 36 editable slides: a title slide, 30 main-talk content slides, an APPENDIX divider and four archived slides. 16:9, English. The original 12-slide draft is preserved.

[Editable PowerPoint](ascend-optimization-technical.pptx) · [PDF exported from the PowerPoint](ascend-optimization-technical.pdf) · [Authoring source](authoring/technical-deck.mjs)

The motivation concerns the behavior of the current matching implementation, pass placement and missing transformations. There is no claim that pattern-based engines inherently cannot cover useful sequences. The search now explicitly includes new transformation opportunities and alternative ordering/placement of existing passes, separately and together.

A fixed baseline kernel/pipeline is compared with deliberately identified kernel/pipeline variants. The arithmetic family emphasizes range and precision tracking after casts. Memory rewrites are flagged as a possible cross-pass definedness study whose scope depends on semantic coverage, rather than a simple guaranteed local win.

The shared experiment format links kernel permutations, pipeline variants, cases, executions, evidence and LLM-produced reports. An unfinished investigation must be able to continue in another compatible environment while retaining state, provenance and budgets. These are proposed requirements. Exact schemas, permitted pass edits, concrete adapters and reuse rules remain to be designed and tested.

## Visual sources

The exact full titles accompany simplified editable summaries of **LPO Figure 2 / Algorithm 1** and **PRAGMA Figures 1–2**. Their workflows motivate search/checking/feedback responsibilities. Joint Ascend pipeline search and portable records are our project design, not results established by those papers.

The MLIR case adapts LPO Figure 4(c,f). All slide text, code, tables and diagrams remain editable. No Ascend missed-optimization example, checker coverage, pipeline change or resource saving is claimed as demonstrated.

## Research agenda and implementation contracts

| Subject | Concrete starting point / required comparison |
| --- | --- |
| Pass and rewrite search | Scoped MLIR textual pipeline edits and IR alternatives. Compare ordering-only, rewrite-only and combined candidates against a recorded control. |
| [Improvement metrics](../../questions/Q06%20-%20Metrics%20for%20assessing%20LLVM%20IR%20and%20MLIR%20improvements.md) | MLIR operation statistics, logical access/byte estimates, LLVM TTI, llvm-mca and Ascend msProf. Establish relevance, coverage and collection cost. |
| [Compilation and validation](../../questions/Q08%20-%20Compilation%20continuation%20and%20validation%20routes.md) | MLIR verification, Alive2, MLIR-TV, xdsl-smt and execution comparison. Establish compatible route and cross-pass semantic coverage. |
| [Agent context](../../questions/Q09%20-%20Agent%20prompt%20construction%20and%20information%20delivery.md) | Public Codex, Claude Code and OpenCode materials, SQL-agent workflow and PaperQA prompts. Compare direct references, retrieval and added analyses. |
| [Agent tools](../../questions/Q10%20-%20Agent%20tools%20and%20editing%20constraints.md) | File edits / diagnostics, operation-aware edits and pipeline controls. Compare validity, reachable changes and cost. |
| [Discovery](../../questions/Q07%20-%20Initial%20classifiers%20and%20code%20classification%20scheme.md) | Supplied range, prompted selection, use-def/effect scans and available cost/profile estimates. |
| [Feedback studies](../../framework/planning/research-backlog.md) | LPO diagnostics/counterexamples and PRAGMA profiles/history as concrete references. |
| [Common records and continuation](../../framework/planning/experiment-contract.md) | Versioned kernel/pipeline/case/trial/execution/evidence/report records. Resolve new environment bindings, preserve compatible completed work and resume pending operations. |

The MVP is a bounded integration, not exhaustive pipeline enumeration or a general UB planner. A fixed-pipeline IR baseline remains a valid initial slice. Broader ordering search requires exposed, supported pass controls.

## Narrative and section order

| Slides | Role in the technical argument |
| --- | --- |
| 1 | Title and experimental-project context. |
| 2-5 | Establish missed optimizations, current practices, investigation effort and the proposition. |
| 6 | Existing LPO/PRAGMA workflow starting points. |
| 7-9 | Compare CAKE, TileFoundry and Hyperloom: scope, evidence and proposed Ascend experiments. |
| 10 | Intended usage scenarios. |
| 11-13 | Show the MLIR example, one complete illustrative investigation and its configuration boundaries. |
| 14 | Explain architecture after the audience understands an experiment and its expected result. |
| 15 | Introduce baseline decisions and possible follow-up comparisons. |
| 16-25 | Develop all seven research directions in agenda order, without storage or replay interruptions. |
| 26-28 | Explain shared experiment records, finding replay and continuation in another environment. |
| 29-31 | Present implementation stages, primary risks and feasibility-first evaluation. |
| 32-36 | Appendix divider and four retained earlier slides. |

**Numbering:** the denominator counts only the 31 slides before APPENDIX, including the title slide. The title and divider have no visible counter. Appendix slides keep physical position numerators, displaying 33 / 31 through 36 / 31.

The initial slice remains a bounded supplied-input investigation. Corpus and nightly discovery are intended applications; the ordering does not add them all to the MVP. A useful baseline experiment comes before comparative refinement studies.

## Research slide coverage

Every direction on the agenda, now slide 15, has dedicated main-talk coverage in the established order. These slides state proposed approaches and comparisons, not demonstrated Ascend results.

| Research direction | Dedicated main-talk slides | Supporting material |
| --- | --- | --- |
| Pass / rewrite search | 16 — Pass and rewrite search | 17 — transformation families; 11-12 — worked example and expected finding. |
| Improvement metrics | 18 — Metric research | 19 — checkpoint compatibility; 8-9 — analysis references and proposed screening comparison. |
| Compilation / checks | 19 — Compilation checkpoints; 20 — Validation research | 12-13 — experiment and acceptance boundaries. |
| Agent context | 22 — Agent context research | 21 — required dialect knowledge; 12-13 — case settings; 8-9 — compiler feedback references. |
| Agent tools | 23 — Agent tools and editing constraints | 13 — configured editing boundaries. |
| Region discovery | 24 — Region discovery and selection | 17 — provisional transformation families. |
| Feedback / policy | 25 — Feedback and search policy | 26 — records; 28 — continuation; 34 — retained recovery detail; 8-9 — Hyperloom reference. |

The research block ends before shared experiment engineering begins. Records, replay, continuation, implementation stages, risks and evaluation support the studies without replacing their dedicated explanations. Appendix slides do not count toward required main-talk coverage or the numbering total.

## Slide guide

### 01 — Finding missed compiler optimizations

**On-slide structure:** A navy title slide with native editable typography. It names Ascend Optimization Finder, the AscendNPU-IR target, systematic discovery and verification of findings, and the internal technical review context.

The cover introduces the experimental proposal. It does not assert implemented capabilities or demonstrated Ascend results. It counts toward the main-deck total.

### 02 — Compilers miss useful optimizations

**On-slide structure:** A native editable dependency pipeline replaces the premise paragraph. A legal rewrite can fail to match, leaving the form needed by a later transformation absent. The three columns restore the full explanations under Pattern recognition, Pass placement / ordering and Missing transformations. The dependency caption is removed. The footer is removed. The lower area contains a documented LLVM clamp excerpt with the observed four-operation sequence and an equivalent three-operation form.

The dependency pipeline is schematic. Pattern matching and legality are distinct, and a later pass may run without applying the dependent rewrite. The LLVM excerpt is a real reported example from Figure 1(b,c), with SSA names renamed and calls reflowed. It is not an Ascend finding, and the schematic is not asserted as that case's diagnosed cause. The instruction counts describe the excerpt, not measured runtime speedups. The paper's method is introduced later in the talk.

**Source basis:** LPO §2.2 / Figure 1(b,c), https://arxiv.org/abs/2508.16125v2. Detailed attribution and conditions remain in speaker notes.

### 03 — How performance work starts in AscendNPU-IR

**On-slide structure:** The table names four entry points into performance work. It retains the “Trigger and engineering work” header. Regression testing aims to protect upstream against deterioration relative to a baseline, without asserting a guaranteed pre-integration test position. Kernel investigation includes profiling where feasible. Optimization epics describe proactive improvements to related compiler optimizations, with vectorization and redundant-check elimination as illustrative examples. Internal questions about task selection are omitted from the slide. The gap statement is a single inline paragraph centered horizontally and vertically in its band, with “The gap:” in blue and bold and the remainder in normal navy text.

The entries can overlap: a test can lead to a ticket, a kernel task or an epic. The presentation wording follows the project owner's review. Supporting workflow notes remain a partial account; removing an on-slide qualifier does not establish answers to the outstanding workflow questions.

**Source basis:** Current practices and uncertainties; project-owner slide review, 2026-11-12.

### 04 — [REWORK] Engineer time in optimization discovery

**On-slide structure:** The iterative human investigation flow remains above four flat rows explaining the sources of discovery effort. The rows match the Proposition slide: blue bold headings on the left, plain descriptions on the right, thin horizontal separators and vertically centred text.

**Locating a promising opportunity** — Which parts of the generated code might admit a useful improvement, among many ordinary or already well-optimized sequences?

**Constructing a better alternative** — Which equivalent IR form or pass arrangement could avoid the suspected inefficiency, using information available to the compiler?

**Following the effect through compilation** — Does the alternative produce a useful downstream difference, or does later compilation erase its benefit or introduce another cost?

**Navigating unsuccessful hypotheses** — When an attempt fails, what should be changed or investigated next, and when is further investigation no longer worthwhile?

The central effort is finding a useful alternative when none has been supplied. A suspected inefficiency must be connected to an equivalent alternative using facts available to the compiler, then evaluated through the downstream pipeline. Failed hypotheses still require choosing a next direction or deciding to stop.

LLMs can already assist with this work. The proposed framework aims to make the assistance operate as a sustained, bounded search using configured tools and evidence. Engineers supply the applicable assumptions and evaluation policy in the MVP. The rows describe the broader human effort without promising to replace every engineering decision.

### 05 — Proposition

**Goal:** Build an LLM-assisted framework for systematic discovery of missed optimizations in AscendNPU-IR and verification of findings.

**On-slide structure:** Three objectives replace the input/comparison/output contract while retaining the flat three-row layout:

- **Explore optimization opportunities** — search alternative IR forms and pass arrangements in existing AscendNPU-IR kernels.
- **Establish reliable acceptance criteria** — determine how to check correctness and demonstrate improvement.
- **Offload recurring investigation work** — automate experiments and produce reproducible findings for compiler engineers.

These are intended capabilities, not achieved results. Verification coverage and expert effort savings remain to be evaluated. Implementation stages and detailed architecture belong to later slides.

### 06 — Two paper workflows inform the experiment

**On-slide structure:** Two editable pipeline summaries with full paper titles. LPO retains extraction, LLM proposal, LLVM optimization, improvement screening, Alive2 refinement and the compiler-error/counterexample repair path. The original sequence is the reference for both checks. PRAGMA retains Coder, Verifier, Profiler and Conductor, with a distinct failure path that bypasses profiling and a guidance path back to Coder.

**Deliberate simplification:** Extraction internals, prompt contents, retry limits, profiler product names and documentation inputs stay in the notes. PRAGMA's output comparisons provide empirical evidence; LPO's Alive2 check is a refinement check. The summaries preserve this distinction.

**Sources:** LPO Figure 2, Algorithm 1 and §§3.2–3.3; PRAGMA Figures 1–2 and §III-C.

The closing bridge states the transferable proposal/checking/feedback structure and the open Ascend dialect, route and evidence work. It connects the paper summaries to the proposed investigation without claiming their semantics or tools transfer unchanged.

### 07 — Optimization scope and agent responsibilities

An editable table compares the optimization object, agent edits, system support and output of CAKE, TileFoundry and Hyperloom. It distinguishes CAKE's own compiler-evolution workflow from workload implementation and integrated serving optimization. The closing band preserves corpus testing and human merge gates for CAKE tooling changes.

**Source basis:** CAKE §§2–3/7 and Figures 1/3/4; pinned TileFoundry workflow/runtime/analysis contracts; pinned Hyperloom runtime/kernel contracts. Detailed URLs and claim mappings are in the speaker notes and [comparison evidence](authoring/approach-comparison-evidence.md).

### 08 — Search guidance and acceptance evidence

Three aligned columns distinguish guidance, checking and a concrete source example. CAKE shows three editable lines from Figure 3. TileFoundry uses the rejected fused-GDN campaign case. Hyperloom uses the credited hybrid-attention KV-pool change in SGLang PR #45295. The examples are not matched performance experiments, and no cross-tool speedup ranking is shown.

**Source basis:** CAKE Figure 3/Table 1 and its stated check limits; TileFoundry analysis/runtime contracts and campaign §8; Hyperloom TraceLens/runtime contracts and the upstream PR. The paper example and reported campaign outcomes have not been reproduced by us.

### 09 — Experiments to evaluate in AscendNPU-IR

An editable table proposes localized-feedback, cheap-screening and recorded-state comparisons against direct IR editing. It names reference mechanisms and controlled comparisons, not achieved benefits or selected architecture. Engineer-rejection suppression is our extension to investigate. Compiler-source evolution stays separate future scope.

**Source basis:** the preceding source mechanisms. The Ascend comparisons are our proposals, with kernel/model/budget/compiler/checking controls described in the notes. Evidence and prerequisites remain open.

### 10 — Usage scenarios

**On-slide structure:** Five concise rows: investigate one kernel, search a corpus on demand, run nightly discovery, test an optimization hypothesis, and continue from host to NPU. All text and separators remain native editable PowerPoint objects.

The slide introduces the intended uses before the architecture. A kernel investigation can receive varying amounts of guidance. Nightly CI makes discovery routine without per-kernel annotations. Host-to-NPU continuation preserves the same snapshot and can use runtime as the later metric. Interface design and automation choices follow manual workflow exploration; the slide does not select a CLI or imply implemented capabilities.

**Sources:** [[usage-scenarios/README|Usage scenario index]] and the linked US01, US02, US03, US04 and US06 discussion drafts.

### 11 — MLIR case — redundant NaN handling

**On-slide structure:** Original and rewritten MLIR, highlighted removed operations and NaN/ordinary-value reasoning.

This is an illustrative MLIR adaptation of LPO Figure 4(c)/(f). It assumes that the shown equality is the observed result, and that no other use requires retaining the sanitizing value. For NaN, the original selects zero and compares it with one; the candidate ordered equality is also false. For ordinary values both compare x with one. The arith rewrite and subsequent Ascend output have not been exercised locally.

**Source basis:** LPO §4.3 / Fig. 4(c,f): https://arxiv.org/abs/2508.16125v2; Candidate optimization families

### 12 — One investigation and its expected finding

**On-slide structure:** A concrete walkthrough ties the preceding MLIR rewrite to supplied input, candidate IR, paired evaluation, acceptance and the exported finding. The table names the evidence retained at each stage.

For this illustrative trial, hold the original reference, compiler build and pipeline fixed. Continue both variants along the selected routes, run required behavior checks and collect the same metric. Failed, unsupported and inconclusive required evidence remains in the experiment history. A finding contains original/candidate IR, applicability conditions, check coverage, paired metric values and delta, and an exercised replay recipe.

The excerpt is an illustration, not a measured Ascend finding. A shorter excerpt does not establish that a difference survives compilation. The early scope statement identifies one supplied kernel/IR as the initial search slice and corpus/nightly discovery as intended engine applications. It does not add all usage modes to the MVP.

**Source basis:** LPO Figure 4(c,f), adapted to MLIR; Framework design sections 2.1, 2.4 and 2.6; implementation stages and evaluation protocol.

### 13 — [REWORK] Constraints resolve into an explicit experiment profile

**On-slide structure:** IR edit scope and allowed pass changes are separate controls. The baseline remains fixed; invalid prerequisites and unsupported continuation remain visible.

Request resolution must establish a jointly supported route before search. The profile records scope, numeric assumptions, evidence requirements and budgets. Agent-proposed assumptions remain unresolved until established by checking or review. Compiler, pipeline, artifact, policy, input and environment identities determine reuse. Different hardware or measurement settings invalidate direct reuse of timing evidence.

**Source basis:** Framework design §§2.1 and 2.4; Metrics study; Compilation and validation study

### 14 — [REWORK] Proposed framework architecture

**On-slide structure:** Twelve module names and essential payload/feedback labels. Responsibility descriptions, checking outcomes, comparison conditions and state requirements remain in the speaker notes and detailed contracts below. Module boundaries are proposed; the comparison and feedback connections remain intact.

| Module | Responsibility |
| --- | --- |
| Request resolver | Snapshot input and resolve scope, checks, objective, compilation profiles and limits. |
| Region selector | Use the supplied region or selected classifiers to establish the next investigation scope. |
| Context builder | Combine dialect semantics/examples, task settings, history and diagnostics. |
| Agent harness | Expose scoped file/edit tools, invoke the IR-editing LLM and capture its candidate. |
| Pass planner | Supply the baseline pipeline or bounded variants of existing passes/options in a fixed compiler build. |
| Trial assembler | Check actual editing scope and bind region, original/candidate IR, pass plans, case and fixed baseline into the comparison. |
| Compiler runner | Execute the bound comparison and supply comparable original/candidate checkpoints or runnable artifacts plus diagnostics. |
| Behavior checker | Report passed, failed or inconclusive checks and the evidence/coverage actually obtained. |
| Metric evaluator | Compare baseline and candidate using the configured static or runtime protocol. |
| Feedback builder | Combine compiler/check diagnostics, metric comparisons and history into feedback for another task. |
| Investigation controller | Coordinate dispatch, budgets, eligibility and next actions while delegating substantive work to the other modules. |
| Finding exporter | Retain IR and pass variants, conditions, evidence, metric delta and the exercised replay recipe. |

Blue arrows carry code, context, artifacts and evidence. The editing agent submits candidate IR only through the trial assembler. The compiler runner produces the bound artifact pair consumed by checking and measurement; the outward arrow and compiler-output label make that ownership explicit. Checking and metric results now pass directly down to the feedback builder, which sends feedback to the investigation controller. Compiler diagnostics can bypass downstream evaluation. The two evaluation branches describe data dependencies, not mandatory concurrency or a universal order.

Amber paths dispatch alternative next actions from the same controller: retry or advance a region, or request another permitted pass plan. Their priority, allocation and stopping strategy remain search-policy work; the diagram does not prescribe exhausting all pass variants before moving to another region. Shared persistent state records the explored region/IR/pass/case combinations, reusable candidates, outcomes, decisions, budgets and pending work. All modules read and write their relevant state through this layer and restore compatible progress on continuation.

The green export branch still requires scope admission, successful compilation, required checks, improvement and complete replay material under the selected policy. Inconclusive or unsupported required evidence remains an unresolved attempt, retained in the experiment history rather than accepted as a finding. Passing selected tests reports their coverage and does not become an unconditional proof.

Exports preserve both IR and pass variants so rewrite-only, pass-only and joint comparisons remain distinguishable. Those observations do not automatically establish whether the cause is an absent transformation, a missed trigger, pass ordering or a deliberate tradeoff. Root-cause diagnosis remains follow-up work.

**Source basis:** [[questions/H03 - What is new in our approach|Framework design §§2.1-2.6]]; [[framework/planning/experiment-contract|Experiment contract]]; [[research/LPO and PRAGMA - Workflow and diagram analysis|Detailed paper review]]; LPO Figure 2 and Algorithms 1-2; PRAGMA Figures 1-2 and §III; [candidate pass backend](https://github.com/Ascend/AscendNPU-IR/blob/master/bishengir/tools/bishengir-opt/bishengir-opt.cpp). Ascend integration, module algorithms and checking/metric coverage remain open work. The older slide remains in the [architecture backup](backups/2026-11-13-slide-07-e237cab/README.md).

### 15 — Research directions and concrete starting points

**On-slide structure:** The agenda adds rewrite-only, pipeline-only and joint studies alongside the existing metrics, validation, harness, tool, selection and feedback studies.

The studies remain open. New pass-ordering work compares fixed-pipeline IR rewrites, existing-pass pipeline variants and their combinations. A shared experiment format and continuation across environments are implementation requirements, with exact schemas and compatible execution bindings to design. Advanced selectors, richer context, tools and feedback policies remain comparisons after the baseline.

**Source basis:** Framework research agenda; experiment records and continuation design; Project-owner clarification, 2026-11-11

The agenda footer distinguishes resolving baseline routes, checks and a metric from later comparisons of richer editing, selection or feedback methods. These are possible studies, not a promise to compare every alternative during the initial project.

### 16 — [REWORK] Pass and rewrite search

**Research direction:** Pass / rewrite search.

**On-slide structure:** A native comparison matrix separates the fixed original-IR/baseline-pipeline reference from ordering-only, rewrite-only and combined alternatives. The study compares useful findings and resource use under the same declared budget.

The editing agent supplies IR alternatives; the framework pass planner explores a bounded supported set of existing pass sequences/options in a fixed compiler build. This does not require modifying or rebuilding the compiler. Pass nesting, prerequisites and Ascend driver controls remain to establish. The comparison is proposed, not a demonstrated result or a requirement to enumerate every combination. Combined success does not by itself diagnose why the compiler missed an optimization.

**Source basis:** [Experiment contract](../../framework/planning/experiment-contract.md); [MLIR pass infrastructure](https://mlir.llvm.org/docs/PassManagement/). LPO and PRAGMA motivate the proposal/check/feedback responsibilities, not the proposed Ascend search comparison.

### 17 — Candidate transformations and applicability conditions

**On-slide structure:** Value ranges and precision through casts, predicates, cross-pass memory/UB concerns, vectorization, reduction, layout and explicit pass-ordering opportunities.

The arithmetic family focuses on tracking ranges and precision through casts, rather than only removing a clamp. Memory-access rewrites may require cross-pass reasoning about bounds, alignment, definedness and lowering assumptions. Keep these as a later/high-complexity study until the selected checking route covers them; this is not a commitment to a general UB planner. Pass placement and ordering are an explicit family alongside direct IR rewrites. The paper examples motivate cases but do not establish Ascend defects.

**Source basis:** Candidate optimization families; project-owner clarification, 2026-11-11; LPO §4.3: https://arxiv.org/abs/2508.16125v2; PRAGMA §IV-D: https://arxiv.org/abs/2511.06345v2; LLVM definedness and loads: https://llvm.org/docs/UndefinedBehavior.html https://llvm.org/docs/LangRef.html#load-instruction

### 18 — [REWORK] Metric research: concrete indicators and tools

**On-slide structure:** Operation counts, logical memory estimates, LLVM target cost estimates and Ascend profiling, with resource needs and interpretation limits.

Structural counts and logical-memory estimates are cheap screening candidates. MLIR print-op-stats provides operation counts, not a performance guarantee. LLVM TargetTransformInfo exposes target-dependent IR costs; llvm-mca estimates supported CPU assembly using scheduling models. Neither establishes an Ascend NPU model. Ascend documentation describes msProf / msprof op for operator profiling. Its local availability, permissions, artifacts and relevant counters must still be checked. Compare indicator rankings against later code or execution when feasible.

**Source basis:** MLIR op statistics: https://mlir.llvm.org/docs/Passes/#-print-op-stats; LLVM TargetTransformInfo: https://llvm.org/doxygen/classllvm_1_1TargetTransformInfo.html; llvm-mca: https://www.llvm.org/docs/CommandGuide/llvm-mca.html; Ascend msProf: https://www.hiascend.com/doc_center/source/en/CANNCommunityEdition/850/devaids/optool/atlasopdev_16_0082.html; LPO interestingness: https://arxiv.org/abs/2508.16125v2

### 19 — [REWORK] Compilation checkpoints determine route compatibility

**On-slide structure:** Each baseline/candidate route records its pipeline, input/check/metric checkpoints and hard stops. A deliberately different pass order is an experiment variable.

This is an illustrative route diagram, not a claim that Ascend accepts the depicted checkpoints. Compilation and validation study must establish input state restoration, prerequisite passes and exact output boundaries. A metric observation may occur earlier than the artifact consumed by execution validation. An explicit stop before the required lowering makes that runtime policy incompatible. Record the exact compiler version, pass sequence/options, metadata, target and required resources for each demonstrated route. A pipeline candidate may differ intentionally from the baseline, while preserving agreed comparison conditions.

**Source basis:** Framework design §2.4; Compilation and validation study; Metrics study

### 20 — Validation research: LLVM and MLIR starting points

**On-slide structure:** MLIR verification, Alive2, MLIR-TV, xdsl-smt and execution comparison, with their different inputs, evidence and open coverage questions.

The tools below offer different kinds of evidence and are not interchangeable. MLIR verification checks IR invariants. Alive2 checks LLVM refinement. MLIR-TV and xdsl-smt supply semantic checking for supported MLIR/xDSL subsets. Their exact operation, control-flow, memory and floating-point coverage must be probed before use. Translating custom Ascend operations into a supported representation creates an additional semantic obligation. Execution compares only the selected observable results on recorded cases.

**Source basis:** MLIR tool: https://mlir.llvm.org/docs/Tutorials/MlirOpt/; Alive2: https://github.com/AliveToolkit/alive2; MLIR-TV: https://github.com/aqjune/mlir-tv; xdsl-smt: https://github.com/opencompl/xdsl-smt; Framework compilation and validation contract

### 21 — Dialect knowledge for the editing agent

**Research direction:** Agent context, supporting the harness/context comparison that follows.

**On-slide structure:** Four flat rows separate semantic reference material, case context, delivery/trace requirements and comparative context experiments. The investigation request interface now belongs with the early walkthrough and constraints.

The starting context includes supplied IR and versioned operation/type/attribute semantics, effects, numeric behavior and relevant target constraints. Bind it to surrounding uses, observable results, compilation stage and established assumptions. Retain the supplied/retrieved material and expose unknown semantics. Direct reference delivery is the baseline; retrieval and targeted analyses remain comparative refinements. This is a requirement and proposed design, not a claim that Ascend dialect support is complete.

**Source basis:** [Agent context question](../../questions/Q09%20-%20Agent%20prompt%20construction%20and%20information%20delivery.md); Framework design sections 2.1-2.3; MVP dialect knowledge task.

### 22 — [REWORK] Agent context research: public harness starting points

**On-slide structure:** Five public harness references and the specific prompt/context mechanisms to study, followed by a controlled comparison plan.

Inspect published prompts and message-assembly mechanisms, rather than assuming access to complete proprietary system prompts. The Codex guide is a model-specific published example, Claude Code documents custom subagent instructions, and OpenCode documents configurable agents. SQL agents and PaperQA provide specialist examples for retrieval and evidence handling. These are study references, not a decision to adopt a product or multi-agent topology. Pin source versions before comparative experiments.

**Source basis:** Codex: https://developers.openai.com/cookbook/examples/gpt-5/codex_prompting_guide; Claude Code: https://code.claude.com/docs/en/sub-agents; OpenCode: https://opencode.ai/docs/agents/; LangChain SQL agent: https://docs.langchain.com/oss/python/langchain/sql-agent; PaperQA prompts: https://github.com/Future-House/paper-qa/blob/main/src/paperqa/prompts.py

### 23 — Agent tools and editing constraints

**Research direction:** Agent tools.

**On-slide structure:** A comparison table covers replacement text, editing a working copy, a possible operation-aware editor and optional analysis/check requests. It names concrete starting points and the evidence required to compare them.

Ordinary editing of a scoped working copy is the proposed MVP baseline. LPO's model returns replacement IR while its framework applies and checks it; this is a reference interaction, not evidence that its model invokes compiler or verifier tools. MLIR PatternRewriter is a possible building block for a structured editor, not an existing agent editor or a correctness proof. Restrictions can improve structural validity while excluding useful transformations, so comparisons must retain coverage and adapter cost as well as valid-proposal counts.

Keep model, context, cases, checks and total budgets comparable; vary one capability at a time. The agent edits IR. Framework scheduling, evidence acceptance and pass planning retain their agreed owners. Additional tools and restrictions remain unselected.

**Source basis:** [Agent tools question](../../questions/Q10%20-%20Agent%20tools%20and%20editing%20constraints.md); [detailed LPO interaction review](../../research/LPO%20and%20PRAGMA%20-%20Workflow%20and%20diagram%20analysis.md); [MLIR PatternRewriter](https://mlir.llvm.org/docs/PatternRewriter/).

### 24 — [REWORK] Region discovery and selection

**Research direction:** Region discovery.

**On-slide structure:** Four approaches: engineer-supplied scope, prompted agent selection, static selectors and cost/profile ranking. Each has an explicit study role or open question, followed by a common comparison protocol.

Engineer-specified scope bypasses discovery and is a guided control with annotation effort to account for. Prompted review of supplied IR is the initial automatic baseline, without prerequisite static analysis. MLIR traversal, use-def/effect queries and provisional transformation families provide starting points for static selectors; useful Ascend coverage remains unestablished. Cost/profile ranking must justify its collection overhead.

Compare useful findings per shared budget, selection overhead and category coverage on the same corpus while fixing the downstream rewrite/check policy. Coverage of code categories is distinct from the mechanism that selects regions. Do not claim measured recall without an independently established reference set. The initial classifiers and shared classification scheme remain open.

**Source basis:** [Classifier and classification question](../../questions/Q07%20-%20Initial%20classifiers%20and%20code%20classification%20scheme.md); [MLIR IR traversal](https://mlir.llvm.org/docs/Tutorials/UnderstandingTheIRStructure/); [MLIR effects and speculation](https://mlir.llvm.org/docs/Rationale/SideEffectsAndSpeculation/).

### 25 — [REWORK] Feedback and search policy

**Research direction:** Feedback / policy.

**On-slide structure:** Four research choices: feedback detail, history selection, budget allocation and stopping. Each names alternatives to compare and the evidence to retain. A separate band states the proposed baseline.

The baseline continues the same conversation with structured outcomes, compares candidates with the fixed original and stops at the first qualifying finding or a configured limit. Compare individual changes under comparable model, cases, checks, context, objective and total budgets. LPO's bounded repair and PRAGMA's profile/history feedback are starting points; they do not establish a preferred Ascend policy.

The framework owns dispatch, acceptance and resource limits. Separate infrastructure failures and unsupported checks from rejected IR. Persist feedback and decisions for continuation. The previous combined feedback/recovery slide is retained in the appendix; shared records and cross-environment continuation remain part of the main talk.

**Source basis:** [Framework design section 2.5](../../questions/H03%20-%20What%20is%20new%20in%20our%20approach.md); [LPO and PRAGMA workflow review](../../research/LPO%20and%20PRAGMA%20-%20Workflow%20and%20diagram%20analysis.md); LPO Figure 2 / Algorithm 1 and PRAGMA Figures 1-2 / section III.

### 26 — A common experiment format joins variants and evidence

**On-slide structure:** Kernel, pipeline and case IDs join into a trial. Versioned records link per-environment executions, evidence and LLM-produced reports through stable identities.

The proposed storage contract covers whole investigations, not only successful findings. Kernel variants, pipeline variants and workload/configuration cases have stable IDs. A trial joins these with the compiler, checking policy and evaluator recipe. Each execution links its actual environment identity; changed trial semantics create a new linked trial rather than mutating old evidence. Typed check results, raw metric samples, usage, messages, tool outputs and agent-produced reports link to the exact trial. Proposed JSON/JSONL filenames illustrate the format; schema details and version migration remain design work. Private model reasoning is not an assumed artifact.

**Source basis:** Proposed experiment records and continuation design; Framework design persistence / replay contracts

### 27 — The finding is a replayable experiment

**On-slide structure:** The finding bundle points back to its trial and saved baseline/candidate recipes, preserving variant, pipeline and report provenance.

Initial comparison and replay use the same versioned execution recipe. A finding links to the experiment, trial, kernel variants, pipeline variants, results and agent reports that produced it. The saved bundle includes code, case material, manifest and environment bindings. A finding replay repeats a saved comparison independently of the generating worker. Resuming an ongoing experiment in another environment additionally restores pending work and the agent context. Replay produces new evidence and preserves original observations. Interrupted export can be regenerated from durable records. The command shown is a proposed interface.

**Source basis:** Framework design §§2.4 and 2.6; Evaluation protocol

### 28 — Continue the same experiment in another environment

**On-slide structure:** A portable experiment record moves from host preparation to an NPU environment. Binding resolution, progress/agent recovery, reuse decisions and new paired measurements are explicit.

Experiment continuation is distinct from replaying a completed finding. A host environment may prepare variants or perform cheap checks, while an NPU lab resolves compatible tool/runtime/data bindings and continues pending work. The portable record includes artifacts, operation state, budget usage and model-visible context/reports. Restore a harness session if supported; otherwise reconstruct it. Reuse only compatible completed operations and append new environment-specific results. Changed hardware or measurement conditions require a new paired baseline/candidate measurement. This is a proposed capability, not an implemented scheduler.

**Source basis:** Proposed experiment records and continuation design; Framework design recovery contract

### 29 — MVP scope and implementation stages

**On-slide structure:** The staged plan includes common variant/trial/report records and continuation of pending work across environments. Pass search is bounded by demonstrated integration.

The MVP target remains month 4 in a six-month horizon, assuming one developer, part-time compiler support and required environment access. The baseline includes dialect knowledge, common experiment records, durable state, relocation of pending work and finding replay. Pass-order exploration uses a bounded supported set after pipeline feasibility checks; no general pass synthesizer or UB planner is promised. Month 5 evaluates it. Month 6 selects one refinement supported by those observations.

**Source basis:** Resource outline; Implementation stages; MVP dialect knowledge task; implementation backlog

### 30 — Primary risks concern finding yield and integration effort

**On-slide structure:** Finding yield and integration effort as primary risks, alongside expert effort and evidence quality.

Risk assessment orders the risks by severity and puts useful finding yield first, integration costs second. Their probability remains unknown. Expert-effort savings and evidence quality are additional concerns considered manageable by the project owner, with provisional assessments.

**Source basis:** Risk assessment; Evaluation protocol

### 31 — Pilot success and follow-up studies

**On-slide structure:** Initial feasibility has the primary visual emphasis: a useful real Ascend finding, replay/continuation and observed investigation cost. A separate subordinate section places one controlled refinement after baseline feasibility.

The MVP target remains at least one real case worth compiler engineer investigation, with conditions, checking evidence and observed improvement. Use held-out cases separate from development; agree usefulness criteria, budgets and repeat counts in advance. Report rejected, duplicate, unsupported and inconclusive outcomes. Exercise replay and compatible continuation, retaining provenance and budgets. Record preparation/review effort, integration work and model/host/NPU use; a comparable engineer workflow is required to claim expert-effort savings.

Subsequent studies compare one selected refinement under matched cases, model, context, checks, objective and shared resource limits. Extending the project depends on finding quality, reproducibility and observed costs. The slide does not invent a new numeric cost or yield threshold. The earlier refinement-comparison diagram remains in the appendix.

**Source basis:** [Evaluation protocol](../../questions/H08%20-%20How%20will%20we%20check%20success.md); [Implementation stages](../../questions/H07%20-%20How%20long%20will%20it%20take.md); resource/risk assessments and planned comparison studies.

## Appendix

Removed or replaced slides remain after the unnumbered divider. Their content and notes are retained for reference; they are excluded from the numbering denominator.

### 32 — APPENDIX

An unnumbered divider containing only the centered word **APPENDIX**.

### 33 — Search combines kernel variants and pass pipelines

**Archive status:** Former main-talk slide 9, moved here on 2026-11-15. Its content and speaker notes are retained for reference.

**On-slide structure:** An editable two-input diagram joins kernel and pipeline variants into trials. The comparison table separates fixed baseline, ordering-only, rewrite-only and combined effects.

Treat the baseline kernel and pipeline as the fixed control. Candidate dimensions include kernel/IR rewrites, permitted existing-pass sequences/options and case configurations. This diagram is illustrative and does not claim the named relative order improves Ascend. Pass dependencies, nesting, analysis invalidation and available pipeline entry points must be checked. The product of dimensions defines the search space, not a requirement to enumerate it exhaustively.

**Source basis:** Project-owner clarification, 2026-11-11; MLIR pass pipelines and analysis management: https://mlir.llvm.org/docs/PassManagement/

### 34 — Feedback, stopping rules and crash recovery

**Archive status:** Former main-talk slide 17, replaced by the focused Feedback and search policy study on 2026-11-15. The original content and notes remain intact; persistence and recovery remain framework requirements.

**On-slide structure:** Typed feedback outcomes and durable operations with restart reconciliation and retained budgets.

The default is same-session feedback, each candidate kernel/pipeline combination compared to the fixed baseline, stopping at the first qualifying result or a resource limit. Infrastructure retry is separate from candidate repair. Before each operation, persist intent and reserve budget. Retain complete evidence before marking completion. On restart, reuse completed applicable work and reconcile uncertain external jobs by identifiers or retrievable outputs. Preserve already spent budget and best eligible results. Exact model-response replay is unnecessary.

**Source basis:** Framework design §2.5; Agent context study

### 35 — Request resolution and dialect knowledge delivery

**Archive status:** Former mixed request/context slide 15, split on 2026-11-16. Input and acceptance boundaries appear on slides 12-13; dialect delivery appears on slide 21. The original content and notes are retained.

**On-slide structure:** Request fields include permitted pipeline variants alongside the input, policy, metric and limits. Dialect references remain a required information-delivery task.

The input and configuration fields are based on Framework design §2.1. The YAML-like view is an interface illustration, with profile names awaiting selection. The baseline pipeline and permitted candidate pipeline space are explicit. The concrete dialect support task is part of MVP. Provide versioned authoritative operation/type/attribute semantics and representative examples as context or readable files. Capture information actually supplied or retrieved and report unknown semantics. Agent context study evaluates richer instruction and retrieval methods; Agent tools study evaluates tools and editing restrictions.

**Source basis:** Framework design §§2.1–2.3; Agent context study; Agent tools study; MVP dialect knowledge task

### 36 — Evaluation protocol and controlled refinement studies

**Archive status:** Former evaluation slide 26, retained on 2026-11-16. Slide 31 now leads with initial feasibility and makes refinement studies conditional; this original comparison diagram remains available for detail.

**On-slide structure:** The protocol tests useful findings, replay and cross-environment continuation while preserving provenance and rerunning incompatible measurements.

The proposed MVP target is at least one real replayable finding worth engineer investigation. Main evaluation uses representative held-out cases, separate from development. Agree usefulness criteria, limits and repeat counts in advance. Report every kernel/pipeline/case trial, including duplicates, rejected, unsupported and inconclusive outcomes. Test that a checkpointed ongoing experiment can resume in a second declared environment, preserving completed compatible work, reports, budgets and unresolved operations. Controlled refinement studies change one component while keeping cases, model, checks, objective and relevant budgets comparable. A comparable engineer workflow is needed to claim expert-effort saving.

**Source basis:** Evaluation protocol; research backlog planned comparison studies

## Primary references for the starting points

**Checked 2026-11-11.** These checks identify public materials and narrow capabilities. They do not establish suitability for AscendNPU-IR. Pin documentation versions or repository commits before detailed comparisons.

| Reference | Public starting point and boundary |
| --- | --- |
| [MLIR canonicalization](https://mlir.llvm.org/docs/Canonicalization/) | Documents greedy, best-effort pattern application and configured rewrite/iteration limits. Its configured greedy behavior is an implementation reference, not an impossibility claim about matching engines. |
| [Codex Prompting Guide](https://developers.openai.com/cookbook/examples/gpt-5/codex_prompting_guide) | Published model-specific prompt and harness guidance. It does not expose the complete current desktop prompt. |
| [Claude Code custom subagents](https://code.claude.com/docs/en/sub-agents) | Custom role instructions and configurable tool access. This is a public customization surface, not the entire main-agent prompt. |
| [OpenCode agents](https://opencode.ai/docs/agents/) | Configurable agent prompts and permissions. Inspect actual message assembly during the study. |
| [LangChain SQL agent](https://docs.langchain.com/oss/python/langchain/sql-agent) | Domain retrieval and correction workflow using database schemas and engine errors. |
| [PaperQA prompts](https://github.com/Future-House/paper-qa/blob/main/src/paperqa/prompts.py) | Public evidence extraction and synthesis templates. The prompt module alone does not describe the entire runtime. |
| [Alive2](https://github.com/AliveToolkit/alive2) | LLVM refinement checking. Check supported features and boundedness assumptions. A custom-dialect-to-LLVM route needs its own justification. |
| [MLIR-TV](https://github.com/aqjune/mlir-tv) | SMT-based translation validation focused on MLIR for machine learning. Probe the exact operations and semantics required by selected cases. |
| [xdsl-smt](https://github.com/opencompl/xdsl-smt) | Partial lowerings and translation-validation tooling for supported arith/comb/func programs. Ascend semantics are not supplied automatically. |
| [MLIR tool](https://mlir.llvm.org/docs/Tutorials/MlirOpt/) and [operation statistics](https://mlir.llvm.org/docs/Passes/#-print-op-stats) | IR/pass tooling and operation counts. Structural validity and fewer operations do not establish preserved behavior or faster execution. |
| [LLVM TargetTransformInfo](https://llvm.org/doxygen/classllvm_1_1TargetTransformInfo.html) | Target-dependent IR cost interfaces. Relevant backend coverage must be established. |
| [llvm-mca](https://www.llvm.org/docs/CommandGuide/llvm-mca.html) | Static CPU machine-code estimates using supported scheduling models. This is not an established Ascend NPU evaluator. |
| [Ascend msProf / msprof op](https://www.hiascend.com/doc_center/source/en/CANNCommunityEdition/850/devaids/optool/atlasopdev_16_0082.html) | Official operator-profiling starting point. Local tool availability, required artifacts, permissions and relevant measurements remain untested. |

Additional references for the pipeline/definedness discussion:

- [MLIR pass infrastructure](https://mlir.llvm.org/docs/PassManagement/): pass nesting, textual pipelines, analysis management and failure handling.
- [LLVM UB manual](https://llvm.org/docs/UndefinedBehavior.html) and [load semantics](https://llvm.org/docs/LangRef.html#load-instruction): reference conditions for speculation, definedness and access/alignment. These are not assumed to be Ascend-dialect semantics.
- [Proposed experiment contract](../../framework/planning/experiment-contract.md): common format, pipeline combinations, environment continuation and implementation follow-ups.

Additional starting points checked on **2026-11-15**:

- [MLIR PatternRewriter](https://mlir.llvm.org/docs/PatternRewriter/): mutation APIs to investigate for an operation-aware editor. This does not supply an agent interface or semantic correctness checks.
- [MLIR IR traversal](https://mlir.llvm.org/docs/Tutorials/UnderstandingTheIRStructure/): APIs for traversing nested operations and SSA relationships as selector building blocks.
- [MLIR effects and speculation](https://mlir.llvm.org/docs/Rationale/SideEffectsAndSpeculation/): operation interfaces and semantic limits relevant to candidate selectors and queries. Custom-dialect coverage remains to establish.

## Source index

- [Goal and intended value](../../questions/H01%20-%20What%20are%20we%20trying%20to%20do.md)
- [Current practices and uncertainties](../../questions/H02%20-%20How%20is%20it%20done%20today.md)
- [Proposed framework and research agenda](../../questions/H03%20-%20What%20is%20new%20in%20our%20approach.md)
- [Risks](../../questions/H05%20-%20What%20are%20the%20risks.md)
- [Resource outline](../../questions/H06%20-%20How%20much%20will%20it%20cost.md)
- [Implementation stages](../../questions/H07%20-%20How%20long%20will%20it%20take.md)
- [Evaluation](../../questions/H08%20-%20How%20will%20we%20check%20success.md)
- [Candidate optimization families and complete MLIR illustration](../../research/Candidate%20optimization%20families.md)
- [Engineering backlog](../../framework/planning/backlog.md)
- [LPO reading record](../../papers/LPO.md), [stored PDF](../../attachments/papers/LPO-2508.16125v2.pdf), [paper](https://arxiv.org/abs/2508.16125v2): *LPO: Discovering Missed Peephole Optimizations with Large Language Models*. Motivation: introduction. Workflow: Figure 2 / §§3.2–3.3. Examples: Figure 4 / §4.3.
- [PRAGMA reading record](../../papers/PRAGMA.md), [stored PDF](../../attachments/papers/PRAGMA-2511.06345v2.pdf), [paper](https://arxiv.org/abs/2511.06345v2): *PRAGMA: A Profiling-Reasoned Multi-Agent Framework for Automatic Kernel Optimization*. Workflow: Figures 1–2 / §III. Kernel examples: §IV-D.

Speaker notes retain references and evidence limits per slide. The PDF is exported from the finalized editable PPTX. See [authoring instructions](authoring/README.md) for rebuilding.
