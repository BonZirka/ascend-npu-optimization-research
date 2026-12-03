# Workflow optimization explained

Reading notes corresponding to the presentation.

## 1. Workflow optimization explained

This revision explains workflow optimization through concrete requests, returned records and code changes. The restaurant task and plan examples come from Agent JIT Appendix F; store names and review counts are illustrative input fixtures. The music-library rewrite is adapted from AgentPRO section 4.4, with illustrative song IDs. The invoice is a constructed business example. FlowCompile assignments are transcribed from the authors' Figure 1. The parallel research example uses real paper facts but is an authored assignment, not a captured multi-agent run. No runtime or cost result was measured for this deck.

## 2. One request, five records, one answer

Agent JIT Appendix F uses a task asking how many of the first five restaurants have fewer than twenty reviews. Here we provide a complete illustrative input: 8, 27, 12, 40, 19. The names and numbers are invented fixtures, not captured benchmark output. A list tool returns records; ordinary code filters the counts below twenty and obtains 3. The three matching values are 8, 12, 19. This is the concrete computation whose orchestration can be optimized. A model may help generate the procedure, but seeing each number is not required to write the filter. The table shows projected fields from a tool response, not the full API schema.

Sources:

- https://arxiv.org/html/2605.21470v2#A6

## 3. One unnecessary model call, removed

Agent JIT Appendix F presents a valid but suboptimal plan that computes a count, then invokes ai_eval merely to express the known number. Its selected code-plan example formats the answer using ordinary code. This slide isolates that final difference and holds the five input records fixed; it does not equate the full paper plans, which also differ in their selection/navigation code. The count is already three. On the left an extra model request is asked to turn that number into text. On the right a formatted string does that directly. Plan generation may still use a model. The saving being illustrated is the removal of this execution-time formatting request, not the elimination of all LLM use or a measured speedup.

Sources:

- https://arxiv.org/html/2605.21470v2#A6

## 4. Generated code, executed with new data

This code adapts Agent JIT Appendix F Plan C. Tool names and the counting logic follow the paper, while the output wording is shortened. The model writes the procedure before these illustrative records arrive. At execution, goto_home establishes the home-page state and list_all_stores supplies structured records. The same loop counts 3 qualifying entries in the first fixture and 4 in the second fixture, without regenerating the plan. This is why a data dependency need not imply another model decision. Failures, absent fields and additional interface conditions still require handling; this excerpt explains the successful path rather than providing a complete application.

Sources:

- https://arxiv.org/html/2605.21470v2#A6

## 5. Parallel research with concrete assignments

This is a worked research request using real paper facts: compare the object edited by CAKE with the object compiled by Agent JIT. One research task reads CAKE sections 2–4 and returns GPU schedules with its source. Another reads Agent JIT section 3 and returns executable tool plans with its source. The lead can combine those two sourced records into the displayed distinction. The assignments can proceed independently because neither paper fact requires the other task to finish. This is an authored assignment illustrating the orchestrator/worker pattern described in Anthropic's production Research account, not a captured Claude execution or a new performance result. The short comparison concerns one aspect of each system, not their full architectures.

Sources:

- https://www.anthropic.com/research/multi-agent-research-system
- https://arxiv.org/abs/2608.12629v1
- https://arxiv.org/abs/2605.21470v2

## 6. Reuse playlist IDs instead of fetching them again

AgentPRO section 4.4 replaces a restricted playlist read with a current membership-ID view. This slide gives that operation a concrete illustrative value: p.song_ids contains 17, 23, 41. The before and after excerpts keep the ID consumer unchanged. Both populate the candidate set with the same three IDs under the stated assumptions; the after view does not claim to reproduce every field of a playlist response. The replacement is permitted only for the supported ID-only consumer and valid current membership/authorization/data scope. The original API remains a fallback. The paper's Figure 2 reports four playlist reads removed with 79 song-detail reads retained; the song IDs displayed here are invented fixtures rather than those task IDs.

Sources:

- https://arxiv.org/html/2611.00628v1#S4.SS4

## 7. An invoice becomes fields, arithmetic and a check

This constructed invoice has 10 units at €12, a twenty-percent VAT rate, order PO-17 and a stated total of €144. A model can extract fields from an unfamiliar document. Ordinary software can then compare the extracted quantity/unit price with the purchase order and compute subtotal €120, VAT €24 and total €144. Those checks expose specific reasons an extracted record may be wrong, instead of asking a model to repeat exact arithmetic. The example is illustrative, not a FlowCompile deployment or tax/accounting guidance. The connection to workflow optimization is allocating interpretation to a suitable model and deterministic checks to ordinary software.

Sources:

- https://arxiv.org/abs/2605.13647v1

## 8. FlowCompile returns concrete model assignments

The assignments in this table are transcribed from the two example configurations drawn in FlowCompile Figure 1. The five roles remain recognizable, but the selected model size and reasoning-budget label differ. Configuration A uses Qwen3-1.7B/Low for the detailed generator, generator and refiner; its programmer uses 4B/Low and its ensembler 8B/Low. The other illustrated configuration uses 4B/High, 8B/High, 14B/Low, 4B/Low and 8B/High respectively. These are authors' illustration values, not measured speed/accuracy results extracted from a specific evaluation run. FlowCompile profiles/searches choices and retains configurations for different operating preferences. Low and High here are the budget labels shown in that figure.

Sources:

- https://arxiv.org/abs/2605.13647v1 (Figure 1, PDF p.4)

## 9. A concrete tool call rejected before execution

Agent JIT Appendix F Plan A lists stores and then calls get_store_details without navigating to a store. The list tool leaves page_type at home, while get_store_details requires store. The first excerpt therefore illustrates the paper's rejected state-flow pattern. The right excerpt adds goto_store using an ID already obtained from the list response; it is an illustrative correction satisfying this particular state requirement, not the complete selected paper plan or a proof of every condition. A legal call can still be unnecessary: when the list result already contains the needed review_count, the counting plan can avoid fetching details altogether. This separates correctness of composition from whether the extra work is useful.

Sources:

- https://arxiv.org/html/2605.21470v2#A6

## 10. What the research artifacts look like

The table anchors each approach in an artifact rather than a generic optimizer box. Stanford/Gimlet Figure 7 illustrates decomposing llm.call into lower-level prefill/decode and communication operations. FlowCompile Figure 1 shows a concrete model/budget assignment for the programmer role. Agent JIT Appendix F shows returning a known count through ordinary string formatting. AgentPRO section 4.4 describes replacing a restricted playlist read with a membership-ID view. The excerpts are representative and abbreviated; they are not complete runnable inputs to one shared compiler. The Stanford/Gimlet representation remains an architecture illustration with preliminary evaluation.

Sources:

- https://arxiv.org/abs/2507.19635v1
- https://arxiv.org/abs/2605.13647v1
- https://arxiv.org/html/2605.21470v2#A6
- https://arxiv.org/html/2611.00628v1#S4.SS4

## 11. Checks on the worked examples

These constructed counterexamples show why a workflow rewrite needs more than a shorter-looking execution. If review_count is twenty, the under-twenty condition must be false; changing the comparison to less-than-or-equal would count the wrong record. A playlist ID-only view cannot satisfy a later request for the playlist name, so the original read must remain or be used as fallback. get_store_details cannot run in the home state under the paper's contract. If an invoice extractor returns quantity one for the constructed purchase order requiring ten, the exact comparison should flag the mismatch. These are illustrative checks based on the worked records and source contracts, not a newly executed evaluation suite or a general proof of workflow equivalence.

Sources:

- https://arxiv.org/html/2605.21470v2#A6
- https://arxiv.org/html/2611.00628v1#S4.SS4

## 12. One candidate, explicit execution and feedback

This is a concrete illustrative connection to our compiler-investigation framework, not an implemented API or captured report. The pseudocode states the already-determined procedure for a candidate: compile, check if compilation succeeded, validate under the configured fixture policy and measure only an eligible artifact. The sample branch has build.exit_code equal to one and an illustrative undefined-SSA diagnostic. The procedure returns that diagnostic instead of starting validation or an NPU measurement. An agent may then reason about another edit. This demonstrates what can run deterministically between model decisions; it does not settle the project's validation modes, metric, report schema or hardware integration.

## 13. Sources and deeper reading

The main code examples are adapted from Agent JIT Appendix F and AgentPRO section 4.4. FlowCompile Figure 1 supplies exact example model assignments. The parallel assignment uses sourced facts from CAKE and Agent JIT to illustrate the pattern in Anthropic's Research account. Stanford/Gimlet Figure 7 supplies the lower-level agent representation example. Review counts, store names, song IDs, invoice values and the candidate failure are explicitly constructed fixtures. They are not experimental measurements or captured model/tool outputs. All tables, code and diagrams remain editable.

Sources:

- https://arxiv.org/html/2605.21470v2#A6
- https://arxiv.org/html/2611.00628v1#S4.SS4
- https://arxiv.org/abs/2605.13647v1
- https://www.anthropic.com/research/multi-agent-research-system
- https://arxiv.org/abs/2608.12629v1
- https://arxiv.org/abs/2507.19635v1
