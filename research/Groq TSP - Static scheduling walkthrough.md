# Groq TSP - Static scheduling walkthrough

Status: source-based architectural walkthrough, prepared 2026-12-08. No hardware execution or new benchmark.

[Open the illustrated HTML](../output/groq-tsp-overview/index.html).

The main HTML is a focused single-chip walkthrough with three preserved showcases: logical stream chaining, single-batch clock stepping and overlapping batches. Four diagrams form the default reading path; the published floorplan and BERT figure are expandable. Each page embeds its own figures and interactions. Share the output directory to retain the linked supporting material; archived PDFs remain in the vault.

## Worked chaining example

Chapter **03b - Worked stream chaining** in the HTML traces `D = C ⊙ P(ReLU(A + B))` through west SRAM, central VXM, east SXM and back. Four displayed lane positions span two superlanes. The diagram distinguishes stream changes, lane permutations, automatic register propagation and explicit READ/WRITE instructions. A selectable event highlights its data route and corresponding instruction-table row. Numbers and the logical walkthrough are illustrative; no hardware cycle schedule is claimed.

The 2026-12-09 layout revision places the event controls and live instruction/result above a compact diagram. Focus view retains those controls and the selected event; returning preserves the article position. Longer explanations are expandable.

## Clock-by-clock topology

Chapter **03c - Clock-by-clock topology** (`#ticks`) lets the reader advance one clock tick at a time through the same calculation. It shows register values and their direction at seven fixed model positions, two staggered superlanes, each tick's instruction/pipeline activity, explanatory SXM staging and the stored result. Previous/next, reset and direct boundary selection are available, with a focus view that keeps the controls and topology together.

The queue revision adds one shared instruction program per modeled resource, with pending heads, issue ticks, NOP waits and northward control arrows. At tick 2, for example, W0's READ A reaches SL1 while W1 issues READ B to SL0. Full queue programs and a tick table distinguish dispatch from later superlane execution and permutation output. A separate omissions section identifies the remaining abstractions: preloaded queues and SRAM, omitted IFETCH/startup work, simplified decode timing, the rest of the chip and unspecified enable/masking circuitry. These are functional-resource queues, not independent programs for each superlane or general-purpose CPU cores.

The 20-tick trace is calculated from the inputs and fixed schedule. The model checks scheduled operand availability; C is read late to meet the returning permutation result. Used operands continue propagating, input SRAM remains intact, and D changes only on its explicit writes. Exact positions, latencies and SXM staging are invented teaching assumptions; this is not a Groq emulator or an executed hardware schedule. The chapter states its update rules and source boundaries explicitly.

## Larger dataset and overlapping batches

Chapter **03d - Multiple batches in flight** (`#batches`) duplicates the teaching model as an independent second example. It calculates four batches of 32 initialized INT8 elements each, displays four selected lane positions and provides all 128 input/output positions in a reference table. The original model remains unchanged.

The finite four-batch burst makes parallelism visible: at t=7, the two superlanes execute different batches in ADD and ReLU; at t=13, the modeled SXM pipeline accepts one batch while emitting an earlier one. Batch tags and colors identify data sharing the same stream channels. A selector inspects each batch's SRAM preview, and all output writes are tracked separately. All 128 outputs match a direct calculation. The 23-tick schedule, issue interval and pipelined SXM staging are teaching assumptions, not a hardware mapping or performance measurement.

## Supporting material

- [Architecture reference](../output/groq-tsp-overview/architecture-reference.html): detailed stream/timing and memory explanations, matrix resources, BERT mapping, software stack and full source provenance.
- [Timing experiment](../output/groq-tsp-overview/timing-experiment.html#worked): the preserved operand-arrival slider and its invalid-schedule example.
- [Distributed execution and runtime](../output/groq-tsp-overview/distributed-execution.html): networking, clock alignment, recovery and service boundaries.
- [Research connections](../output/groq-tsp-overview/research-notes.html): tradeoffs, open questions and Ascend/MLIR/NVLink links.

The 2026-12-09 editorial pass shortened the main page from nineteen sections to nine. The settled showcase sections and their model/view code are unchanged. Old main-page section links redirect to moved material. Two redundant constructed illustrations were retired: the simple 8-to-5-cycle overlap chart and the hypothetical compiler-pipeline diagram. All source figures and their attributions remain available.

## Scope

The baseline is the first-generation Tensor Streaming Processor from ISCA 2020 and its scale-out system from ISCA 2022. The collection covers:

- Functional slices, superlanes, instruction dispatch, moving stream-register values and multi-byte types.
- Operation latency, operand/dispatch alignment, transport delay and staggered SIMD execution.
- Explicit SRAM placement and capacity, matrix/vector execution and layout transformations.
- The published BERT GEMM/GELU overlap, including numeric conversions and measurement boundaries.
- Compiler mapping/allocation/scheduling responsibilities, and the boundary of what is publicly disclosed.
- Distributed placement, scheduled transfers, HAC/SAC counters, initial alignment, runtime deskew and fault recovery.
- Potential software studies and the distinction between Groq C2C and NVIDIA NVLink Fusion.

The explanatory schedules, capacity calculation and candidate studies are our constructions. They are labelled separately from source facts. The document does not apply historical capacities or timings to every newer LPU generation, and does not change the selected Ascend framework scope.

## Archived primary sources

- **Think Fast: A Tensor Streaming Processor (TSP) for Accelerating Deep Learning Workloads**, Abts et al., ISCA 2020. [[attachments/papers/Groq-TSP-ISCA-2020.pdf|PDF]]; [publication](https://doi.org/10.1109/ISCA45697.2020.00023). Architectural sections read in detail; Figures 4 and 5 reproduced in the HTML.
- **A Software-defined Tensor Streaming Multiprocessor for Large-scale Machine Learning**, Abts, Kimmell et al., ISCA 2022. [[attachments/papers/Groq-TSP-Multiprocessor-ISCA-2022.pdf|PDF]]; [publication](https://doi.org/10.1145/3470496.3527405). Detailed reading of topology, synchronization, scheduled networking, software stack and partitioning sections. Figure 12 reproduced.
- **Answer Fast: Accelerating BERT on the Tensor Streaming Processor**, Ahmed et al., 2022. [[attachments/papers/Groq-Answer-Fast-BERT-2022.pdf|PDF]]; [paper](https://arxiv.org/abs/2206.11062). Full paper inspected; mapped GELU/normalization and measurement boundaries checked. Figure 2 reproduced.
- **The Groq Software-defined Scale-out Tensor Streaming Multiprocessor: From chips-to-systems architectural overview**, Dennis Abts, Hot Chips 34, 2022. [[attachments/papers/Groq-TSP-Hot-Chips-2022.pdf|Slides]]; [official presentation](https://hc34.hotchips.org/assets/program/conference/day2/Machine%20Learning/HotChips34%20-%20Groq%20-%20Abts%20-%20final.pdf). Selected slides reviewed; this is a talk rather than a separate full paper.

Source-download URLs, inspection limits and figure provenance are recorded in the HTML and its adjacent README.

## Related notes

- [[research/Heterogeneous inference and co-design - Software work and resources]]
- [[research/Fusion and cross-layer execution - Resource map]]


## TauLang: constructing the schedule

[Open page 2 in the same HTML](../output/groq-tsp-overview/index.html#schedule-start). The page switch under the header returns to the existing architecture walkthrough.

The detailed companion follows timing inputs, placement-independent validation, placement-first scheduling, timing clusters, joint memory placement, loop/resource constraints, integer optimization and instruction materialization. Four original interactive teaching models expose the equations and infeasible cases; the finite placement search computes its own solutions. The page explicitly separates the paper’s description from illustrative reconstruction and leaves unspecified compiler internals open.

Primary reference: [TauLang, arXiv v3](https://arxiv.org/html/2611.06079v3), especially §§5–7. The simulated TSP-like target is not evidence of Groq’s production scheduling algorithm. Mathematical checks are available in `output/groq-tsp-overview/check-scheduling.cjs`; validation details are recorded in the output directory’s README.


### Readability revision

Page 2 now starts with one addition rather than a symbol table: fix the operand meeting, improve memory placement, then inspect the resource programs. A short prose explanation introduces the compiler stages and timing clusters. The full derivations and exercises remain in expandable chapters; existing direct links reveal their enclosing chapters automatically.


## Between-chip synchronization

[Open page 3 in the same HTML](../output/groq-tsp-overview/index.html#clock-start). The two-chip example separates continuous reference maintenance, initial program alignment and scheduled runtime correction, naming the initiator at every event. It covers echoed counter samples, latency compensation, parent startup notification, local SYNC/NOTIFY and unequal deskew pauses.

Source: ISCA 2022 §§3.1–3.3 and Figure 7, cross-checked against Hot Chips 2022 slides 40–42. Illustrative times and counter values are declared; exact SAC rebasing, scheduling policy, drift budgets and quiescence implementation are left unresolved.


### Device-side runtime instructions

[What actually executes](../output/groq-tsp-overview/index.html#clock-execution) separates host orchestration from on-chip dynamic waits. The runtime-drift lesson now has an instruction view showing `RUNTIME_DESKEW 10` / `NOTIFY` in a conceptual coordinating stream, with worker streams parked on `SYNC`. The explicit base operand stays fixed while execution-time counter differences determine the waits.

The added source is [Groq patent US12277444B2](https://patents.google.com/patent/US12277444B2/en), “Runtime Resynchronization.” Its embodiment describes execution-time correction measurement and periodic correction. It does not establish exact instruction encodings, a specific coordinating ICU, automatic placement policy or the details of SAC rebasing.


### Clock drift as a simulation

[Run independent clocks](../output/groq-tsp-overview/index.html#clock-simulation). Oscillator edges produce the local counter difference; the prepared deskew instruction samples it and stalls issue through a modeled countdown while counters continue ticking. Controls support manual edges, milestones, playback, rewind and a fixed-wait comparison.

This is an original local-countdown teaching model with an idealized reference service and exaggerated clock-rate differences. Residual release skew remains visible; no SAC reset/rebase or full Groq control microarchitecture is invented. The simulation covers one correction only.


### Synchronization patent evidence and two corrections

[Read the reference note](Groq%20TSP%20-%20Synchronization%20patents.md) or [open it on page 3](../output/groq-tsp-overview/index.html#clock-patents). The reference maps US10824188B2, US12277444B2, WO2026080715A1 and US20240393825A1 to their relevant passages and limits. The 2020 PDF is archived in `attachments/patents`.

The worked trace separates documented software-counter stopping, assumed counter values and unknown repeated-correction bookkeeping. A separate hypothetical SAC reload makes two corrections numerically coherent, without claiming that the deployed instruction performs that load. The live-clock simulation remains one-shot; its free-running SAC must not be substituted for the 2020 embodiment.


### Begin synchronization with its assumptions

The [third reading page](../output/groq-tsp-overview/index.html#clock-start) now begins with a concrete producer/consumer deadline, frequency/offset/drift definitions and the timing contract. [Bounds and calibration](../output/groq-tsp-overview/index.html#clock-plan) separate hardware guarantees, a derived skew budget and startup measurements, while retaining the unknown actual Groq limits. The [flit-count example](../output/groq-tsp-overview/index.html#clock-flit) and [core-clock adjustment](../output/groq-tsp-overview/index.html#clock-adjust) explain the 2024 mechanism without filling gaps in the older deskew implementation. A [PDF of this introductory path](../output/groq-tsp-overview/clock-synchronization-guide.pdf) is available. Detailed older models remain expandable and their URLs are preserved.


### Reading priority: the 2020 mechanism first

The [main explanation](../output/groq-tsp-overview/index.html#clock-old) now follows the 2020 synchronization patent through the counters, markers, [first pause](../output/groq-tsp-overview/index.html#clock-2020-first), [successive-correction gap](../output/groq-tsp-overview/index.html#clock-2020-next) and planning constraints. The [2024 design](../output/groq-tsp-overview/index.html#clock-2024) is a short optional comparison after that explanation, with its full examples folded into a separate reference. The 2022 teaching models remain supplementary and are explicitly distinguished from the 2020 embodiment. This is a priority change, not an assertion that the missing 2020 counter semantics are now established.


## Execution units and their ISAs

[Read the hardware overview](../output/groq-tsp-overview/index.html#core-isas) or [open the detailed instruction reference](../output/groq-tsp-overview/architecture-reference.html#isa).

The 2020 paper's Table I and Hot Chips 2022 slide 25 organize the custom tensor ISA into MEM, VXM, MXM, SXM and C2C operations, with common ICU control. The overview now lists each family, including memory address-generation controls from the 2022 slide. Functional slices, lanes, SRAM banks and individual ALUs are distinguished rather than all being called CPU cores.

Additional patent descriptions are kept separate:

- [US12248357B1](https://patents.google.com/patent/US12248357B1/en), Figure 1: NIM numeric-conversion slices, possible NIM/MXM combination and CCU boot/reset/setup functions.
- [WO2022150058A1](https://patents.google.com/patent/WO2022150058A1/en), Figure 1 and §§0064–0068: a concrete NIM matrix-result conversion example.
- [US20240393825A1](https://patents.google.com/patent/US20240393825A1/en), “CCU RISC-V Processor”: RISC-V management firmware and optional clock feedback; the inspected passage does not specify the base width or extensions.

These sources do not provide an exhaustive ISA manual for every product. No standalone NIM opcode list or per-generation firmware ABI is inferred. The clock controller's FSM and control fields are not presented as another general-purpose core.


### Original instruction names and operand coverage

The main HTML now reproduces the original 2020 Table I rather than a paraphrased summary. [[research/Groq TSP - Instruction operands and source gaps]] records verified argument notation, missing instruction signatures, the C2C physical-port description and the limits of the public API examples. Send/Receive are not classified as operandless merely because the table omits their arguments.
