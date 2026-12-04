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

![Original Agent JIT planner and scheduler architecture](../assets/agent-jit-figure2.png)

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

Further reading: [existing review](../../../papers/Agent%20JIT%20Compilation.md), [paper implementation overview](https://github.com/agent-jit-compilation/agent-jit-compilation/blob/ad6df6b8d19573efa4a1155951c6a838f6b1b4d7/README.md).
