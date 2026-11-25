---
title: "CAKE: Compiler-Agent Co-Design for Frontier Kernel Evolution"
authors:
  - Zihao Ye
  - Yingyi Huang
  - Hongyi Jin
  - Bohan Hou
  - Junru Shao
  - Zhongming Yu
  - Jinqi Chen
  - Meghan Cowan
  - Shiyi Cao
  - Shanli Xing
  - Hanfeng Chen
  - Vinod Grover
  - Tianqi Chen
  - Luis Ceze
year: 2026
version: "arXiv:2608.12629v1 - 12 August 2026"
source: https://arxiv.org/abs/2608.12629v1
reading_status: reviewed-not-reproduced
---

# CAKE: Compiler-Agent Co-Design for Frontier Kernel Evolution

## Files and links

- PDF: [[attachments/papers/CAKE-2608.12629v1.pdf]]. This is the user-supplied PDF, retained unchanged.
- Publication: [versioned arXiv record](https://arxiv.org/abs/2608.12629v1); [DOI](https://doi.org/10.48550/arXiv.2608.12629).
- Code / supplementary material: generated kernels in FlashInfer PRs [KDA prefill #4262](https://github.com/flashinfer-ai/flashinfer/pull/4262), [KDA decode #4279](https://github.com/flashinfer-ai/flashinfer/pull/4279), [TinyGEMM #4274](https://github.com/flashinfer-ai/flashinfer/pull/4274), and [Alpha-MoE #4287](https://github.com/flashinfer-ai/flashinfer/pull/4287), all cited in §5.1. The [CAKE kernel tracker](https://github.com/flashinfer-ai/flashinfer/issues/4254) links subsequent work.
- Review scope, **2026-11-19**: all 21 PDF pages, including appendices; visual inspection of Figures 1, 4 and 5 and Table 2; arXiv metadata and selected upstream PR descriptions. #4262 and #4274 were confirmed merged. The other two PR pages could not be retrieved during this review; their links are recorded from the paper. No implementation or experiment was executed.
- Related discussion: [[research/CAKE transcript - IR views and feedback]], covering the supplied transcript and open questions about IR views, pass feedback and provenance.
- The reviewed paper does not provide a repository URL for its complete compiler, verifier, cost model and agent harness. A reusable release and the detailed experiment artifact remain to be located. Public generated kernels do not establish availability of those components.

## Problem addressed

How can an agent obtain enough control and feedback to produce competitive GPU kernels? CAKE argues that compiler errors, output comparisons and a single runtime measurement leave many failures difficult to diagnose. High-level representations can hide relevant scheduling choices, while low-level programming exposes substantial hardware bookkeeping. (§§1-2.)

The proposed answer combines an agent-facing IR with compiler analyses and an evolving compiler harness. **Its evaluated outcome is faster kernels.** It does not measure how many missed optimizations in an existing compiler were discovered or how much compiler-engineer effort was saved. That distinction matters for our project.

## Approach

### Representation and editing surface

Agents author **CAKE IR**, a typed schedule representation exposed through a Python DSL. Programs explicitly describe memory resources, warp roles, pipeline stages, barriers and operations. Lowering derives details such as barrier addresses and phase bits, tensor-memory offsets and descriptor encodings, then emits CUDA/PTX for the NVIDIA toolchain. (§2; Figure 3; Appendix B.)

CAKE does not ask the agent to manipulate a separate layout algebra. Concrete storage/access decisions remain visible, and compiler checks assess their compatibility. This is a deliberate new language/compiler design; it is not a ready-made editing API or verifier for arbitrary MLIR.

### Kernel search and feedback

The inner workflow has four stages. (§4, PDF p.6.)

1. Generate structurally distinct candidate schedules under a fixed workload contract.
2. Apply construction checks, static gates and cost-model ranking before GPU evaluation.
3. Compile and execute surviving candidates, compare outputs with an external reference, and collect timing/profiling evidence.
4. Use the evidence to revise the candidate or identify a gap in the verifier, cost model or IR.

The workload contract fixes shapes, correctness oracle, tolerances, hardware and reference-access policy. The agent does not get to change those to make a candidate pass.

| Feedback | Role in CAKE | Boundary of the evidence |
| --- | --- | --- |
| Safety, hardware conformance, data consistency and schedule checks | Reject a candidate with a localized diagnostic before compilation. | Cover modeled constructs; unsupported coverage must be reported. |
| Performance analysis | Estimate cost and attribute likely bottlenecks to guide ranking. | A target-calibrated estimate, not a measured speedup. |
| Optimization hints | Suggest revisions without blocking compilation. | Guidance, not a correctness guarantee. |
| Output comparison, device timing and profiling | Assess compiled candidates against the external workload contract. | Experimental evidence for the tested workloads and conditions. |

Source: §3.1, Table 1, and Appendix C. The paper explicitly allows both false positives and false negatives in its static analyses.

### Compiler evolution and generalization

The outer loop changes CAKE itself. Production kernels and hardware documentation motivate new primitives or lowering support; recurring candidate failures motivate analyses and cost-model calibration. Compiler changes pass corpus tests and human merge gates. This is broader than our current agent editing a snapshot against a fixed compiler build. (§3.2; Figure 4; Appendix A.)

After successful single-shape search, a separate stage builds a family of implementations with dispatch guards and a fallback. Evaluation then covers held-out shapes, tails, guard overlaps/gaps and fallback behavior. Improvements at a single shape do not establish general applicability. (§6.)

### Diagrams worth revisiting

- [[attachments/papers/CAKE-2608.12629v1.pdf#page=2|Figure 1, p.2]] separates candidate search from compiler-harness evolution, with the evaluation harness shared between them.
- [[attachments/papers/CAKE-2608.12629v1.pdf#page=6|Figure 4, p.6]] shows how kernel/documentation knowledge and failure evidence feed IR and analysis changes.
- [[attachments/papers/CAKE-2608.12629v1.pdf#page=8|Figure 5, p.8]] plots best validated performance against cumulative tokens, including variation across runs.

These are source references for future discussion, not an adopted architecture or changes to our presentation.

## Evidence and results

**Authors' reports; not reproduced by us.**

### Controlled comparison

The main comparison uses Flash-KMeans `assign` at one fixed shape on B200: `B=32, N=65,536, K=1024, D=128`, BF16 inputs and FP32 accumulators. Three independent runs per representation use the same model (GPT-5.6-sol, `xhigh`), agent scaffold, task, oracle, benchmark and reference restrictions. Agents may use high-level specifications, but cannot inspect low-level target implementations. (§§4-5.)

| At the 80-million-token budget | CAKE IR | Direct CUDA/PTX |
| --- | --- | --- |
| Median best speedup versus tuned FlashML | **1.144×** | **0.928×** |
| Minimum to maximum across three runs | 1.041-1.205× | 0.852-1.151× |
| Median active evolution time | 1.89 hours | 3.73 hours |
| Runs meeting the stated plateau criterion | 3/3 | 0/3 |

Source: [[attachments/papers/CAKE-2608.12629v1.pdf#page=7|Table 2, p.7]]. Both speedup columns use the same tuned FlashML baseline, measured at 0.938 ms. These are medians of the best candidates found, not average speedups of all proposals. Figure 5 instead plots three-run means of best-so-far results, with min/max bands. One direct-CUDA/PTX run did beat the baseline; its median did not.

Active evolution time is not engineer time or GPU-hours. The paper refers detailed stopping/time accounting to an artifact; the PDF does not specify the numerical plateau rule.

### Other evaluations

| Evaluation | Reported outcome | Scope and source |
| --- | --- | --- |
| KDA prefill | **2.05×** geometric-mean speedup versus official FlashKDA | Six B200 BF16 shapes; bitwise checks under its validation contract and end-to-end Kimi-K3/SGLang validation. §5.1, p.8. |
| TinyGEMM | **18-23%** geometric-mean kernel-time reduction | 35 canonical shapes plus a regression suite; separate serving result up to **7.6%** higher throughput at TP1, within noise at TP4. §5.1, pp.8-9. |
| Alpha-MoE | **6.204× / 4.025×** API-level speedup, but **1.215× / 1.170×** GPU-span speedup | N=256/512, respectively. Launch/scheduling and workspace effects contribute to the larger API gains. §5.1, p.9. |
| Known-kernel reproduction | 10 of 11 comparisons at or above their reference; one at **0.9649×** | Fixed shapes and per-kernel references; references may be inspected in this evaluation. §5.2 and Table 4, p.21. |
| Generalized KNN build / KNN search / KMeans | **1.418× / 2.116× / 1.803×** geometric-mean GPU-span speedup | 112 / 198 / 124 shapes on GB200, including dispatch. Different experiment and baselines from Table 2. §6, p.11. |

The corpus contains more than 400 static/compile cases and 399 GPU correctness cases across roughly 28 families (§5.3). These counts describe test coverage; they are not counts of independent optimization discoveries.

### Concrete kinds of changes

The production examples include choosing shallow versus deep pipelines and launch variants (TinyGEMM); sustaining recurrent state across chunks (KDA); and fusing routed gather, projections, activation, requantization and output accumulation (Alpha-MoE). (§5.1.)

These are schedule, memory-lifetime and fusion changes with distinct workload demands. The paper does not isolate the speedup of each individual edit or provide a taxonomy of missed Ascend compiler optimizations.

## Limitations

**Acknowledged by the authors:**

- Hardware support spans several NVIDIA generations, but most performance evidence is B200. Timing models are calibrated only for B200 and H100; other targets report unavailable coverage. Transfer to non-NVIDIA hardware is unmeasured. (§8; Appendix B.5.)
- Static checks and performance models are incomplete. They do not prove full GPU correctness; execution remains necessary, and compiler evolution retains human merge gates. (§8; Appendix C.)
- Single-shape tuning and library generalization have different objectives and validation requirements. (§6.)

**Our assessment:**

- The controlled study has one workload/shape, three runs per arm and one model. Its results support that comparison, not a general claim about all IRs, models or accelerators.
- Representation and compiler assistance are evaluated together. No separate ablation establishes the contribution of diagnostics, cost modeling or compiler evolution alone.
- The paper motivates reducing expensive device evaluation, but gives no isolated count or cost comparison of GPU runs with and without static filtering. It does not demonstrate our intended saving in scarce resources or expert effort.
- An 80-million-token search budget and an already-developed compiler harness are substantial prerequisites. The reported active search time excludes establishing that infrastructure.
- Verifier algorithms, complete analysis coverage, cost-model equations/calibration procedure and exact prompt/tool assembly are insufficiently specified here to reproduce them from the paper alone. Appendix B.4 deliberately describes a verification contract rather than its decision procedure.
- CAKE's verifier is not an Alive2-style semantic-refinement checker for arbitrary rewrites. Parsing, schedule legality, output tests and full semantic equivalence must remain separate claims.
- Faster kernels can result from specialization, scheduling or library dispatch choices. Establishing a reusable compiler improvement still needs analysis of the transformation and its conditions.

## Relevance to our research

**Assessment: highly relevant to the compiler/agent interface and evaluation design. Its implementation is not established as a reusable Ascend component.**

### Alongside our other papers

| Reference | Main connection to our work |
| --- | --- |
| [[papers/LPO]] | Local LLVM rewrite discovery, static interestingness checks and semantic refinement checking. |
| [[papers/PRAGMA]] | Profiling-informed kernel revision and the value of richer runtime feedback. |
| CAKE | Typed schedule editing, localized static feedback, target-calibrated screening and evolution of the compiler harness itself. |

LPO is closest to reporting compiler optimization opportunities. CAKE adds evidence and design questions about the environment in which an agent searches. Its compiler co-evolution would be a separate expansion of our scope.

### Candidate reuse and what remains to establish

| Idea from CAKE | Possible use in our framework | Required Ascend investigation |
| --- | --- | --- |
| Fixed external workload contract | Keep fixture inputs, reference, tolerances, target and measurement protocol outside candidate edits and preserve their versions with results. | Determine what the existing fixture/checkpoint contract records and protects; avoid inventing a second owner for correctness. |
| Localized diagnostics | Give the agent an IR location, failed condition and relevant resource context instead of only a return code or long log. | Identify checks the deployed compiler already exposes, their coverage and a stable representation. [[questions/Q09 - Agent prompt construction and information delivery]]. |
| Gates, estimates and hints have different roles | Preserve unsupported/unknown outcomes and distinguish rejection from advisory feedback. | Define each checker/metric's supported stages and assumptions. [[questions/Q08 - Compilation continuation and validation routes]]. |
| Cheap ranking before device runs | Investigate whether static features or a cost model can prioritize NPU evaluation. | Measure ranking quality, false rejection of useful candidates, collection cost and actual NPU runs saved. [[questions/Q06 - Metrics for assessing LLVM IR and MLIR improvements]]. |
| Explicit schedule decisions | Explore candidates involving buffer lifetimes, pipelining, synchronization or fusion where the selected IR exposes those choices. | Establish what remains editable at each captured stage and what invariants must hold. NVIDIA warp/TMA/TMEM mechanisms do not transfer directly. [[questions/Q10 - Agent tools and editing constraints]]. |
| Separate fixed-shape success from generalization | Evaluate a promising finding across declared shapes, tails and boundaries after an initial successful case. | Record applicability conditions and test beyond discovery inputs. [[directions/D02 - Systematic investigation of applicability]]. |
| Failure evidence improves the harness | Accumulate recurring failures that may justify a diagnostic, analysis or future compiler change. | Review each proposal and regression-test the added rule. Automatic compiler mutation would need a separate design and approval. |

### Connection to our current experiment results

Our review of the five archives at repository revision `cd112a8` found one family with two variants: removing scratch zero-initialization entirely, or narrowing it to the tail. See [[experiments/README]] for the archived cases; this classification follows the saved final diffs, rather than their kernel names. Those candidates were compiled but not executed.

CAKE suggests useful questions for expanding that evidence: do the chosen kernels actually expose different opportunities, and does the editing stage expose the decisions needed to express them? Repeating the same rewrite on more kernels does not demonstrate transformation diversity. Conversely, the paper does not show that adding its style of feedback will automatically diversify our findings.

A possible later comparison would hold kernels, model and budget fixed while adding localized compiler feedback to our direct-editing baseline. Record distinct transformation families, checked candidates, downstream survival of the change, device runs and human review effort. This is a proposed experiment, not a selected plan or an answered research question.

Related: [[directions/D04 - Domain-specific agent instructions and context]], [[directions/D05 - Agent tools and editing constraints]], [[research/Candidate optimization families]], [[questions/H08 - How will we check success]].

## Open questions

1. **Artifact access:** can we obtain the compiler/harness source, prompt/tool definitions, calibration data and clean-start traces, including the plateau criterion and token/time accounting?
2. **Existing compiler feedback:** which AscendNPU-IR checks can already identify a resource, operation or violated condition, and what additional analyses would actually be needed?
3. **Editing stage:** which transformations are expressible before and after HIVM lowering/optimization, and which schedule facts must be retained to check them?
4. **Validation:** which checks establish structural legality, which cover behavior, and which require device execution? How will missing coverage remain explicit?
5. **Ranking value:** can a cheap metric predict useful candidates without discarding important ones, and does it reduce total evaluation cost after model/analysis overhead?
6. **Diversity:** how should we select kernels and count transformation families so that repeated zero-fill elimination does not look like broad search coverage?
7. **Compiler relevance:** when a faster schedule is found, what evidence distinguishes a reusable missing transformation from shape-specific tuning or an external library decision?
8. **Future harness evolution:** when should a recurring failure become a rule or reusable guidance, and what regression corpus would prevent that rule from excluding valid alternatives?

These questions remain open; the candidate adaptations above have not been selected for implementation.

**Companion approach review:** [[research/approaches/CAKE]] follows the shared structure used for TileFoundry and Hyperloom; this note retains the detailed paper analysis.
