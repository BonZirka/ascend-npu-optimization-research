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
