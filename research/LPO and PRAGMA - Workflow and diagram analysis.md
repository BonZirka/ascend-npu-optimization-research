---
title: LPO and PRAGMA - Workflow and diagram analysis
status: source review; framework design remains open
reviewed: 2026-11-13
---

# LPO and PRAGMA - Workflow and diagram analysis

The papers explain two different searches. **LPO searches for potentially missed LLVM optimizations; PRAGMA searches for faster kernel implementations.** Both evaluate proposals outside the generating LLM, but their references, checks, feedback and stopping rules differ. Neither diagram can be copied directly as the architecture of our proposed AscendNPU-IR framework.

This review reconstructs the original figures using their accompanying text and, for LPO, the public implementation. Observations about the papers are separated from recommendations for our presentation. No new framework design is settled here.

The current slide is preserved in [[output/ascend-optimization-pitch/backups/2026-11-13-slide-07-e237cab/README|the slide 7 backup]]. The canonical PPTX, PDF and authoring source were not changed for this review.

## Sources and scope

| Source | Material inspected | Evidence boundary |
| --- | --- | --- |
| [[papers/LPO|LPO]], arXiv v2, 16 March 2026 | Figure 2 and Algorithm 1, PDF p. 5; extraction in Algorithm 2 and §3.2, pp. 6-7; checks in §3.3, pp. 7-8; example in Figures 1 and 3; report interpretation in §4.3 | Describes the paper's method. The algorithm is more precise than its overview figure. |
| [LPO public artifact](https://github.com/uw-pluverse/lpo-artifact/tree/47e637067d95f696d8736f922ef722eb9266e4c7) | Launcher, experiment script, model wrappers, extraction and deduplication code | Read at commit `47e637067d95f696d8736f922ef722eb9266e4c7`. Static source inspection only: no compiler build, LLM calls or experiments. This snapshot differs from the paper in several places. |
| [[papers/PRAGMA|PRAGMA]], arXiv v2, 24 November 2025 | Figures 1-2, PDF p. 3; §III-A-D, pp. 2-4; evaluation setup, p. 4; history example in Listing 1, p. 6 | Describes the authors' architecture and procedure. The reviewed PDF does not identify a PRAGMA implementation URL; a targeted public search did not establish one. Implementation details remain unverified. |

Versioned online papers: [LPO](https://arxiv.org/html/2508.16125v2), [PRAGMA](https://arxiv.org/html/2511.06345v2). Page numbers below refer to the stored PDFs, starting at 1.

## 1. LPO

### 1.1 What Figure 2 is showing

![[attachments/paper-figures/lpo-figure-2.png]]

Figure 2 is an **overview of the search procedure and its evidence flow**, not a deployment diagram or a sequence of service calls.

| Element | Actual responsibility | What enters and leaves it |
| --- | --- | --- |
| Corpus | Supply already compiled and optimized LLVM IR | Modules enter the extractor. This is not a stream of newly generated source programs. |
| Extractor | Construct small, independent search inputs | Dependent instruction sequences, wrapped as LLVM functions, leave it. |
| System prompt and LLM | Request an improved replacement; repair a rejected proposal when useful feedback exists | Original function plus prompt/feedback enter; candidate LLVM IR leaves. |
| LLVM optimizer | Parse, optimize and canonicalize the proposed replacement with `opt -O3` | Raw candidate enters; diagnostics or an optimized candidate leave. |
| Interestingness checker | Reject proposals unlikely to reveal a useful opportunity | Original function and optimized candidate are compared using the selected heuristics. |
| Correctness verifier | Check that the candidate refines the original using Alive2 | A pair of functions enters; a verification outcome, counterexample or diagnostic leaves. |
| Final decision and result collection | Retain qualifying pairs for further analysis | The output is an original/replacement pair described as a potential missed optimization. |

The original sequence has two roles: it is the LLM's task and the reference for checking the replacement. It does not disappear when the candidate is produced. The comparison is against the original optimized code, not against the LLM's previous attempt.

Not every required data dependency has a separate arrow: the original-to-Alive2 input is explicit in Algorithm 1's paired call, but is not separately routed into that box in Figure 2. The dashed group and connecting arrows summarize the checking procedure; they are not a complete wiring specification.

### 1.2 Extraction is a substantial part of the method

Figure 2 gives extraction one icon, but §3.2 and Algorithm 2 specify considerable preparation:

1. Traverse functions and their basic blocks in the optimized corpus.
2. Walk each block backwards, gathering dependent instructions into sequences. Terminators are excluded; the paper targets opportunities within basic blocks rather than arbitrary control-flow rewrites.
3. Wrap a sequence as a function. Operands defined outside it become parameters; a return exposes the final instruction's value.
4. Check whether LLVM can already improve the isolated function. The paper says to discard sequences that become optimizable after extraction: removing surrounding uses can itself enable an optimization.
5. Deduplicate using a representation of instructions and operands before spending an LLM query.

This establishes a tractable unit for both generation and verification. It does **not** establish that a returned local replacement can be substituted into every original context without further work. Exposing one final result and removing surrounding uses changes the context being checked. Integration and generalization remain later engineering tasks.

For our project, this is evidence for studying the search unit and retained context, not a reason to assume that LLVM's extraction algorithm transfers unchanged to MLIR regions, side effects, buffers or Ascend operations.

### 1.3 The exact loop in Algorithm 1

The paper's effective order is:

**Original function → LLM candidate → `opt -O3` → interestingness screen → Alive2 → save pair.**

The branches matter as much as this main path:

| Outcome | Next action described by the paper | Goes back to the LLM? |
| --- | --- | --- |
| Candidate fails `opt` | Supply the compiler diagnostic and request a repaired candidate, within the attempt limit | Yes |
| Candidate parses and is optimized | Replace the raw proposal with the output of `opt`; continue screening | No new model call yet |
| Candidate is uninteresting | Abandon this original sequence and move to the next one | **No** |
| Alive2 finds an incorrect transformation | Supply a counterexample and request a correction, within the attempt limit | Yes |
| Alive2 reports a fixable verification problem | §3.3 also describes returning an error, such as incompatible function signatures | Yes, when useful diagnostic feedback exists |
| Candidate passes the required checks | Save the original and replacement; finish this sequence's search | No further improvement round for that accepted pair in Algorithm 1 |
| Attempt budget is exhausted | Stop working on this sequence | No |

The paper sets `ATTEMPT_LIMIT` to 2. Algorithm 1 allows at most two generation attempts, including the initial call. This is a bounded repair process, not an indefinite optimization conversation.

The displayed system prompt asks generally for a better, correct implementation. It does not expose a hardware-document input or a selected cost-model description as PRAGMA's context diagram does. The inspected model wrappers make ordinary text requests and receive replacement IR; they do not grant the model a file editor, compiler shell or verification tool. Those operations are performed by the surrounding program. Our proposed working-copy editing interface is therefore a different interaction choice.

There is an important simplification in Figure 2: the decision labelled “Pass All Checks?” has one “No” return arrow. Read literally, it could suggest that every failed check retries. **Algorithm 1 explicitly stops on an uninteresting candidate.** The figure alone is insufficient to reconstruct the control policy.

### 1.4 What interestingness means

The paper does not run the target program to decide whether every candidate is interesting. §3.3 considers:

- LLVM IR instruction count.
- Cycles estimated by `llvm-mca` for a selected target and CPU scheduling model.
- A syntactically different replacement with equal instruction count and cycle estimate, because a different form might enable later optimizations.

Fewer instructions **or** fewer estimated cycles can pass this screen. Consequently, it is neither a requirement that every metric improve nor a proof of faster execution. An equal-cost structural alternative can also pass. The paper describes screening as reducing subsequent manual investigation, rather than as a complete profitability decision.

Interestingness precedes Alive2 because it is generally cheaper. This supports investigating staged evaluation costs. It does not settle our ordering: an MLIR route may need structural verification or lowering before a metric can be collected, and an unavailable correctness route must not be treated as a successful check.

### 1.5 What correctness means

Alive2 checks the **transformation from the original to the candidate**, after candidate preprocessing. The relevant relation is refinement under the supported LLVM semantics, which can permit a candidate to be more defined than its source. Calling every success “identical behavior in all circumstances” would obscure that distinction.

Parser acceptance and Alive2 success answer different questions. The LLVM optimizer establishes that it can process the candidate and may simplify it; Alive2 checks the semantic relation. Neither the diagram nor `opt`'s ordinary checks make Alive2 redundant.

A failure to establish refinement also needs classification. A counterexample, unsupported operation, tool error and inconclusive proof are different outcomes. §3.3 discusses counterexamples and fixable errors; the public code distinguishes further result categories. The figure compresses those differences.

### 1.6 What is returned, and what is not

The method returns pairs worth investigating as potential compiler opportunities. It does not automatically implement a generalized LLVM optimization pass. It also does not prove that every smaller local IR improves whole-program runtime or deserves an upstream change.

This distinction appears in §4.3: some reports were declined because the backend already handled the case, another valuable optimization would be hindered, or the transformation was too application-specific. A successful local check and an interestingness result are evidence for investigation, not the final maintainer decision.

### 1.7 What the public code adds or changes

These observations concern the pinned artifact snapshot, not necessarily the exact implementation used for every published experiment.

| Topic | Paper | Inspected artifact |
| --- | --- | --- |
| Interestingness in the main launcher | Optimized candidate; instruction count/cycle estimates, including some equal-cost alternatives | `launch_lpo.py` lines 401-403 checks whether the **raw response** has fewer textual function lines than the original. This is a text-count helper, not an LLVM instruction analysis. No `llvm-mca` invocation was found in the inspected source tree. |
| Interestingness in the separate experiment script | Same paper-level description | `experiment_lpo.py` lines 337-339 screens the **optimized output**, rejecting only greater textual length. Equal-length candidates can therefore proceed in this script. The two scripts are not interchangeable. |
| Generation limit | `counter < ATTEMPT_LIMIT`, limit 2 | Both scripts use `attempt_count <= RETRY_LIMIT` with limit 2: up to **three model calls** along their retry paths. |
| Source preparation after extraction | Discard a wrapped function if it can already be further optimized | `Extractor.cpp` calls `canonicalize` and deduplicates. The inspected `canonicalize` simplifies instructions and normalizes commutative operands; it is not a full `opt -O3` rejection test. That rejection step was not established in this extraction path. |
| Feedback context | Function and feedback are abstracted by the pseudocode | The model wrappers resend the original function, system prompt and accumulated assistant/user exchanges. A repair is contextualized by prior answers and diagnostics. |
| Saved evidence | Save a qualifying original/replacement pair | The main launcher saves original IR, raw response and optimized response. It writes conversation history for retained results that used feedback; optional logging and `--save-all` provide additional records. |
| Continuation | Not specified as a recovery protocol | `--start` skips an index of inputs. This is not a demonstration of crash-safe continuation of an arbitrary in-progress attempt, nor portable continuation with a different metric or hardware environment. |

Code references: [main launcher](https://github.com/uw-pluverse/lpo-artifact/blob/47e637067d95f696d8736f922ef722eb9266e4c7/scripts/launch_lpo.py#L362-L464), [experiment script](https://github.com/uw-pluverse/lpo-artifact/blob/47e637067d95f696d8736f922ef722eb9266e4c7/scripts/experiment_lpo.py#L303-L400), [line-count helper](https://github.com/uw-pluverse/lpo-artifact/blob/47e637067d95f696d8736f922ef722eb9266e4c7/scripts/check_fewer_line.py#L6-L21), [model context](https://github.com/uw-pluverse/lpo-artifact/blob/47e637067d95f696d8736f922ef722eb9266e4c7/scripts/models/openai_api.py#L14-L25), [extractor](https://github.com/uw-pluverse/lpo-artifact/blob/47e637067d95f696d8736f922ef722eb9266e4c7/lib/Extractor.cpp#L453-L475), [canonicalization](https://github.com/uw-pluverse/lpo-artifact/blob/47e637067d95f696d8736f922ef722eb9266e4c7/lib/Deduplicator.cpp#L362-L390).

These differences are a reason to preserve paper and code provenance when reusing an idea. They are not, by themselves, a finding that the paper's reported results are wrong.

## 2. PRAGMA

### 2.1 Figure 1 explains responsibilities and prompt ingredients

![[attachments/paper-figures/pragma-figure-1.png]]

Figure 1 uses four panels to show **who contributes what information**. Unlike LPO's figure, it explicitly exposes the inputs to two different LLM calls.

| Role | Work described in §III | Inputs visible in Figure 1 | Output |
| --- | --- | --- | --- |
| Coder | Generate a kernel initially, then revise its implementation | Task description, hardware documentation, language/API documentation, Conductor suggestion | Kernel source code |
| Verifier | Compile, execute and compare generated results with reference results; record errors | Generated kernel; KernelBench inputs and Torch reference | Verification log |
| Profiler | Execute a passing candidate on the target and collect hardware metrics | Triton kernel via Nsight Compute, or C++ kernel via Linux `perf` | Structured profiling results |
| Conductor | Interpret current code, diagnostics and profiles; formulate instructions for another iteration | Coder code, verification log, profiler documentation, current profiles, best historical result | Suggestion for the Coder; the text also allows requests for extra profiling metrics |

Coder and Conductor are LLM roles. The Verifier explicitly does **not** use an LLM. The Profiler combines measurement tooling with profiling knowledge; §III-B uses LLMs to prepare metric documentation offline. Its name alone is not evidence that a separate autonomous LLM chooses every runtime measurement action.

The Coder's job includes initial implementation generation from a task. It is not restricted to rewriting an existing compiler IR. The Conductor is a reasoning and decision-making role, not merely another name for a deterministic scheduler.

These are two LLM roles, not necessarily two different models: the evaluation uses DeepSeek-R1 as its base model. Counting 15 PRAGMA attempts against two LPO generation attempts would not compare equal amounts of model work, checking or measurement.

### 2.2 The numbered arrows in Figure 1

Read the figure with §III-C:

1. The Coder's generated code is submitted for verification. Current code is also an input to the Conductor's later reasoning.
2. Verification produces a log. Passing candidates proceed to profiling; failures can reach the Conductor without profiling.
3. Profiling results reach the Conductor.
4. The Conductor's suggestion returns to the Coder for the next implementation attempt.

The figure is not a precise protocol: the first code handoff is distributed across the surrounding arrows and the current-code input; the conditional meaning of the verification exits is supplied by the text and Figure 2. It does not specify concurrency, service boundaries or a complete order for every internal operation.

### 2.3 Figure 2 explains iteration and failure routing

![[attachments/paper-figures/pragma-figure-2.png]]

Figure 2 supplies a second view rather than trying to fit all behavior into Figure 1:

**Task → Coder → generated kernel → compilation → verification → profiling → feedback → Conductor → suggestion → Coder.**

| Result of the current attempt | Where it goes | Consequence |
| --- | --- | --- |
| Compilation error | Feedback → Conductor | Repair guidance returns to the Coder. No useful profile is required. |
| Runtime error or output mismatch | Diagnostic feedback → Conductor | Repair guidance returns to the Coder; profiling is bypassed. Figure 2 labels output mismatch; §III-C also discusses runtime errors. |
| Correctness check passes | Profiler | Collect performance data from the executable candidate. |
| Profile shows improvement or degradation | Feedback → Conductor | Compare with historical best and guide another edit. Successful correctness checks do **not** terminate the optimization loop. |

The important return path is therefore not just “failure → retry.” A valid, measurable candidate also generates feedback for continued performance search. This is a substantive difference from LPO Algorithm 1, which stops after saving a qualifying pair.

The evaluation uses a maximum of 15 attempts per task (§IV-A). The paper does not supply an algorithm as exact as LPO's for all stopping decisions, ties, profiler failures, unavailable metrics or missing hardware. Those details cannot be recovered from the figure alone.

### 2.4 Profiling knowledge is another preparation path

§III-B describes work that is mostly absent from the loop drawing:

1. Crawl official profiler documentation.
2. Have an LLM summarize separate document segments, extracting metric descriptions and their interpretation.
3. Synthesize those summaries into an offline compendium with common terminology and organization.
4. Collect a default subset of diagnostically relevant counters rather than every available counter.
5. Allow the Conductor to request additional metrics; merge them with defaults for a profiling run.
6. Parse and structure the measurements, then supply them together with metric explanations to the Conductor.

GPU examples include execution time, occupancy, register usage, shared-memory utilization, tensor-core activity and memory throughput. CPU examples use top-down analysis categories and instruction/cycle counts. These are backend-specific observations with explanatory context, not a single universal cost score.

This is useful precedent for our prompt/context research: describe a tool's output in terms the model can interpret, and allow the measurements to follow an investigation hypothesis. The paper does not provide a complete public prompt template, retrieval policy or schema in the reviewed text. It also does not establish that a hardware-document URL alone supplies all semantics needed for Ascend MLIR editing.

### 2.5 What verification and improvement mean here

The functional reference is the Torch implementation run on the selected inputs. Figure 1 shows random inputs feeding both implementations and their results being compared. This is execution-based validation, not a formal transformation proof. Calling the Verifier non-LLM is accurate; calling every passing result semantically proven would not be.

The reviewed paper does not fully specify numerical tolerances, random-seed policy, test coverage or all observable effects checked by this comparison. Those must not be invented from the word “Verifier.”

The performance baseline reported in evaluation is Torch runtime. The search also compares the current candidate with the historically best generated implementation and its profile. These are two distinct references: **functional/performance benchmark reference** and **best search history**.

§IV-A reports timing with five warmups and 100 repetitions. Profiling executes on the selected hardware, and gathering counters can have its own cost. The paper does not establish that the entire loop saves NPU runs or expert time. Its experiments use a Xeon CPU and NVIDIA A100 GPU. Mentioning Triton's Ascend support in §III-D is not an Ascend evaluation.

### 2.6 What is preserved

§III-C explicitly describes a persistent record of the best-performing code and corresponding profiling data. The Conductor uses it to interpret improvement or degradation. Listing 1 illustrates a worse current version and a later version becoming the new best.

This is stronger than comparing only with the immediately preceding attempt. It is narrower than the experiment record we have discussed: the paper does not specify a recoverable queue, every pending operation, reproducible cross-machine replay, compiler checkpoint bindings or a complete format for all kernel/pipeline variants.

Figure 1 draws the historical best as a Conductor input, but neither figure draws its update path or gives a complete update policy. Likewise, the additional-metric request described in §III-B has no explicit return arrow to the Profiler. These omissions matter if the figure is used to derive interfaces.

The output sought by PRAGMA is a performant generated kernel. A result is not automatically a diagnosed missing compiler pass or an actionable compiler issue. Establishing that connection remains part of our project.

## 3. What their diagram conventions actually mean

The papers do not use one shared formal diagram language. Their visual choices still give useful lessons:

| Convention | Meaning supported by the source | What we should not infer |
| --- | --- | --- |
| LPO dashed enclosure | The figure caption explicitly groups the candidate verification phase: optimizer, interestingness and correctness checks | It is not a retry edge, process boundary, network boundary or target-machine boundary. |
| LPO numbered arrows | Link broad workflow steps to §3 and the algorithm | Numbers do not enumerate every function call or show an exact service protocol. |
| LPO arrows into the checking region | Both original code and the candidate are needed for comparison | The original is not rewritten in place and forgotten. |
| PRAGMA Figure 1 panel headers | Separate roles; icons help distinguish LLM reasoning from tools | A named agent need not be an autonomous LLM or a separate process. |
| PRAGMA Figure 1 horizontal dashed dividers | Visually separate context ingredients from the LLM request/output within Coder and Conductor panels | No formal execution or security boundary is defined for those lines. |
| PRAGMA Figure 2 solid sequence and dashed feedback branches | Main iteration with labelled compile-error, mismatch and profiling feedback routes | The source does not define a complete global legend equating every solid line with data and every dashed line with control. |
| PRAGMA's two figures | One view exposes roles/context; another exposes execution and iteration | Repeating one unlabeled loop twice would lose the reason for having two views. |

The arrows are useful because they connect meaningful artifacts, actions and outcomes. Neither paper spends its overview on registering immutable object IDs or retrieving them from a store. Such bookkeeping may matter to implementation, but it is not how these figures explain the search.

## 4. Comparison relevant to our framework

| Question | LPO | PRAGMA | Our unresolved or agreed distinction |
| --- | --- | --- | --- |
| What is searched? | Replacements for extracted LLVM instruction sequences | Kernel implementations, initially generated from a task | AscendNPU-IR rewrites and potentially existing-pass pipeline alternatives; exact initial coverage remains to establish. |
| Who supplies hypotheses? | One LLM call with bounded repairs | Coder plus Conductor interpretation | We have agreed that the framework controls the investigation and prompts an IR-editing agent. A second LLM planner is not implied by either the framework requirement or PRAGMA's role names. |
| What judges behavior? | Alive2 refinement check for supported LLVM semantics | Compiling/running and comparing outputs on tests | MLIR/Ascend checking routes, coverage and compilation continuation need experimental validation. Ordinary IR verification is not semantic validation. |
| What indicates improvement? | Static interestingness heuristics | Measured runtime and diagnostic hardware counters | Metric is configurable in the proposal; time is not mandatory. Static indicators need separate justification for this target. |
| What generates feedback? | Compiler/verification failures with actionable diagnostics or counterexamples | Failures and successful profiles, interpreted by Conductor | The framework must build the next task from recorded outcomes, including negative or inconclusive evidence. Exact prompt policy remains open. |
| What ends a local search? | Save first qualifying pair, uninteresting proposal, or exhausted repair budget | Bounded iterative kernel refinement; detailed stop policy not fully specified | Acceptance, retry, defer and stop are proposed controller responsibilities, not a protocol proved by these papers. |
| What state is demonstrated? | Saved function pairs, some prompt history, optional logs/index restart in artifact | Best code/profile history | Full experiment continuation across environments is our additional requirement. |
| What can be called a finding? | Potential missed optimization for compiler investigation | Faster generated kernel on evaluated tasks | We need original/candidate material, explicit checking coverage and a metric comparison; engineer interpretation still matters. |

## 5. Implications for the next architecture discussion

These are recommendations from this review, **not an approved replacement diagram**.

### Explain responsibilities separately from execution order

PRAGMA's separation is useful. A responsibility/context view can explain what the framework owns, what it supplies to the editing agent, and what compiler/checking/metric tools contribute. A separate execution view can explain candidate evaluation and feedback. We should choose which question the architecture slide answers, then avoid duplicating the same loop across the first seven slides.

Our previous sequence slide answers many storage-protocol questions before establishing the investigation itself. Its baseline IDs, recipe IDs and result-reference handshakes are implementation details. At the architecture level, the relevant nouns are original IR, candidate IR, evaluation configuration, checking evidence and metric comparison. The record can be visible without making artifact registration the main story.

### Keep control ownership explicit without copying the Conductor

PRAGMA's Conductor interprets evidence and formulates guidance through an LLM. Our agreed framework owns scheduling, policies, budgets and continuation, while an agent edits IR. We can reuse structured feedback and history without silently giving the agent controller authority or committing to two LLM roles.

### Draw the original as a continuing comparison input

LPO makes clear that the original must remain available to evaluation. Our comparison also requires the applicable compilation/checking route, inputs and metric configuration. Candidate preprocessing, if used, must not leave it unclear which exact candidate was checked and measured.

### Make feedback branches distinguishable

LPO demonstrates that an uninteresting proposal can terminate a local search rather than receive another model call. PRAGMA demonstrates that a correct but slow proposal can still guide a new attempt. Our diagram should not hide all outcomes behind an undifferentiated “failed” arrow. It needs a readable account of what can retry, what lacks evidence, and what can become a finding, without pretending the policy is already experimentally validated.

### Give each compilation step a concrete purpose

LPO's `opt` step processes IR; it is not a generic full build followed by another full build. PRAGMA explicitly compiles for validation and then profiles a candidate that passed. The paper does not prescribe a second independent compilation stage just for profiling.

For us, evaluating both original and candidate can require two build results. Continuing from an IR checkpoint and optionally lowering further can also be distinct operations. Those are legitimate distinctions only if labelled. Neither paper justifies two unexplained “Compile” boxes. Artifact reuse and the supported start/stop checkpoints remain integration questions.

### Reuse a plain legend across our own figures

The papers' mixed conventions are not a template to inherit unchanged. Our figures need a consistent meaning for boxes, arrows, dashed borders and text breaks. If a line means “execute next,” an enclosure means “responsibility,” or a return means “next attempt with feedback,” state that once and use it consistently. Slash-separated words and newlines should not stand in for unlabeled dependencies.

### Keep additional requirements visible at the right level

Pass-order search, an Ascend dialect context, same-snapshot host-to-NPU continuation, and a portable record of variants/evidence are project requirements or research questions. The papers do not demonstrate them as a package. A secondary record/provenance element can preserve these requirements without inserting a storage handshake between every action in the main diagram.

## 6. Questions this review leaves open

- What is the smallest useful Ascend search unit, and which surrounding facts and uses must accompany it?
- Should a first version accept a qualifying candidate immediately, or continue refining it? Which negative outcomes justify another model call?
- Which cheap metrics can screen our IR without rewarding transformations that disappear or become worse later?
- Which checking and continuation routes cover each selected dialect, checkpoint and transformation family?
- How should prompts combine dialect semantics, compiler diagnostics, metric definitions and previous results without unnecessary context?
- Is an LLM evidence-interpreter useful beyond a framework-prepared report for the editing agent?
- What has to be preserved to replay a finding and continue the same investigation under another metric or on an NPU?

These link back to the existing design and research work; they are not newly declared solved capabilities: [[questions/H03 - What is new in our approach]], [[questions/Q06 - Metrics for assessing LLVM IR and MLIR improvements]], [[questions/Q08 - Compilation continuation and validation routes]], and [[framework/planning/experiment-contract]].
