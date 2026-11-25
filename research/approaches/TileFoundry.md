# TileFoundry approach review

**Template:** [[templates/Approach Review]]. **Review date:** 2026-11-25. **Source version:** `178e470fea827d79dad741942d3bcef905adf25a`, the snapshot used in our earlier review. **Review scope:** workflow, CLI/runtime/analysis specifications, selected compiler and analysis implementations, and one recorded optimization campaign; no execution.

TileFoundry equips an external coding agent with program representations, analysis tools and implementation machinery. Its documented outcome is a checked, measured workload implementation. Its most relevant contribution to our investigation is the concrete performance information an agent can query while choosing changes.

## 1. Problem and scope

The user wants a fast implementation of a kernel or model workload on a specified target. Decisions include fusion, tiling, storage, instruction choices and execution decomposition. The reviewed workflow describes the computation, establishes agreement with a reference, then develops and measures an implementation. [Workflow][workflow]

The reviewed target packages include NVIDIA and Apple. The compiler consumes TileFoundry representations. Applying its analyses to existing Ascend MLIR would require a mapping of semantics, accesses and target facts. A faster implementation may suggest a compiler opportunity, but generalizing that transformation into an Ascend pass is additional work.

## 2. Inputs and outputs

| Boundary | Inputs | Outputs |
| --- | --- | --- |
| Agent task | Workload specification/reference, target, dimensions and numerical/performance requirements. | Implementation source and the material needed to check and measure it. |
| Analysis tools | Authored HIR, dimension bindings, target/topology and requested analyses. | Counts, memory/reuse facts, bounds or modeled performance, with structured reporting. |
| Schedule selection | HIR sites, target instruction declarations and explicit choices. | Feasible alternatives, rejected constraints and a finalized TIR program. |
| Execution | Compiled implementation or runtime twin, inputs and comparison protocol. | Observed numerical agreement and runtime measurements. |

The natural-language task belongs to the external agent; the tool APIs receive structured program objects or command inputs. [CLI][cli] [Compiler API][compiler]

## 3. Representation and permitted changes

The semantic HIR describes the workload; scheduling choices connect it to lower-level implementation structure. An agent can revise fusion boundaries, loop/tile organization, buffering and instruction mappings. Scheduling is expressed using TileFoundry's target declarations and schedule APIs.

A **runtime twin** can implement the semantic module's interface and composition using separately authored kernel bodies, including TileLang, CuTe DSL or CUDA. The result need not be produced entirely by TileFoundry's own code generator. This distinction matters when interpreting a successful example as evidence for the compiler versus the surrounding agent workflow. [Runtime contract][runtime]

The documented search develops a workload implementation. There is no required outer loop that modifies TileFoundry's compiler source after each finding.

## 4. Responsibilities

| Actor | Responsibility |
| --- | --- |
| External coding agent | Develop the workload description, inspect analysis results, choose schedules, author implementation code and revise it. |
| Tool/runtime layer | Expose analysis, checking, compilation and measurement facilities with defined inputs and outputs. |
| Compiler/target packages | Implement supported operation semantics, instruction constraints, scheduling/finalization and lowering. |
| Human/operator | Establish the task and requirements and judge whether the final evidence meets the intended use. |

Instruction candidate enumeration returns alternatives and rejection reasons; it is not an automatic ranking of the fastest implementation. The external agent still makes many performance decisions. [Instruction candidates][candidates]

## 5. Workflow and concrete example

The documented workflow has two connected stages:

1. Author HIR and compare it with an external reference until the description agrees.
2. Analyze that program and revise its structure.
3. Inspect target facts and instruction candidates, express a schedule and finalize TIR.
4. Produce an executable implementation and check numerical agreement.
5. Measure performance and revise the schedule when the outcome is insufficient. [Workflow][workflow]

**Recorded example:** the Qwen prefill campaign compares fused GDN scan/normalization with a separate normalization kernel. Its report records a faster fused variant but declines it: the two-CTA exchange could not be expressed as a race-free scheduled implementation, and the numerical result also differed at the stated precision. This is evidence of a concrete acceptance decision in that campaign, not proof of a general fusion classifier. The same record considers split-K and shape-specific plans, accounting for extra reduction and memory costs. [Campaign §§7–9][campaign]

## 6. Analyses and feedback

| Mechanism | Information supplied | Important boundary |
| --- | --- | --- |
| Work/roofline | Operation counts, traffic and target rates identify a limiting resource and time bound. | A bound is not a runtime prediction or measured speedup. |
| Memory/reuse | Traffic, footprints, lifetimes and reuse windows expose capacity and locality questions. | Access semantics and dimensions must be represented. |
| Target performance facts | Compute/memory/link rates and data-in-flight assumptions model execution constraints. | Calibration and coverage determine usefulness. |
| Instruction candidates | Feasible matches and constraint failures. | Feasibility does not establish best performance. |

The implementations make these ideas inspectable: [roofline][roofline], [memory footprints][footprint], [candidate selection][candidates]. The analysis specification distinguishes exact counts, bounds and unknown information. [Analysis contract][analysis]

## 7. Correctness and performance assessment

Checking a description against a reference and checking its executable twin are separate steps. The runtime contract specifies comparison bounds and observable outputs; successful execution comparisons cover the cases and tolerances exercised. They do not establish unrestricted equivalence of arbitrary implementations. [Runtime checks][runtime]

Measured performance follows implementation and checking. Static analysis can guide a candidate or explain a suspected bottleneck, while hardware measurements assess its actual effect. The recorded campaign shows why shape, physical resources and numerical requirements can change a scheduling decision.

## 8. Evidence and limitations

The inspected code establishes that the analysis and compiler interfaces exist at the pinned revision. We have not reproduced the campaign or measured its analysis accuracy.

The memory model does not simulate cache lines or actual miss rates; its capacity reasoning uses an idealized cache model, and the parallel-reuse extension is explicitly unvalidated on hardware. The performance analyses also use approximations. Their value for ranking Ascend rewrites remains an empirical question. [Analysis limitations][analysis]

A recorded agent decision is different evidence from an automated compiler transformation. Performance from a handwritten runtime twin cannot be assigned entirely to TileFoundry lowering. Workload implementation quality also does not by itself demonstrate lower compiler-engineer effort.

## 9. Relevance to AscendNPU-IR

**Candidate adaptation:** expose selected performance facts about existing MLIR rather than immediately building a new compiler or complete hardware simulator.

**Ascend execution resources:** [[research/TileLang-AscendC - Backend and framework relevance|TileLang AscendC/PTO]] and [[research/TileLang-AscendNPU-IR - Backend and framework relevance|TileLang AscendNPU-IR]] provide two distinct backend routes worth studying for a runtime-twin port. The latter exposes generated MLIR and a `bishengir-compile` handoff. These resources do not establish an existing TileFoundry/Ascend integration or provide its missing Ascend target facts; API, toolchain and runtime compatibility still require investigation.

A bounded study could compare direct IR review with the same review supplied with buffer lifetimes, estimated traffic and available parallel work. Keep the model, cases and evaluation contract fixed; count useful checked findings, misleading suggestions, analysis cost and device evaluations. Choose facts recoverable at the selected checkpoint and report missing coverage.

Our observed regressions make fusion/resource tradeoffs a useful starting point. Whether TileFoundry-style facts would have warned about those candidates is still to be tested. See [[questions/Q06 - Metrics for assessing LLVM IR and MLIR improvements]], [[questions/Q08 - Compilation continuation and validation routes]] and [[questions/Q09 - Agent prompt construction and information delivery]].

## 10. Open questions

- Which access, lifetime and scheduling facts survive at each Ascend checkpoint?
- Can a small analysis improve candidate selection without rejecting useful changes?
- How should unknown quantities and approximation limits reach the agent?
- What correspondence would make a separate semantic description useful for our captured IR?
- When does an implementation improvement identify a reusable compiler transformation?

## 11. Material for internal discussion

**Distinction to explain:** an external agent working with semantic and performance tools, including implementations authored through other backends.

**Concrete material:** the two-step workflow; an actual analysis report next to the scheduling decision it informs; the rejected fused-GDN example. Use the campaign's conditions and numerical contract with any quoted performance.

**Supported discussion:** specific analysis mechanisms and a proposal to test their value on Ascend. **Withhold:** claims of direct MLIR compatibility, a proven fastest-candidate selector or demonstrated savings in our NPU/engineer resources.

## 12. Sources

All repository links below use the pinned revision. Earlier detailed context: [[research/TileFoundry - Scope and optimization heuristics]]. Other reviews: [[research/approaches/CAKE]] and [[research/approaches/Hyperloom]].

[workflow]: https://github.com/tile-ai/TileFoundry/blob/178e470fea827d79dad741942d3bcef905adf25a/docs/tutorial/index.md
[cli]: https://github.com/tile-ai/TileFoundry/blob/178e470fea827d79dad741942d3bcef905adf25a/docs/spec/cli.md
[compiler]: https://github.com/tile-ai/TileFoundry/blob/178e470fea827d79dad741942d3bcef905adf25a/src/tilefoundry/compiler/compilation.py
[runtime]: https://github.com/tile-ai/TileFoundry/blob/178e470fea827d79dad741942d3bcef905adf25a/docs/spec/runtime.md
[candidates]: https://github.com/tile-ai/TileFoundry/blob/178e470fea827d79dad741942d3bcef905adf25a/src/tilefoundry/schedule/candidates.py
[campaign]: https://github.com/tile-ai/TileFoundry/blob/178e470fea827d79dad741942d3bcef905adf25a/examples/qwen3_8_27b_prefill_short-tilelang/BENCH.md
[roofline]: https://github.com/tile-ai/TileFoundry/blob/178e470fea827d79dad741942d3bcef905adf25a/src/tilefoundry/analysis/roofline.py
[footprint]: https://github.com/tile-ai/TileFoundry/blob/178e470fea827d79dad741942d3bcef905adf25a/src/tilefoundry/analysis/footprint.py
[analysis]: https://github.com/tile-ai/TileFoundry/blob/178e470fea827d79dad741942d3bcef905adf25a/docs/spec/analysis.md
