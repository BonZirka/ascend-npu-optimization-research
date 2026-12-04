# AI systems: worked walkthroughs

# A request, a workflow, a kernel

This walkthrough follows concrete inputs through the systems. Read a chapter in order: establish the task, inspect the intermediate artifact, follow the decisions, and examine what comes out. The original source figures accompany the examples, rather than carrying the explanation on their own.

The examples have three different statuses. **Published example** means the mechanism or artifact appears in the cited work. **Illustrative data** gives that mechanism readable values; it is not a captured run. **Reported result** belongs to the authors' experiment and retains its workload and hardware conditions. None of those experiments was reproduced for this document.

## 1. Follow a small request

**Illustrative application:** a customer asks, “What would two keyboards cost, including the supplied 19% tax rate?” Assume a catalog price of €49.99 per keyboard. This is a quotation, with no purchase performed.

<div class="data-flow" aria-label="Request to structured order to catalog price to exact arithmetic"><div><strong>Request</strong><span>“two keyboards”</span></div><b aria-hidden="true">→</b><div><strong>LLM extraction</strong><span>product=keyboard<br>quantity=2</span></div><b aria-hidden="true">→</b><div><strong>Catalog tool</strong><span>unit price=€49.99</span></div><b aria-hidden="true">→</b><div><strong>Ordinary code</strong><span>subtotal=€99.98<br>total=€118.98</span></div></div>

The model interprets the request. Software looks up the current price, multiplies by quantity and applies a declared rounding rule. A schema can check that quantity is a positive integer; it cannot establish that the extraction faithfully understood every request. Ambiguous requests need an explicit handling path.

## 2. Identify the object being optimized

Several different investigations can start from this application:

| Question | Object that changes | Relevant chapter |
| --- | --- | --- |
| Which extraction model and token budget give an acceptable quality/latency trade-off? | Workflow configuration | [FlowCompile](#flowcompile) |
| Which executable tool plan can perform this arriving task with fewer unnecessary model decisions? | Task-specific plan and schedule | [Agent JIT](#agent-jit) |
| Can current observations justify removing a pending tool read? | A guarded operation within an executing workflow | [AgentPRO](#agentpro) |
| How can a GPU implementation inside the model run faster? | Kernel schedule or implementation | [CAKE](#cake), [KernelForge](#kernelforge) |
| Is the bottleneck in serving settings, framework code or kernels? | The serving stack | [Hyperloom](#hyperloom) |
| Which execution boundaries and resource placements should remain? | Placement, fusion and device scheduling | [Agent IR](#workflow-ir), [fusion](#fusion), [TileRT](#tilert), [megakernels](#megakernels) |

## 3. Keep the compilation terminology precise

Compilation can happen before deployment or after a task arrives. It can produce configurations, executable plans or device binaries. The output artifact tells us more than the word “compile.”

In particular, the shared checkout explanation needs correction: “compiled” does not mean a human hard-codes the steps, and “JIT” does not require executing one full task first and replaying its trace forever. A generated plan may still contain LLM calls. The Stanford Agent JIT paper compiles incoming tasks into plans; the separate `eminsk/agentjit` project describes trajectory tracing. Those are different projects.

The same checkout text replaces language understanding with an unexplained `simple_extract()` and uses input length as a guard. A short request containing a quantity would pass that guard. This walkthrough preserves the useful order scenario while keeping the interpretation step explicit. No microsecond latency is inferred from toy functions standing in for real services.

Sources: [FlowCompile overview](https://umass-embodied-agi.github.io/FlowCompile/), [Stanford Agent JIT, §3](https://arxiv.org/html/2605.21470v2#S3), [separate trajectory-tracing project](https://github.com/eminsk/agentjit). The order and prices above are constructed examples, not deployments demonstrated by these sources.


---

# FlowCompile

FlowCompile chooses how to run an existing structured LLM workflow: which models to use, how much reasoning to allow and which optional stages to execute. It measures components beforehand and reuses those measurements to estimate many complete configurations. Its output is a collection of quality–latency trade-offs for later selection. [Official overview](https://umass-embodied-agi.github.io/FlowCompile/)

This chapter retains the detailed explanation developed in our discussion. It begins with the same mathematical task and carries the numerical example through to deployment.

## 1. Give the workflow a task

The paper's overview asks: convert `(0, 3)` into polar coordinates. The correct answer is `(3, π/2)`. Several solving branches can attempt it before an ensembler combines their candidates.

![Worked mathematical task with concrete candidate outputs](assets/worked-math.png)

*Illustrative outputs on the paper's math-workflow structure. The wrong-angle candidate is constructed to show the aggregation problem, not extracted from an experiment.*

A detailed generator writes an elaborate solution. Two generator calls propose alternatives. A programmer–refiner branch attempts a code-oriented solution. The ensembler consumes the resulting candidates. A role is not necessarily a separate persistent agent process; here it identifies a kind of model call with a particular job.

Optional branches can be omitted. With only one active branch, aggregation is unnecessary. With several, the ensembler itself needs a model and a budget. Those choices can change both quality and time. [Benchmark workflows](https://umass-embodied-agi.github.io/FlowCompile/guides/benchmark-workflows)

## 2. Specify what the search may change

| Search axis | Concrete choice | What stays to be evaluated |
| --- | --- | --- |
| Model assignment | Qwen3-4B for one role, Qwen3-8B for another | Whether each model performs that role adequately |
| Reasoning budget | A limit such as 200, 1,000 or 4,000 reasoning tokens | Whether extra reasoning improves the task result |
| Structure | One solving branch, multiple branches, optional refinement | Whether extra stages justify their cost |

A reasoning-token budget is distinct from input context size and a wall-clock timeout. The experiment also needs a workflow, labeled profiling data, candidate models and an execution environment. The implementation uses experiment configuration plus local model/endpoint settings. [Configuration guide](https://umass-embodied-agi.github.io/FlowCompile/getting-started/configuration)

Five stages with five model choices and four budgets admit `(5 × 4)^5 = 3,200,000` assignments before optional structure. Testing all complete configurations is the combinatorial problem. The original diagram connects that space to the resulting deployment choices:

![Original FlowCompile Figure 1](assets/flowcompile-figure1.png)

*Original Figure 1, PDF p.4. The upper half shows inputs and optimized configurations. The lower half shows profiling, compositional estimation and search. The miniature timings in the overview are explanatory figure values, not the benchmark results below.*

## 3. Collect intermediate examples

A dataset usually provides questions and final answers, rather than an ideal output for every intermediate agent. FlowCompile executes a reference workflow, records its calls and filters useful intermediate examples with a judge. These become component datasets for profiling. [Compiler pipeline](https://umass-embodied-agi.github.io/FlowCompile/guides/compiler-pipeline)

For our math question, an illustrative trace contains:

```text
Detailed-generator input:
    Convert (0, 3) into polar coordinates.
Detailed-generator output:
    Radius = 3; angle = π/2.

Ensembler input:
    The candidate solutions produced by the branches.
Ensembler output:
    (3, π/2).
```

The generator and ensembler now have different role-specific examples. Candidate models are run on those inputs and evaluated. This collects performance evidence; it does not fine-tune their weights. An equivalent useful response need not reproduce the reference wording. The paper describes deterministic evaluation where suitable and judge-based evaluation for other intermediate outputs. [Appendix K](https://arxiv.org/html/2605.13647v1#A11)

## 4. Build a component catalogue

Use a smaller two-stage example to see the arithmetic: an answer generator followed by a formatter. Suppose profiling produced the following **invented values**:

| Stage | Setting | Component success rate | Mean latency |
| --- | --- | ---: | ---: |
| Generator | Small | 75% | 2 s |
| Generator | Large | 90% | 6 s |
| Generator | Inefficient alternative | 70% | 3 s |
| Formatter | Small | 95% | 1 s |
| Formatter | Large | 99% | 3 s |

Success means satisfying the role's evaluation criterion on the profiling examples. It is not model confidence. The table answers how each setting performs as a component; it does not directly measure the complete workflow.

For five stages, five models and four budgets there are only `5 × 5 × 4 = 100` distinct stage–model–budget settings. Each still needs multiple examples. The saving comes from reusing those measurements across millions of combinations, rather than reducing the entire profiling process to 100 inference calls.

## 5. Estimate a complete configuration

For a simple sequential proxy requiring both stages to succeed:

```text
Large generator + small formatter

Estimated success = 0.90 × 0.95 = 0.855 = 85.5%
Estimated latency = 6 s + 1 s = 7 s
```

This is a numerical composition over cached measurements. It avoids executing this complete combination during the search.

Graph structure changes the composition. If either of two candidate solvers can supply a correct answer, with hypothetical success rates 75% and 90%, a disjunctive estimate is `1 − (1 − 0.75)(1 − 0.90) = 97.5%`. An imperfect downstream ensembler can still lose that correct candidate. With a 90% aggregation success factor, the combined estimate becomes `97.5% × 90% = 87.75%`.

These are proxies, not proofs of independent errors or exact probability models. Their purpose is useful configuration ranking. The current implementation sums active LLM call latencies under a sequential execution model. Two logically parallel branches taking 2 and 6 seconds therefore cost 8 seconds before aggregation in that model. A physically concurrent runtime would need another composer. [Proxy semantics](https://umass-embodied-agi.github.io/FlowCompile/guides/compiler-pipeline#proxy-semantics)

## 6. Remove choices that offer no trade-off

The inefficient generator has 70% success in 3 seconds. The small generator has 75% in 2 seconds. Within those measurements, the inefficient choice is dominated: it costs more and performs worse.

Combining the remaining settings produces four useful operating points:

| Configuration | Generator | Formatter | Estimated success | Estimated latency |
| --- | --- | --- | ---: | ---: |
| A | Small | Small | 71.25% | 3 s |
| B | Small | Large | 74.25% | 5 s |
| C | Large | Small | 85.50% | 7 s |
| D | Large | Large | 89.10% | 9 s |

![Hypothetical configuration frontier and a five-second selection limit](assets/toy-frontier.png)

*All points in this chart are constructed proxy estimates. E and F use the inefficient generator and are dominated by A.*

A is fastest; D has the highest estimated quality. B and C are intermediate compromises. Together they form a Pareto frontier: improving one objective requires sacrificing another. FlowCompile prunes locally dominated component settings, enumerates surviving combinations and retains the workflow frontier. The component pruning is justified within its monotone proxy; the proxy's empirical adequacy remains a separate question. [Paper §3.4](https://arxiv.org/html/2605.13647v1#S3.SS4)

## 7. Save the result and use it on new requests

The documented output schema is `flowcompile.compiled.v2`. Each retained entry contains configuration/structure identifiers, estimated metrics and per-agent settings. Conceptually, our B entry says:

```text
Configuration B
    Execute generator, then formatter.
    Generator: small setting with its selected budget.
    Formatter: large setting with its selected budget.
    Estimated quality: 74.25%.
    Estimated latency: 5 seconds.
```

This is an explanatory representation, not the literal JSON schema. A runtime can select B under a five-second estimated limit, C under seven seconds, or D for a stronger quality preference. The implementation also supports optional query-dependent routing over the compiled candidate set. Selecting an estimated operating point does not guarantee every request completes within that time. [Runtime use](https://umass-embodied-agi.github.io/FlowCompile/guides/compiler-pipeline#runtime-use)

## 8. Check the proxy against complete executions

![Published FlowCompile restricted-space frontier-consistency experiment](assets/published-frontier.png)

*Original Figure 2, PDF p.7. Positions show measured HotpotQA performance in a restricted search space; red marks identify configurations selected by the proxy.*

The authors exhaustively evaluate a restricted space to check whether the proxy selects useful measured trade-offs. One reported HotpotQA operating point changes F1 from 86.29 to 86.69 while reducing latency from 26.5 to 7.8 seconds relative to the full Qwen3-14B workflow. This is workload-specific evidence, not a universal speedup. [§§4.2–4.3 and Appendix E](https://arxiv.org/html/2605.13647v1#S4)

## 9. Account for the preparation cost and weak assumptions

The paper's latency evaluation uses one H100. Its reported profiling setup uses 32 H100s for roughly an hour per benchmark; cached-profile search then runs on a CPU. Those are different stages and resource counts. [Appendix C](https://arxiv.org/html/2605.13647v1#A3)

The important failure mode is changing intermediate-input distributions. A formatter profiled on clean reference answers may receive ambiguous answers after a cheaper generator is deployed. Its old success rate may no longer apply. Correlated mistakes and imperfect aggregation also weaken simple compositions. The paper acknowledges this approximation and focuses on structured workflows with specified interfaces. [Limitations](https://arxiv.org/html/2605.13647v1#A12)

For our compiler-investigation framework, profile-guided allocation of agent models/budgets is a possible study. Useful findings per cost would need its own quality definition and validation. This walkthrough makes no decision to adopt FlowCompile.

Further reading: [existing review](../../papers/FlowCompile.md), [original paper](https://arxiv.org/abs/2605.13647v1), [official documentation](https://umass-embodied-agi.github.io/FlowCompile/).


---

# Agent JIT

Agent JIT compiles an arriving task into an executable plan over reusable tools, checks the plan and estimates its cost. A separate scheduler considers execution strategies. This chapter concerns the Stanford paper *Agent JIT Compilation for Latency-Optimizing Web Agent Planning and Scheduling*, not the independently named trajectory-tracing Python package.

## 1. Begin with a concrete browser task

The paper's Appendix F asks how many of the first five restaurants have fewer than twenty reviews. Use these **illustrative tool-result values**:

| Restaurant | Review count | Qualifies? |
| --- | ---: | --- |
| Aster | 8 | Yes |
| Birch | 27 | No |
| Cedar | 12 | Yes |
| Dune | 40 | No |
| Elm | 19 | Yes |

The answer is three. The model does not need to choose a new action after each comparison. Once the tool returns structured records, ordinary code can run the filter.

## 2. Compare candidate plans before executing them

Appendix F provides useful examples of an invalid plan and unnecessary model work. These excerpts are adapted and isolate particular differences; they do not assert equivalence of the complete paper plans.

```python
# Invalid state sequence: adapted from the rejected Plan A.
stores = await list_all_stores(detailed=True)
# The page is still "home".
details = await get_store_details()
# This tool requires a "store" page.
```

The problem is observable in the tool contracts. Getting a list does not navigate into a store. If details are necessary, the plan must first establish the required store state. If the list already contains review counts, fetching details can be avoided entirely.

```python
# Successful-path counting procedure: adapted from Plan C.
await goto_home()
stores = await list_all_stores(detailed=True)
count = 0
for store in stores.items[:5]:
    if store.review_count is not None:
        if store.review_count < 20:
            count += 1
result = f"{count} of 5 qualify."
```

On our five records, this produces `3 of 5 qualify.` On `[1, 2, 3, 4, 25]`, it produces `4 of 5 qualify.` The data changes while the counting procedure stays the same. Additional failures and interface conditions need handling beyond this excerpt.

## 3. Identify the avoidable model decision

After counting, an additional model request merely to express the known number adds work:

```python
# Before: ask a model to report an already computed result.
result = await ai_eval("Report how many qualify", count=count)

# After: format the same known count directly.
result = f"{count} of 5 qualify."
```

Plan synthesis still uses a model, and other tasks may retain `ai_eval` calls where interpretation is needed. The saving here concerns one execution-time request. It is not a claim that the system always eliminates every LLM call. [Paper, introduction and Appendix F](https://arxiv.org/html/2605.21470v2)

## 4. Read the original architecture in that light

![Original Agent JIT planner and scheduler architecture](assets/agent-jit-figure2.png)

*Original Figure 2, PDF p.2. Follow the planner and scheduler separately before following execution feedback.*

The planner generates candidate code plans, screens their tool composition and ranks estimated cost. The scheduler evaluates ways to execute eligible work. The executor runs the selected result and supplies traces for later reuse.

| Stored information | What it is useful for | What it is not |
| --- | --- | --- |
| Planner cache: reusable action code | Calling a higher-level tool without rediscovering all primitive browser actions | A cache of final answers to every future task |
| Scheduler cache: latency distributions | Estimating runtime strategies and uncertainty | A cache containing only one fixed execution schedule |

Tools have parameter/result schemas and pre/postconditions, with optional runtime predicates. Those contracts constrain composition. They do not prove that an arbitrary tool implementation fulfills its declarations. [Paper §3](https://arxiv.org/html/2605.21470v2#S3)

## 5. Separate a data dependency from an execution choice

Suppose three independent, read-only detail fetches use separate valid browser contexts. Their **invented durations** are 3, 2 and 4 seconds.

<div class="schedule" role="img" aria-label="Illustrative serial duration nine seconds, concurrent duration four seconds"><div class="schedule-label">Serial: 9 s</div><div class="time-track"><span style="width:33.333%">A · 3 s</span><span style="width:22.222%">B · 2 s</span><span style="width:44.445%">C · 4 s</span></div><div class="schedule-label">Concurrent: 4 s, given enough independent resources</div><div class="parallel-tracks"><div><span style="width:33.333%">A · 3 s</span></div><div><span style="width:22.222%">B · 2 s</span></div><div><span style="width:44.445%">C · 4 s</span></div></div><div class="time-axis">0 s <span>Same 9-second axis for both views</span> 9 s</div></div>

The paper's scheduler works with latency distributions, not these fixed illustrative times. Resource limits, shared page state and dependencies can prohibit this parallel execution. Hedging additionally launches redundant attempts to reduce tail latency; duplicate writes or purchases would need a different safety argument. A faster model does not remove these scheduling questions.

## 6. State the actual output and evidence

For this task, the output is a checked/selected code plan and execution strategy, followed by a task result and traces. It is not a requirement to execute one whole task first, record it and replay it unchanged forever.

The authors report a 10.4× planner speedup versus Browser-Use and a separate 2.4× scheduler speedup versus OpenAI CUA across five applications. These comparisons have different baselines and must not be multiplied. Tool preparation, planning and profiling remain costs. [Paper §§4–5](https://arxiv.org/abs/2605.21470v2)

The concrete lesson for an investigation harness is that a known build/check/measure procedure can execute between model decisions. Whether build jobs or device measurements can overlap depends on their resource contracts; the browser scheduler's assumptions do not establish that automatically.

Further reading: [existing review](../../papers/Agent%20JIT%20Compilation.md), [paper implementation overview](https://github.com/agent-jit-compilation/agent-jit-compilation/blob/ad6df6b8d19573efa4a1155951c6a838f6b1b4d7/README.md).


---

# CAKE

CAKE places an agent on the other side of the optimization problem: the agent changes a GPU kernel schedule. Its compiler exposes hardware decisions and feedback that help the agent search. The paper's implementation is distinct from the independent GitHub project named `cake-ir`.

## 1. Fix the mathematical job before changing its schedule

Consider an attention-forward kernel with declared shapes, dtypes, reference outputs and numerical tolerances. The function to compute stays part of the task contract. The search changes how loads, matrix work, storage and synchronization carry it out.

A schedule can answer concrete questions: which warps load data, which perform matrix operations, how many storage stages are available, and when a consumer may use a produced tile. A single high-level attention operation hides those decisions; raw device code also exposes bookkeeping that need not be authored repeatedly.

## 2. Read the paper's schedule fragment as a resource plan

![Original CAKE Figure 3 schedule fragment](assets/cake-figure3.png)

*Original Figure 3, PDF p.4. This is a schedule-language illustration, not a complete runnable FlashAttention benchmark.*

Follow the named objects rather than trying to read every token at once:

| Lines / object | What this fragment declares | What the agent can reason about |
| --- | --- | --- |
| 4: shared-memory pool | 98,304 bytes of named storage | The storage footprint of this schedule |
| 5: `smem_q` | A 128×128 BF16 view with three stages | Where successive tiles can reside |
| 6: `tmem_acc` | Named FP32 accumulation storage | Where matrix results accumulate |
| 9–10: `load` and `mma` roles | Separate warp roles | Which execution group does which job |
| 11–13: pipeline/barrier | Three-stage synchronization relationship | The producer–consumer handoff |
| 15–23: load and consume blocks | Loads, waits, a fence and matrix operations | The ordering required to consume a ready tile |

These are values from this fragment. They are not recommended settings for every attention kernel. Lowering handles details such as descriptor encodings and barrier phases rather than asking the agent to reproduce them in every candidate. [Paper §2 and Appendix B](https://arxiv.org/abs/2608.12629v1)

## 3. Follow one proposed change

Suppose an agent hypothesizes that a different pipeline depth could overlap memory movement with matrix work more effectively. This is a **constructed search hypothesis**, not a reported winning edit.

```text
Current schedule:
    Three storage stages; declared producer/consumer roles.

Proposed schedule:
    Change pipeline/storage staging coherently.
    Keep the mathematical and numerical task contract.

Questions before running:
    Does the storage fit?
    Are accesses and synchronization supported and consistent?
    Does the schedule compile for this target?

Questions after running:
    Does the result satisfy the fixed checks?
    Does the measured case improve?
```

Increasing depth may consume more memory or reduce occupancy. Reducing depth may expose load latency. The agent needs feedback about the changed schedule, rather than a blanket rule that “more stages are faster.”

## 4. Separate the kernel loop from the compiler loop

![Original CAKE Figure 1 kernel and compiler evolution loops](assets/cake-figure1.png)

*Original Figure 1, PDF p.2. The two loops change different artifacts.*

In the inner loop, the agent authors schedules using supported constructs. Construction/static feedback rejects supported classes of invalid schedules; estimates and diagnostics guide search; runtime checks and measurements assess survivors.

In the outer loop, recurring missing capabilities or inadequate feedback can motivate a change to **CAKE's own** primitives, lowering, verifier rules or models. That maintenance path includes tests and human merge review. “Compiler evolution” does not mean that each kernel attempt freely rewrites NVIDIA's compiler. [Paper §§3–4 and Appendix A](https://arxiv.org/abs/2608.12629v1)

## 5. Inspect what a successful result establishes

A candidate result includes the schedule and evaluation evidence for a declared target. Winning on one shape is different from building a dispatch family with safe fallbacks across many shapes.

In the paper's matched Flash-KMeans `assign` experiment, three clean-start runs per representation use B200 and an 80-million-token budget. Median best speedup versus tuned FlashML is 1.144× for CAKE IR and 0.928× for direct CUDA/PTX; median active evolution time is 1.89 versus 3.73 hours. These conditions belong with the comparison. They do not establish an Ascend transfer or isolate the effect of every compiler analysis. [Table 2](https://arxiv.org/abs/2608.12629v1)

CAKE's distinctive interface is therefore a schedule the agent can edit plus feedback tied to its decisions. An existing Ascend IR might expose selected facts without requiring the same language; that remains a design question for our work.

Further reading: [detailed local review](../../research/approaches/CAKE.md), [original paper](https://arxiv.org/abs/2608.12629v1).


---

# Hyperloom

Hyperloom investigates an inference-serving workload across settings, framework code and kernels. KernelForge can be one selected backend for kernel work. Understanding the outer investigation first explains why a fast kernel alone is not its final result.

This walkthrough uses source snapshot `40b68c4b6f5becd51919855d9e9b283fa07f4602`. The existing review inspects selected runtime contracts and implementation paths; it does not reproduce a serving session.

## 1. Supply an optimization mission

An operator supplies a workload, model, serving framework, hardware, objective, evaluation settings and budget. For a concrete path, imagine a long-context serving workload on AMD hardware. “Improve throughput” is incomplete until request lengths, concurrency, accuracy requirements and baseline are fixed.

```text
Mission → runnable server → baseline workload → evidence

Evidence may point to:
    server configuration,
    framework / memory-management behavior,
    a specific operator or kernel.
```

These are different possible targets. The system should not assume the problem is a kernel rewrite before collecting workload evidence.

## 2. Follow a useful non-kernel finding

The reviewed upstream SGLang PR #45295 concerns models mixing sliding-window and full attention. Its change improves detection and memory handling. The PR attributes discovery to Hyperloom and records human review, writing and testing.

The reported Gemma 3 12B case increases output throughput from 670 to 766 tokens/s with 12,288 input tokens, 2,048 output tokens and concurrency 128 on MI325X. Other cases show smaller or negligible gains. Backend exceptions and correctness tests matter to the patch. This is an example of a framework/memory-capacity improvement, not an IR peephole transformation. [Upstream PR and test conditions](https://github.com/sgl-project/sglang/pull/45295)

Follow the causal question: was memory handling limiting the surrounding workload? Changing an attention kernel instruction would not necessarily address that cause. The actual task is to investigate the stack and integrate an eligible change.

## 3. Understand who authorizes execution

An orchestration model proposes investigation actions; specialists can investigate or author changes. The Python coordinator owns phase transitions, action admission, execution/resource ownership and recorded outcomes. Optional TraceLens evidence can add timing, roofline and communication context.

The reviewed progression is Prelude, optional Enablement, Framework optimization, Kernel optimization, Cycle end and Close. A phase name does not imply a separate LLM for every box. [Pinned runtime contract](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/docs/conceptual/optimization-loop.md)

## 4. Cross the kernel-backend boundary explicitly

![Original Hyperloom documentation route diagram](assets/hyperloom-route.png)

*Original pinned documentation image. It illustrates the GEAK route, not a universal executable map for every backend.*

The detailed source distinguishes the default GEAK path from the explicit Forge path. GEAK owns its own kernel-phase investigation. Under the Forge route, applicable tuning/profiling/fusion work precedes a handoff to the rewrite controller. The paths are alternatives governed by configuration; GEAK is not another name for KernelForge.

The Forge handoff carries `workload.md`, `serving-context.md`, `trace-evidence.md` and `repositories.json`. The controller can select operator tasks and run child campaigns. Published patches return to integration and workload measurement. [Kernel execution contract](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/docs/reference/kernel-execution-path.md)

## 5. Re-evaluate the surrounding workload

Suppose a child campaign returns a kernel that wins its local driver test. That gives Hyperloom a candidate integration, not the final serving claim. The actual server must consume the patched implementation, preserve applicable accuracy requirements and improve the configured workload objective.

A local kernel can be too infrequent to matter, or integration can change dispatch and memory behavior. Conversely, a framework patch can improve serving without changing the fastest kernel. This is why baseline and final workload context remain part of the output.

## 6. Read the persisted result

The session retains a manifest, state, coordinator database and attempt artifacts. These preserve what was tried and the evidence surrounding acceptance. The documented stopped-session resume requires an explicit operator `--resume-from` decision; persisted state alone does not establish automatic unattended recovery.

For our work, controlled actions, reconstructed evidence and environment-qualified lessons are plausible mechanisms to study. Adopting the entire serving optimizer would introduce a much broader deployment scope.

Further reading: [local Hyperloom review](../../research/approaches/Hyperloom.md), [session schema](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/docs/reference/session-breakdown.md), [next: the actual KernelForge campaign](#kernelforge).


---

# KernelForge

KernelForge is the bundled kernel-development subsystem in the reviewed Hyperloom repository. It can run a campaign directly or receive work through Hyperloom's Forge route. Its central object is a Git workspace containing an implementation and a protected measurement driver.

Two examples show different kinds of work. First, the shipped Gluon softmax starting point supports a concrete layout-edit hypothesis. Second, the shipped Triton-to-assembly vector-add path shows binary reconstruction and validation. Sources use revision `40b68c4b6f5becd51919855d9e9b283fa07f4602`. The proposed softmax edit is constructed; it is not presented as a measured agent result.

## 1. Carry the CAKE comparison into this chapter

Both systems can use an agent to search faster GPU implementations. Both need an evaluation harness. The difference is the interface offered to the agent and the relationship to the compiler, rather than one system doing “real optimization” and the other merely running tests.

| Concrete question | CAKE, covered earlier | KernelForge in this chapter |
| --- | --- | --- |
| What does the agent edit? | A CAKE IR schedule exposing resources, roles, pipelines and synchronization | The implementation surface selected for the campaign: here, Gluon source; in the later example, AMD assembly |
| Where does the language come from? | CAKE's own schedule representation and lowering environment | An existing toolchain such as Gluon/Triton, HIP or an assembler |
| How are physical decisions exposed? | CAKE constructs make selected scheduling decisions explicit | Backend-specific source may already expose them; Gluon explicitly describes element ownership |
| What guides an edit? | Compiler verification, localized diagnostics, supported cost/hardware models and execution evidence | Task/backend guidance, existing compiler output, optional analysis/profiling and canonical runtime evidence |
| What controls acceptance? | The task contract and CAKE's evaluation workflow | The protected driver, backend-specific checks and host KEEP/REVERT policy |
| What can change in the compiler? | A separate reviewed maintenance loop can extend CAKE's environment | An ordinary campaign changes implementation code under the existing toolchain; it does not require extending the compiler |

For example, reducing memory wait might lead a CAKE agent to revise pipeline roles or staging. A Forge agent using Gluon could revise element layout and launch choices. Both are physical implementation decisions. This comparison does not imply that Gluon lacks low-level control or that KernelForge lacks analysis. [CAKE §§2–4](https://arxiv.org/abs/2608.12629v1), [KernelForge backend inventory](../../research/approaches/KernelForge.md)

## 2. Give the agent a real optimization task: Gluon softmax

The pinned repository ships `src/kernelforge/examples/gluon-softmax-forge-loop`. It deliberately starts with a conservative layout and asks the agent to improve the kernel while preserving `softmax(x)` and the protected driver.

The mathematical job normalizes each row:

```text
For row x:
    shifted = x − max(x)
    numerator = exp(shifted)
    output = numerator / sum(numerator)

Constructed four-element illustration:
    x          = [0, 0, ln(2), ln(4)]
    numerator  = [0.25, 0.25, 0.5, 1]
    sum        = 2
    output     = [0.125, 0.125, 0.25, 0.5]
```

The four-element row explains the arithmetic. The actual driver scores `(1024, 256)` and `(4096, 1024)` FP16 matrices, with FP32 internal normalization/reduction. The baseline is already fused: it loads a row, normalizes it and stores the result in one kernel. The optimization we follow is a layout/launch change, not discovering softmax fusion. [Shipped kernel](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/gluon-softmax-forge-loop/softmax_kernel.py), [task instructions](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/gluon-softmax-forge-loop/program.md)

## 3. Inspect the concrete source choices

These are shortened excerpts from the shipped baseline. Imports, argument plumbing and the kernel body are omitted. AMD source, MIT license.

```python
# Baseline defaults in softmax_kernel.py
_NUM_WARPS = 4
_SIZE_PER_THREAD = 1

# Inside the Gluon kernel:
layout: gl.constexpr = gl.BlockedLayout(
    size_per_thread=[SIZE_PER_THREAD],
    threads_per_warp=[64],
    warps_per_cta=[NUM_WARPS],
    order=[0],
)
```

Gluon's layout describes how a row's elements are distributed over registers, lanes and warps. This example targets CDNA, with 64 lanes per wavefront. The code uses the API name `num_warps`; the 64-lane arithmetic here is target-specific.

The host helper starts from four warps and increases the count until the declared layout covers the padded row:

```python
num_warps = _NUM_WARPS
size_per_thread = _SIZE_PER_THREAD
while size_per_thread * _WAVEFRONT * num_warps < block_size:
    num_warps *= 2
block_size = max(block_size, size_per_thread * _WAVEFRONT * num_warps)
```

For a width of 1,024, `block_size = 1024`. With one element per thread, four warps cover only `1 × 64 × 4 = 256` elements. The helper doubles to eight, then sixteen warps. The resulting declared tile is `1 × 64 × 16 = 1024`.

## 4. Propose a specific edit

The following is a **constructed candidate**, not a recovered agent patch or reported successful run. It retains the baseline settings for the narrow scored case and uses four elements per thread for the wide one:

```diff
 num_warps = _NUM_WARPS
-size_per_thread = _SIZE_PER_THREAD
+size_per_thread = 4 if n_cols == 1024 else _SIZE_PER_THREAD
 while size_per_thread * _WAVEFRONT * num_warps < block_size:
     num_warps *= 2
```

The existing loop now stops at four warps for a width of 1,024, since `4 × 64 × 4 = 1024`. The 256-column case retains one element per thread and four warps. Other widths follow the original path. This is a declared shape specialization within the kernel's existing public interface.

<div class="ownership-viz" role="img" aria-label="Illustrative element ownership for a 1024-element row. Before: sixteen 64-lane warps, one element per thread. Candidate: four 64-lane warps, four contiguous elements per thread."><section><h3>Baseline · wide row</h3><p>16 warps × 64 lanes × 1 element</p><dl><dt>Warp 0, lane 0</dt><dd>column 0</dd><dt>Warp 0, lane 1</dt><dd>column 1</dd><dt>Warp 0, lane 2</dt><dd>column 2</dd><dt>Warp 0, lane 63</dt><dd>column 63</dd></dl><p>Warp 1 covers 64–127; …<br>warp 15 covers 960–1023.</p></section><section><h3>Candidate · wide row</h3><p>4 warps × 64 lanes × 4 elements</p><dl><dt>Warp 0, lane 0</dt><dd>columns 0, 1, 2, 3</dd><dt>Warp 0, lane 1</dt><dd>columns 4, 5, 6, 7</dd><dt>Warp 0, lane 2</dt><dd>columns 8, 9, 10, 11</dd><dt>Warp 0, lane 63</dt><dd>columns 252–255</dd></dl><p>Warp 1 covers 256–511; …<br>warp 3 covers 768–1023.</p></section></div>

*The drawing illustrates logical ownership for this blocked layout, not a dump of generated instructions or measured memory transactions.*

This changes work distribution while retaining the row operation, one-program-per-row scheme, masks and FP32 internal computation. It may make wider per-thread accesses possible and change reduction communication/resource use. The baseline can already have coalesced accesses across lanes, so the argument is not simply “uncoalesced becomes coalesced.”

The candidate could also lose: more live values per thread can increase register pressure; fewer participating threads can change available parallelism; the compiler may generate an unfavorable implementation. Inspecting source does not establish a speedup or a particular load instruction. Those are questions for the generated code and measurement.

## 5. Follow the candidate into the host's decision

The agent edits `softmax_kernel.py`; the Gluon/Triton toolchain compiles it. The protected driver imports `softmax(x)`, compares its result with `torch.softmax`, and measures the declared cases through its graph harness. KernelForge then applies its canonical gate rather than accepting the agent's narrative.

| Observation after this edit | What the host can conclude |
| --- | --- |
| The new layout does not compile | Reject this candidate and return the compiler failure as evidence |
| It compiles but fails the declared numerical checks | Reject; a timing improvement cannot compensate for that failure |
| Checks pass but the aggregate improvement is insufficient | Do not KEEP this candidate |
| Checks pass and canonical measurements meet the configured gate | It can become the incumbent for this campaign's task contract |

For the narrow case, launch/other fixed overhead can dominate. A layout change targeted at the wide case need not improve both cases. Changed reduction order can also change rounding, even though the mathematical formula is unchanged. The fixed numerical contract and both scored cases therefore remain relevant. [Shipped driver](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/gluon-softmax-forge-loop/driver.py)

No timing is invented for this candidate. The examples index separately reports a 1.56× wide-case gain, but it does not ship the optimized patch; the inspected description does not establish that the exact edit above produced that number. This walkthrough therefore uses the shipped starting point and a transparent hypothesis, not a fabricated success story. [Pinned examples index](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/README.md)

## 6. Recognize the range of possible work

The Gluon task also points to layout/warp coupling, supported AMD buffer operations and work-per-program changes. Each has its own legality, compiler-version and performance questions. These are instructions for an agent to investigate, not built-in transformations that the framework guarantees will win.

Other declared campaigns broaden the scope: Triton source softmax can tune launch choices; a Triton-to-FlyDSL task first ports for correctness and then optimizes; fusion tasks can author eligible implementation/integration changes. Changing language is not permitted arbitrarily inside the current Gluon task. The task/backend contract determines the allowed surface.

KernelForge's contribution is organizing and checking that search across existing implementation toolchains. CAKE's distinctive contribution is co-designing the schedule representation, compiler feedback and agent environment. Their capabilities overlap: both can expose low-level choices and both still need runtime evidence.

The remaining example goes lower: it follows an existing kernel into assembly and back into its original launcher. That path explains how the framework could test direct instruction edits without inventing a second high-level compiler.


## 7. Start with vector addition and an independent checker

The task is FP32 elementwise addition. An illustrative input makes the contract visible:

```text
x = [1, -2, 0, 4]
y = [3,  5, 0, -1]
required output = [4, 3, 0, 3]
```

An ordinary masked Triton kernel loads valid elements, adds them and stores the result. The driver launches that implementation and checks it against its oracle. The arrays above are constructed explanatory values, not the shipped test dataset.

The campaign includes the workspace, kernel path, driver path, backend, target, task context and budget. The driver is part of the task contract rather than a file the optimizer may quietly weaken.

## 8. Capture one fixed specialization

For assembly editing, the adapter first resolves a fixed Triton specialization. Autotuning or heuristic choices must already be resolved. It captures the full AMDHSA assembly and specialization metadata while retaining the original caller's argument handling, constexprs and stream behavior.

<div class="data-flow artifact-flow" aria-label="Triton source to assembly to object to AMD code object to original launcher"><div><strong>Triton source</strong><span>fixed specialization</span></div><b aria-hidden="true">→</b><div><strong>Full .s</strong><span>instructions + metadata</span></div><b aria-hidden="true">→</b><div><strong>.o</strong><span>llvm-mc</span></div><b aria-hidden="true">→</b><div><strong>.hsaco</strong><span>ld.lld</span></div><b aria-hidden="true">→</b><div><strong>Original launcher</strong><span>bound to candidate</span></div></div>

Triton IR and LLVM IR exist inside the upstream compiler, but this adapter's editable checkpoint is final AMD assembly. Calling it a generic MLIR-editing harness would misidentify the artifact being changed. [Shipped example](https://github.com/AMD-AGI/Hyperloom/tree/40b68c4b6f5becd51919855d9e9b283fa07f4602/examples/triton2asm-vector-add), [Triton adapter](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/triton.py)

## 9. Prove that the edited path is actually consumed

Before trusting a search, the preparation procedure establishes an unchanged assembly roundtrip. It also uses negative controls:

| Preparation action | Expected observation | What it checks |
| --- | --- | --- |
| Rebuild unchanged assembly | Original and rebuilt path satisfy the task checks | The adapter can roundtrip the specialization |
| Inject an assembler error | Build fails | The declared assembly source is consumed |
| Inject wrong/no-op execution | Correctness check fails | The checker can distinguish a bad candidate |
| Restore the real candidate | Checks pass again | Controls did not silently remain in the workspace |

These tests address a dangerous experimental error: editing a file while the launcher still executes a cached original binary. They do not prove all-input correctness. [Preparation source](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/prepare.py)

## 10. Give the coding agent a bounded edit surface

In this assembly campaign, the agent edits the declared `.s`; the launcher, manifest, oracle, specialization and ABI remain fixed. A hypothetical edit could change an instruction sequence or resource use while retaining the contract. This walkthrough does not invent a winning vector-add rewrite.

Providers such as Claude or Codex supply coding sessions. Kernel backends determine the implementation surface and domain guidance. A provider and a backend are separate choices: “Codex” does not tell us whether the agent edits Triton source, HIP or assembly.

The host collects the candidate, checks protected state, forces relevant rebuilds and performs canonical evaluation. Agent-written claims about a timing are not the acceptance measurement. Multiple reasoning lanes may work in separate workspaces; inspected device measurements are serialized through a queue.

## 11. Rebuild and reconnect the result

Reassembly requires target directives, kernel descriptors and metadata. `llvm-mc` produces a fresh `.o`; `ld.lld` links a `.hsaco` code object. The Triton adapter constructs a distinct compiled-kernel object for the caller rather than replacing a shared JIT cache entry in place.

Changing a dtype, constexpr or compilation option changes specialization identity and requires a separate compatible campaign. Otherwise an apparent improvement might compare different programs or launch contracts. [Assembly compiler](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/compiler.py)

## 12. Run the finite validation contract

The vector-add example checks random/unit/near-zero/zero inputs, exact results, input preservation, a nondefault stream and graph replay after inputs change. Its numerical evidence covers eager/graph modes and repeated execution.

If the output accidentally stays `[4, 3, 0, 3]` after inputs change, replaying the old result would fail a meaningful test. That is more informative than seeing a candidate compile successfully. It still tests finite cases, not arbitrary assembly equivalence.

Assembly campaigns use an additional task-suite gate; generic source backends use their driver gate. The actual contract is backend-specific. [Example driver](https://github.com/AMD-AGI/Hyperloom/tree/40b68c4b6f5becd51919855d9e9b283fa07f4602/examples/triton2asm-vector-add), [gate selection](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/scoring.py)

## 13. Let the host decide KEEP or REVERT

For each scored case, a speedup ratio compares pristine time with candidate time. The campaign aggregates ratios and collects three canonical score measurements. The admission margin depends on spread and has a minimum threshold; assembly adds its task and aggregate-time conditions.

An **illustrative** two-case comparison explains why aggregates need care:

| Case | Pristine time | Candidate time | Ratio |
| --- | ---: | ---: | ---: |
| Small | 2 μs | 1 μs | 2.0× |
| Large | 100 μs | 110 μs | 0.909× |

The arithmetic mean of ratios is about 1.455×, even though the large case regresses. A campaign score is therefore not a universal no-regression guarantee. This table is not a KernelForge run or a complete simulation of its acceptance gate.

Accepted candidates become the new incumbent; others are discarded/reverted. The record retains attempts, outcomes and context. [Canonical verdict](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/attempt_verdict.py)

## 14. Separate campaign output from a compiler improvement

The campaign can return a selected implementation/patch, measurements, history and resumable state. Knowledge-base export is not the same as a portable executable archive. If invoked through Hyperloom, the patch still needs surrounding-workload integration and measurement.

This path is especially relevant to our compile–rewrite–rebind idea. However, AMD code objects, ROCm tools and final assembly are not substitutes for Ascend's IR checkpoints and object/runtime contracts. The fact that a binary edit improves one kernel does not automatically identify a general compiler pass.

Further reading: [full audit](../../research/approaches/KernelForge.md), [interface inventory](../../research/approaches/KernelForge%20-%20Interface%20inventory.md), [campaign overview](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/docs/kernelforge/what-is-kernelforge.md).


---

# AgentPRO

AgentPRO asks what additional optimization becomes justified after generated code and fresh observations are available. Its playlist example makes the distinction between changing model-generation boundaries and removing tool work particularly concrete.

## 1. Establish the data already in hand

Suppose the current authorized library snapshot contains a playlist record with `song_ids = [17, 23, 41]`. These IDs are illustrative. A later piece of generated code wants the membership IDs, but proposes fetching a full playlist response again.

```python
# Before: fetch full data to extract only IDs.
response = read_playlist(p)
ids.update(song["id"] for song in response["songs"])

# After: supply the supported membership-ID view.
response = membership_id_view(p)
ids.update(song["id"] for song in response["songs"])
```

Both consumers produce `{17, 23, 41}` under the stated conditions. The view is not a replacement for every field in a full playlist response.

## 2. Locate the exact operation in the authors' figure

![Original AgentPRO generation-region and playlist example](assets/agentpro-figure2.png)

*Original Figure 2, PDF p.4. Read the region changes and the operation rewrite separately.*

The example's operation rewrite removes four planned playlist reads while preserving ID processing and 79 song-detail reads. A fresh model call remains. It does not establish a model-call or generated-token saving from this read replacement alone. [§4.4](https://arxiv.org/html/2611.00628v1)

The top of the figure groups compatible generation duties into regions. That can change model-generation boundaries. The lower read substitution changes dispatched tool work. The two transformations affect different costs even when they coexist in one execution.

## 3. Check what makes the substitution valid

| Current fact / consumer | Decision |
| --- | --- |
| Consumer only needs membership IDs; snapshot and authorization remain applicable | The restricted view can satisfy the supported consumer |
| Consumer later needs `playlist.name` | Keep/fall back to a read supplying that field |
| Membership changed since the observation | Revalidate or fetch current data |
| Consumer depends on unsupported order, aliasing or mutations | The restricted rewrite is not justified by this example |

The opportunity becomes visible between generation and dispatch: the system can inspect the concrete operation and current observation. A prior high-level plan alone may not expose that exact redundant read.

## 4. Carry evidence into later executions carefully

![Original AgentPRO shared infrastructure and proposed extensions](assets/agentpro-figure4.png)

*Original Figure 4, PDF p.6. The bottom box explicitly identifies proposed extensions.*

JIT decisions use initial plans/contracts; adaptive checks use current generated code and observations; PGO reuses prior evidence after checking current applicability. An old successful rewrite is a candidate rule whose conditions must still hold.

The prototype implements bounded guarded mechanisms. Its implementation-status table states that the general safe-point adaptive recompilation design is not implemented. Read the architecture as implemented parts plus explicit proposed extensions, rather than a complete general effect-aware compiler. [§4.7 and Table 3](https://arxiv.org/abs/2611.00628v1)

## 5. Name the result precisely

For this example the result is an eligible operation replacement and evidence explaining why a particular tool read can be avoided. Model generation, tool dispatch and downstream work remain separately accountable. This is the useful pattern to discuss before comparing aggregate token or latency results.

Further reading: [existing review](../../papers/AgentPRO.md), [original paper](https://arxiv.org/abs/2611.00628v1).


---

# Stanford / Gimlet and agent IR

This chapter changes the question from “which calls should run?” to “what information must a compiler see to place the work across resources?” The Stanford/Gimlet paper is a system-design proposal with preliminary evaluation, not a released general-purpose agent dialect established by our review.

## 1. Start with a visible request dependency

Use a **constructed** document-answering application: retrieve relevant passages, prepare a prompt, invoke a model and return a response. Retrieval must supply the passages before the model can use them. Different resources may suit retrieval, prompt preparation and model execution.

```text
Question → retrieve passages → build prompt → llm.call → response
             tool / CPU work                   accelerator work
```

The arrow into `llm.call` hides more work than a scheduler may want to treat as one indivisible block.

## 2. Inspect the authors' successive representations

![Original Stanford and Gimlet Figure 7](assets/workflow-ir-figure7.png)

*Original Figure 7, PDF p.16, Efficient and Scalable Agentic AI with Heterogeneous Systems.*

Read panel (a) as a high-level interface naming an agent, tools and memory. Panel (b) exposes agent-level model/tool operations and dependencies. Panel (c) exposes more detailed model execution, including prefill/decode, expert-related work and communication.

Prefill processes the input prompt; decoding produces subsequent output tokens. Decomposing them exposes different resource demands. It does not make them independent or remove the state that must pass between them. The paper proposes cost-aware placement across heterogeneous resources. [§§4–5](https://arxiv.org/abs/2507.19635v1)

## 3. Ask what a new placement costs

Suppose an execution arrangement moves a component to a different device. The calculation must include its compute behavior, memory needs, data transfer and resource availability. A fast isolated device operation can lose its advantage after transfer or coordination.

The possible output is an execution arrangement across resources. Figure 7 is an architectural illustration, not an exported runnable artifact in the reviewed material. Encoding a call as an operation does not automatically provide trustworthy effects, dependency rules or a cost model.

## 4. Distinguish a separate MLIR artifact example

The LLVM Colombia workshop slides, *Compiling Agentic AI Programs for Dataflow Execution*, describe an AIS DSL/dialect and serialize an `ExecutionDag v3`. Its slide 14 is useful for following a representation into a runtime artifact. This is separate work, not Stanford/Gimlet's implementation.

Its prompt-merging illustration changes interaction structure; it does not demonstrate semantic equivalence. Quality-aware optimization and production-data testing are listed as future work. Some illustrated SSA examples are design sketches rather than executable fixtures. [Official slides, pp.13–15](https://llvm.org/devmtg/2026-01/slides/compiling-agentic-ai-dataflow-mlir.pdf)

## 5. Keep the two uses of MLIR apart

An agent-level operation can represent a model invocation or a tool dependency. Tensor/device IR represents arithmetic, memory and kernel execution inside an implementation. Both can participate in one stack, but optimizing the former does not itself optimize every tensor kernel beneath it.

The Stanford/Gimlet evaluation combines empirical inputs with modeling and explicitly calls its results preliminary. That qualification matters when discussing a deployable compiler. [Original paper](https://arxiv.org/abs/2507.19635v1)

Further reading: [existing review](../../papers/Agentic%20Heterogeneous%20Systems.md), [LLVM Colombia review](../../research/Agentic%20MLIR%20-%20LLVM%20Colombia.md).


---

# Fusion and compiler responsibilities

Fusion changes boundaries between tensor computations. A numerical example lets us discuss the possible saved work before attaching the names TensorRT, CUTLASS, Inductor or MLIR-TensorRT.

## 1. Compute the result in separate stages

Use these **constructed small matrices**:

```text
A = [[1, 2],       B = [[1, 0],       bias = [-2, 1]
     [3, 4]]            [0, 1]]

G = A @ B        = [[ 1, 2],
                       [ 3, 4]]
H = G + bias     = [[-1, 3],
                       [ 1, 5]]
Y = relu(H)      = [[ 0, 3],
                       [ 1, 5]]
```

The bias broadcasts over rows. ReLU replaces each negative value with zero. A separate implementation could materialize G and H between kernel launches.

<div class="data-flow" aria-label="Separate GEMM, bias and ReLU execution"><div><strong>GEMM</strong><span>write G</span></div><b aria-hidden="true">→</b><div><strong>Bias</strong><span>read G, write H</span></div><b aria-hidden="true">→</b><div><strong>ReLU</strong><span>read H, write Y</span></div></div>

## 2. Change the output-processing boundary

An eligible implementation can apply bias and activation as a supported GEMM epilogue before storing Y. Our final output remains `[[0, 3], [1, 5]]` under the example's arithmetic contract.

<div class="data-flow" aria-label="Fused GEMM epilogue writes the final output"><div class="wide-node"><strong>GEMM with supported bias + ReLU epilogue</strong><span>accumulate → add bias → apply ReLU → write Y</span></div></div>

This can remove intermediate global-address-space writes/reads and launch boundaries. For four-element G and H, the conceptual separate path has four writes and four reads per intermediate. Removing both avoids sixteen element transfers at that abstraction level. Cache behavior means this is not automatically sixteen HBM transfers. Nor does the arithmetic count establish a speedup.

The legal substitution depends on shapes, layouts, numerical behavior, side uses and available implementations. If another consumer needs G, simply deleting G is not valid. [TensorRT fusion catalogue](https://docs.nvidia.com/deeplearning/tensorrt/latest/performance/fusion-catalog.html), [CUTLASS operator documentation](https://docs.nvidia.com/cutlass/4.8.1/media/docs/operators/overview.html)

## 3. Place each tool at its actual decision layer

| System | In this example, what it may decide | Artifact to inspect |
| --- | --- | --- |
| CUTLASS / CuTe | Construction of a specialized kernel, including supported tiles/layouts/pipelines/epilogues | Kernel implementation |
| TensorRT | Supported network fusion and tactic selection during engine build | Inference engine and selected implementation |
| TorchInductor | Lowering, scheduling and fusion of captured tensor operations | Generated implementation code |
| MLIR-TensorRT | Backend clustering and host/runtime lowering for tensor IR | Executable artifacts across selected backends |

One engine or backend cluster can contain multiple kernels. CUTLASS provides kernel construction rather than deciding every whole-model partition. [MLIR-TensorRT overview](https://github.com/NVIDIA/TensorRT-Incubator/blob/e5b2b59572155f4259cf8bc8a9d220600f054949/mlir-tensorrt/README.md)

## 4. Separate permission to fuse from a reason to fuse

A fusion can preserve the required computation yet be slower because it loses a tuned library kernel, increases resource pressure or changes scheduling. Inductor's source separates admissibility and profitability-related paths. Its settings and template cases determine when it benchmarks; “it benchmarks every fusion” is inaccurate. [Pinned `can_fuse`](https://github.com/pytorch/pytorch/blob/caed88e4045a5c647c9e09505bfa7bbb08137f5b/torch/_inductor/scheduler.py#L11077), [pinned `speedup_by_fusion`](https://github.com/pytorch/pytorch/blob/caed88e4045a5c647c9e09505bfa7bbb08137f5b/torch/_inductor/scheduler.py#L7959)

For a missed-optimization investigation, inspect the graph, selected implementation and actual execution. An unfused source fragment alone does not establish a compiler defect. This particular example is a learning aid, not a newly found Ascend issue.

Further reading: [local source review](../../research/Graph%20compilers%20and%20fusion%20-%20TensorRT%20MLIR%20Inductor%20CUTLASS.md).


---

# TileRT

TileRT's public architecture descriptions focus on tile-level execution and low-latency model serving. The useful question is what happens between pieces of device work, beyond the fusion of a bias or activation into one operator.

## 1. Follow two dependent tiles

Consider a **constructed** computation where an operator produces tiles 0 and 1, and a downstream operation can consume a tile once its own dependencies are ready.

```text
Coarse boundary:
    Finish producer work → finish boundary coordination → start consumer.

Eligible tile-level overlap:
    Produce tile 0 → tile 0 becomes ready → consume tile 0.
    Meanwhile, independent producer work can prepare tile 1.
```

Whether this overlap is legal depends on actual dependencies and storage lifetime. The example does not assert that every model operation streams this way or that every intermediate stays on chip.

## 2. Read the execution-worker illustration

![Original TileRT tile and worker architecture](assets/tilert-workers.png)

*TileRT Team, “Speed as the Next Scaling Law.” Original public architecture image.*

Locate the operator decomposition, tile tasks and execution workers. The authors describe persistent execution with overlap among computation, data movement and communication. Persistent workers stay active across pieces of work rather than requiring an equivalent host launch for every piece. [Architecture article](https://www.tilert.ai/blog/speed-as-the-next-scaling-law.html)

This is the authors' architecture account. Our review covers selected public wrappers and descriptions, not an audit of every compiler/backend component.

## 3. Follow a request through a real serving boundary

![Original TileRT and vLLM prefill/decode integration diagram](assets/tilert-vllm.png)

*TileRT Team, “From Raw Speed to Composability.” Original public integration figure.*

Take a request marked as latency-critical. In the diagram, the router marks transfer parameters. It still goes through the shared vLLM prefill pool. The connector directs its state transfer to a TileRT decode pool. Unmarked requests can follow the native path to a vLLM decode pool.

Prefill processes the supplied prompt; decode generates subsequent tokens using the accumulated state. Transfer and ownership between those phases matter even when the decode engine is fast. The diagram shows cooperation between engines, not the entire serving system turned into one GPU kernel. [Integration article](https://www.tilert.ai/blog/tilert-vllm-disaggregation.html)

## 4. Distinguish the metrics before discussing a gain

| Observation | Metric it could affect | What it does not establish alone |
| --- | --- | --- |
| Smaller gaps between decode operations | Time per output token for a request | Best total throughput under heavy concurrency |
| More requests sharing a batching engine | Aggregate output tokens/s | Lowest latency for each individual stream |
| Faster state transfer | Prefill/decode transition contribution | Faster arithmetic inside every kernel |
| Different multi-token prediction settings | Tokens produced per iteration and output timing | A compiler-only effect |

Public Python loading code selects compatible backend libraries and model support. It does not establish that the full implementation is available as source. Any numerical comparison needs model, precision, hardware, context, concurrency, MTP settings and baseline. [Pinned loader](https://github.com/tile-ai/TileRT/blob/0ea19371f120977761bfa0cf6a2d08415d8fce0e/tilert/__init__.py)

The change being discussed is device/runtime scheduling within a serving contract. It is separate from changing the number of LLM calls in an agent workflow.

Further reading: [local review](../../research/TileRT%20-%20Tile-level%20execution%20and%20cross-layer%20scheduling.md).


---

# Megakernel boundaries

The paper *One Megakernel is Not Enough* asks which boundaries should remain in streaming inference. It gives a useful counterexample to treating maximum fusion as a universal objective.

## 1. Define the output that must arrive first

For speech generation, time to the first audio output matters before the full response is finished. A plan that minimizes total work is not automatically the plan that publishes that first useful output earliest.

The paper considers supported execution layouts for its models. These are implementations to choose among, not arbitrary fused kernels synthesized from scratch.

![Original megakernel Figure 1 execution layouts](assets/megakernel-figure1.png)

*Original Figure 1, PDF p.1. Representative NH-TTS layouts from the paper's design space.*

## 2. Follow the phases in the concrete NH-TTS example

![Original three-megakernel phase and CTA diagram](assets/megakernel-figure3.png)

*Original Figure 3, PDF p.3. The 88/44 CTA split belongs to this NH-TTS batch-32 case.*

The diagram separates a prefill megakernel that runs once from two recurring stages that run M times. Stage 0 uses 88 CTAs; stage 1 uses 44. A CTA is a cooperative thread block and part of the launch/resource allocation.

Preserving the boundary lets the phases have different resource budgets. A monolithic launch has different resource-lifetime and scheduling constraints. This is a more specific explanation than “splitting adds parallelism”: the useful boundary depends on the phase and its publication dependencies.

## 3. Estimate choices from reusable measurements

The planner consumes conventional-graph profiles, standalone service measurements and supported implementation/resource contracts. It constructs region/tile and event models to rank compositions and applicable sharing policies for first publication.

```text
Baseline/component measurements
    + supported region and resource contracts
    → estimate candidate first-publication behavior
    → rank supported compositions
    → validate the selected implementation.
```

The intended economy is avoiding an end-to-end run of every candidate during selection. This is not hardware-free search: baseline and component measurements are inputs. It is also not an exact predictor of every p95 behavior. [Paper §§III–IV](https://arxiv.org/abs/2610.35336v1)

## 4. Read the result with its objective attached

![Original NH-TTS result comparison](assets/megakernel-figure2.png)

*Original Figure 2, PDF p.1.*

For NH-TTS, batch 32 on H100 NVL, the three-megakernel design reports 21.4% lower mean batch-p95 time to first audio than the evaluated monolith. The planner selects the measured best supported design in all thirteen evaluated model/batch cases. Those are bounded results over the evaluated implementation set, not a statement that every model needs three kernels. [Paper, evaluation](https://arxiv.org/abs/2610.35336v1)

## 5. Relate this back to the other chapters

Like FlowCompile, this work reuses component evidence to rank combinations. The measured components and composed model are different. Like TileRT, it concerns persistent/tiled device execution, but its objective includes deciding where boundaries remain useful.

The authors list NVIDIA affiliations. That does not identify every unnamed “NVIDIA megakernel” reference in another presentation as this exact work. The original proprietary example's identity remains unconfirmed.

Further reading: [local review](../../papers/Megakernel%20Boundaries.md), [original paper](https://arxiv.org/abs/2610.35336v1).


---

# Compare one artifact at a time

The systems become easier to distinguish when we name the thing that changes and the evidence required afterward. Several can coexist in one stack without doing the same job.

## 1. Put the outputs beside one another

| Work | Input followed here | Main changed/output artifact | Evidence to inspect |
| --- | --- | --- | --- |
| FlowCompile | Structured multi-agent solver and labeled examples | Reusable model/budget/structure configurations | Component profiles, proxy ranking and held-out workflow quality/latency |
| Agent JIT | Restaurant-counting task and contracted tools | Task-specific code plan and schedule | Contract checks, actual task outcome, execution timing |
| CAKE | Fixed kernel contract and hardware | Hardware-explicit schedule; reviewed compiler-environment extensions in the outer loop | Compiler feedback, output checks, timing and broader dispatch tests |
| Hyperloom | Serving mission and baseline | Accepted settings/framework/kernel integration | Whole-workload checks and baseline/final context |
| KernelForge | Gluon softmax layout or assembly campaign, with a protected driver | Selected implementation or assembly patch | Canonical build/check/measurement verdict and history |
| AgentPRO | Pending generated operation and current observation | Guarded workflow-region/operation changes | Applicability guards, preserved consumers and task outcome |
| Stanford/Gimlet | Mixed model/tool execution graph | Proposed decomposition and resource placement | Dependency/cost contracts and system validation |
| Fusion toolchains | Captured tensor computation | Kernel, engine or multi-backend executable artifacts | Eligibility, selected implementation and measured execution |
| TileRT | Supported model and serving setup | Tile-level execution and decode integration | Request/load metrics and backend/integration conditions |
| Megakernel planner | Supported regions and measured services | Ranked boundary/resource-policy choice | First-publication prediction and measured selected designs |

## 2. Trace one hypothetical investigation through several layers

An engineer could run a kernel-discovery agent using a model/budget configuration chosen through a FlowCompile-like study. A CAKE-like interface could expose schedule decisions to that agent. A KernelForge-like host could own candidate builds and acceptance. A Hyperloom-like outer loop could test integration into a serving workload.

That is an **illustrative composition**, not an integration released by these projects or an adopted plan for our framework. Each boundary needs an actual adapter and a compatible evidence contract.

## 3. Keep the next research questions explicit

For our Ascend work, the relevant questions remain open: what agent context is sufficient, which IR edits are legal/useful, how candidates continue through compilation, how outputs are validated, which metric ranks them and which records make an experiment reproducible across environments.

A visually improved IR fragment, a faster kernel and a faster serving workload are different observations. The document's examples explain mechanisms without treating those observations as interchangeable success criteria.

Use the [original reference companion](../ai-performance-reference-companion/index.html) for the shorter lookup entries. Follow each chapter's source links for the versioned work and deeper vault reviews. The walkthrough does not mark the project's research questions as solved.
