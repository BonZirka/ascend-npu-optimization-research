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

Use the [original reference companion](../../ai-performance-reference-companion/index.html) for the shorter lookup entries. Follow each chapter's source links for the versioned work and deeper vault reviews. The walkthrough does not mark the project's research questions as solved.
