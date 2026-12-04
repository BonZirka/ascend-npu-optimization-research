# FlowCompile

FlowCompile chooses how to run an existing structured LLM workflow: which models to use, how much reasoning to allow and which optional stages to execute. It measures components beforehand and reuses those measurements to estimate many complete configurations. Its output is a collection of quality–latency trade-offs for later selection. [Official overview](https://umass-embodied-agi.github.io/FlowCompile/)

This chapter retains the detailed explanation developed in our discussion. It begins with the same mathematical task and carries the numerical example through to deployment.

## 1. Give the workflow a task

The paper's overview asks: convert `(0, 3)` into polar coordinates. The correct answer is `(3, π/2)`. Several solving branches can attempt it before an ensembler combines their candidates.

![Worked mathematical task with concrete candidate outputs](../assets/worked-math.png)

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

![Original FlowCompile Figure 1](../assets/flowcompile-figure1.png)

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

![Hypothetical configuration frontier and a five-second selection limit](../assets/toy-frontier.png)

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

![Published FlowCompile restricted-space frontier-consistency experiment](../assets/published-frontier.png)

*Original Figure 2, PDF p.7. Positions show measured HotpotQA performance in a restricted search space; red marks identify configurations selected by the proxy.*

The authors exhaustively evaluate a restricted space to check whether the proxy selects useful measured trade-offs. One reported HotpotQA operating point changes F1 from 86.29 to 86.69 while reducing latency from 26.5 to 7.8 seconds relative to the full Qwen3-14B workflow. This is workload-specific evidence, not a universal speedup. [§§4.2–4.3 and Appendix E](https://arxiv.org/html/2605.13647v1#S4)

## 9. Account for the preparation cost and weak assumptions

The paper's latency evaluation uses one H100. Its reported profiling setup uses 32 H100s for roughly an hour per benchmark; cached-profile search then runs on a CPU. Those are different stages and resource counts. [Appendix C](https://arxiv.org/html/2605.13647v1#A3)

The important failure mode is changing intermediate-input distributions. A formatter profiled on clean reference answers may receive ambiguous answers after a cheaper generator is deployed. Its old success rate may no longer apply. Correlated mistakes and imperfect aggregation also weaken simple compositions. The paper acknowledges this approximation and focuses on structured workflows with specified interfaces. [Limitations](https://arxiv.org/html/2605.13647v1#A12)

For our compiler-investigation framework, profile-guided allocation of agent models/budgets is a possible study. Useful findings per cost would need its own quality definition and validation. This walkthrough makes no decision to adopt FlowCompile.

Further reading: [existing review](../../../papers/FlowCompile.md), [original paper](https://arxiv.org/abs/2605.13647v1), [official documentation](https://umass-embodied-agi.github.io/FlowCompile/).
