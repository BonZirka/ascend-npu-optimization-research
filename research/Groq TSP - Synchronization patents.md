# Groq TSP - Synchronization patents and two successive corrections

Reviewed: 2026-12-10. Status: partial reconstruction from public descriptions, not a verified implementation or hardware trace.

**Current reading path:** [the 2020 patent, Figures 1–9](../output/groq-tsp-overview/index.html#clock-start), with its [matching PDF](../output/groq-tsp-overview/clock-synchronization-guide.pdf). It uses the original source drawings and leaves missing implementation rules open. Figure 5’s software-counter stop and Figure 7’s program wait are separate operations. The source explicitly allows a common external crystal.

**Status of the material below:** retained research history and diagnostic assumptions. The constructed two-correction trace and hypothetical reload do not supply missing patent semantics. Its illustrated versions and the later-source models are now in the separate archive, outside the current walkthrough.

[Open the illustrated collection](../output/groq-tsp-overview/clock-synchronization-archive.html#clock-patents). Related: [static scheduling walkthrough](Groq%20TSP%20-%20Static%20scheduling%20walkthrough.md).

**Documented** means a source explicitly describes the operation. **Assumed** marks our numeric setup or interpretation. **Unknown** marks a missing implementation rule. A patent embodiment is not evidence of deployment in a particular Groq product.

The two-correction example first shows what happens with counter stopping alone. It then supplies an explicitly hypothetical reload rule. The second trace is an illustration of sufficient bookkeeping, not a claim that the patent implements that rule after every correction.

## What the 2020 patent establishes

Primary source: [US10824188B2 - Multichip timing synchronization circuits and methods](https://patents.google.com/patent/US10824188B2/en#description), published 3 November 2020. [Archived PDF](../attachments/patents/Groq-Multichip-Timing-Synchronization-US10824188B2.pdf).

| Location | Documented mechanism | Limit of the evidence |
| --- | --- | --- |
| Figures 1 and 3; claims 2-3 | Coordinated compiler-generated programs contain timing markers. | No insertion pass or placement algorithm is supplied. |
| Figure 2; claim 1 | A marker triggers synchronization of the local software counter with its hardware reference. | This is an abstract operation, not a register-transfer sequence. |
| Figure 5 | Software counters stop for a fixed delay on the primary and an adjusted delay on the secondary. | The final counter update is not enumerated. |
| Figure 6, step 606 | Coarse startup/restart synchronization loads the hardware-counter value into the software counter. | It does not specify this load after every runtime correction. |

The marker discussion also names oscillator tolerance, message latency and FIFO capacity as timing constraints. It does not give a complete scheduling policy.

The decisive correction to our earlier explanation is that this embodiment explicitly stops the software counter. That cannot be silently combined with the continuously advancing SAC in our one-correction, 2022-based teaching model.

## Assumptions for the numerical example

- Chip A is the primary; chip B is the secondary. Both start with HAC = SAC = 0.
- Both HACs track one ideal reference. Every table row is a simultaneous observation of both chips. Real link jitter and counter-adjustment latency are omitted.
- HAC continues advancing during a pause. SAC is held while the program is paused. Counter values below use unwrapped counts; they are not an assertion about a particular register width.
- Each computation segment contains 100 local cycles. Its end is a prepared timing marker. The primary's baseline pause is 10 cycles.
- B gains two cycles of progress before the first marker and one additional cycle before the second. Drift is abstracted as extra work-phase ticks. We ignore additional frequency error during the short waits, so the integer arithmetic is exact only in this model.
- There is no hidden counter reload in the first trace. We deliberately omit any unspecified operation that would fulfill the patent's counter-synchronization postcondition.

The numeric choices and ideal reference are **assumed**. SAC stopping is **documented** for the 2020 embodiment. Whether stopping alone constitutes the full synchronization operation is **unknown**; the source's abstract postcondition requires more than our deliberately incomplete trace establishes.

## First correction: counter stopping alone

B completes its first 100 work cycles when the reference is 98. At that instant, B has SAC = 100 and HAC = 98. It is two program cycles ahead of A, so its illustrative pause is 10 + 2 = 12. A reaches its marker at reference 100 and pauses for 10. Both pauses end at reference 110.

| Reference time / HAC on both chips | A: SAC | B: SAC | Event | Evidence status |
| --- | --- | --- | --- | --- |
| 98 | 98 | 100 | B reaches its marker and begins a 12-cycle pause. | Assumed numbers; documented adjusted-pause mechanism. |
| 100 | 100 | 100, held | A reaches its marker and begins its 10-cycle pause. | Assumed numbers; documented counter stopping. |
| 110, immediately before any unshown counter update | 100, held | 100, held | Both waits have ended. | Derived under the stated assumptions. |
| 110, after the complete synchronization operation | Unknown | Unknown | Source-required synchronized state, including any additional counter treatment. | Exact implementation unknown. |

**What the arithmetic establishes:** both programs can resume together. It does not establish that either SAC now equals HAC. In the freeze-only state, both raw differences are 100 - 110 = -10.

That common offset comes from the baseline pause itself. Program alignment and equality of the displayed counters are different statements. The patent describes synchronization, but its Figure 5 discussion is not a complete prescription for all subsequent register values.

## Second correction: where the missing rule matters

For this diagnostic branch, carry the incomplete freeze-only state forward: both programs resume with SAC = 100 at reference 110. After another 100 work cycles, B reaches SAC = 200 at reference 209; A reaches SAC = 200 at reference 210.

| Reference time / HAC on both chips | A: SAC | B: SAC | Consequence |
| --- | --- | --- | --- |
| 209 | 199 | 200 | B is one program cycle ahead, but its raw SAC - HAC is -9. |
| 210 | 200 | 200, held | A reaches its marker. B would already resume here if it blindly waited 10 + (-9) = 1 cycle. |
| 220 | 200, held | 200, held, if B instead waited 11 cycles | A's 10-cycle and B's required 11-cycle waits end together. |

The raw -9 is the old common -10 offset plus one newly gained cycle. The needed correction is +1, not -9. Without an additional rule, plugging the raw value into the wait calculation gives the wrong result.

**Unknown:** how the implementation removes or accounts for that common offset. Counter loading, a maintained reference offset, or a different internal counter interpretation could do it. These are alternatives we can reason about, not mechanisms established for the deployed instruction.

This branch is not a counterexample to Groq hardware or to the patent's abstract synchronization claim. It demonstrates that our freeze-only reconstruction omits a necessary part of that claim.

## One hypothetical completion across both corrections

To make a complete teaching algorithm, add this rule: **at every common resume boundary, load each SAC from its current HAC.** This rule is **not documented for each runtime correction**. Figure 6's coarse-startup load motivates the possibility; it does not prove this repetition.

| Reference time / HAC on both chips | A: SAC | B: SAC | Action and status |
| --- | --- | --- | --- |
| 98 | 98 | 100 | B samples +2 and waits 12. Assumed trace. |
| 100 | 100 | 100, held | A waits 10. Assumed trace. |
| 110, before reload | 100 | 100 | Both waits end. Derived. |
| 110, after reload | 110 | 110 | Hypothetical SAC := HAC on both chips. |
| 209 | 209 | 210 | B finishes the next 100 work cycles, samples +1 and waits 11. Derived in this completed model. |
| 210 | 210 | 210, held | A finishes its segment and waits 10. Derived. |
| 220, before reload | 210 | 210 | Both waits end. Derived. |
| 220, after reload | 220 | 220 | Hypothetical SAC := HAC on both chips. |

The previous two-cycle correction is not reapplied: the assumed first reload replaces the old counter origin. Only the newly accumulated one-cycle error remains at the second checkpoint. Reloading the counter does not change the program counter or skip work; the next marker is after another 100 work cycles, not necessarily at the same absolute SAC value as in the freeze-only branch.

**Boundary:** this is a mathematically coherent completion of a simplified model. It is not an extracted Groq algorithm, and does not model link jitter, drift during the pause, pipeline draining, modular ambiguity or the circuitry that performs a reload.

## How the later patent descriptions relate

### US12277444B2: the named runtime-deskew instruction

[Software-defined tensor streaming multiprocessor for large-scale machine learning](https://patents.google.com/patent/US12277444B2/en), published 15 April 2025; priority 24 November 2021. Read **Runtime Deskew for Resynchronization**.

This description parallels ISCA 2022: SAC freely counts local cycles without upstream HAC updates; RUNTIME_DESKEW adjusts its base delay using a difference determined at execution. Other units are parked and later notified. Periodic correction is described. The passage does not supply a per-correction SAC load or accumulated-correction register. The 2020 stopped-counter embodiment and our hypothetical reload cannot be imported into this instruction as established semantics.

### WO2026080715A1: compiled timing markers and partition synchronization

[Propagated synchronization](https://patents.google.com/patent/WO2026080715A1/en), published 16 April 2026. Read paragraphs **0131-0139** for counters and markers.

The text explicitly connects software-counter synchronization with compiler-determined instructions and compiled timing markers. It also describes independently executing partitions with synchronized handoffs. It does not identify the precise older deskew-insertion pass or resolve the register-level update after each named runtime-deskew instruction. This is a separate patent description, not proof of a particular shipped generation.

### US20240393825A1: flit-rate feedback and clock-period adjustment

[Chip-to-Chip Flit Rate Synchronization](https://patents.google.com/patent/US20240393825A1/en), published 28 November 2024; priority 22 May 2023. Read **Rate Initialization Using Global Notify**, **Modulus Counter**, **Clock Controller Uses Rate Difference Information**, and **Measurement Table SRAM**.

Compiler-programmed FRS instructions and compiler-calculated tables define measurements; runtime software can load the tables. Global Notify initializes actual/expected traffic counters. Feedback compares expected with received flits and adjusts clock periods. The actual-flit counter reset is explicit. This is a different control mechanism, not evidence of how successive SAC/HAC stall corrections are rebased. Its more detailed responsibilities make it a useful separate study.

## What remains open

1. Which compiler component or program generator chooses the markers, their spacing and the baseline pauses?
2. What exactly is SAC counting during the named RUNTIME_DESKEW instruction: raw cycles, gated program time, or a value with an internal offset?
3. What state changes at each correction's end? When is the primary's own HAC/SAC relationship restored or accounted for?
4. How are counter wraparound, maximum correctable error and insufficient baseline delay handled?
5. How are local pipelines and in-flight C2C traffic made safe before a pause?

These are open questions, not completed research results. A full ISA specification, implementation source, or an instruction-accurate trace showing counters before and after consecutive corrections would be needed to close the central bookkeeping gap.

## Implementation search and the existing simulator

The public [GroqFlow compilation wrapper](https://github.com/groq/groqflow/blob/main/groqflow/justgroqit/compile.py) invokes a separate groq-compiler. Its [multichip assembly wrapper](https://github.com/groq/groqflow/blob/main/groqflow/justgroqit/assemble_multichip.py) delegates to groq.api. Neither inspected file exposes insertion or counter semantics. The [educational GROQ_LPU_Clone](https://github.com/CaffAinatedCircuit/GROQ_LPU_Clone) identifies itself as an independent learning design; it is not vendor implementation evidence.

The [existing live-clock simulation](../output/groq-tsp-overview/clock-synchronization-archive.html#clock-simulation) remains a one-correction model with an idealized HAC service and continuously advancing local SAC. It must not be read as the 2020 stopped-counter embodiment or as validation of repeated synchronization. This revision adds evidence boundaries and a counter trace without replacing its algorithm with the hypothetical reload.


## Beginner reading path and the flit-rate example

The [clock chapter](../output/groq-tsp-overview/clock-synchronization-archive.html#clock-start) now introduces the assumptions before any counter model. [Its 2024 example](../output/groq-tsp-overview/clock-synchronization-archive.html#clock-flit) uses expected/received cumulative totals 100/98, 200/199 and 300/300 solely to explain feedback direction. These are chosen observations, not measurements or a proven convergence trace. The expected traffic must match the compiled program and link uncertainty must be controlled before a reception deficit can be interpreted as timing error. The control law mapping flit error to phase adjustments is not inferred from the counts.

The [clock-period illustration](../output/groq-tsp-overview/clock-synchronization-archive.html#clock-adjust) uses q = 1/(2 × 18 GHz) ≈ 27.78 ps from the patent's example, with an assumed nominal period 36q = 1 ns and a permitted lengthening to 37q ≈ 1.028 ns. It changes a generated core-clock period, not an application instruction or necessarily the physical reference oscillator. Compiler/firmware/controller responsibilities and shortenable/lengthenable permissions are distinguished; no deployed LUT coefficients or oscillator/skew specifications are asserted. The [comparison](../output/groq-tsp-overview/clock-synchronization-archive.html#clock-compare) explicitly separates the newer actuator from older execution pauses. Other patent alternatives, such as beacon-based feedback, are not merged into this example.


### Reading priority: the 2020 mechanism first

The [main explanation](../output/groq-tsp-overview/clock-synchronization-archive.html#clock-old) now follows the 2020 synchronization patent through the counters, markers, [first pause](../output/groq-tsp-overview/clock-synchronization-archive.html#clock-2020-first), [successive-correction gap](../output/groq-tsp-overview/clock-synchronization-archive.html#clock-2020-next) and planning constraints. The [2024 design](../output/groq-tsp-overview/clock-synchronization-archive.html#clock-2024) is a short optional comparison after that explanation, with its full examples folded into a separate reference. The 2022 teaching models remain supplementary and are explicitly distinguished from the 2020 embodiment. This is a priority change, not an assertion that the missing 2020 counter semantics are now established.
