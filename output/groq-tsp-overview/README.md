# Groq TSP: execution, step by step

Open [index.html](index.html) for the focused single-chip walkthrough. It introduces the actual hardware, preserves the three settled showcases, summarizes compiler responsibilities and offers a short published BERT example. The source floorplan and BERT figure are initially collapsed.

The same HTML has two additional reading pages: [How AOT scheduling works](index.html#schedule-start) and [Between-chip synchronization](index.html#clock-start). Use the three page links under the header to switch between architecture, scheduling and clock synchronization. Chapter links, browser Back/Forward and direct links preserve the selected page; printing includes only the active page. With JavaScript disabled, all three pages appear in sequence and the execution/scheduling experiments retain their initial diagrams and tables.

| Page | Contents |
| --- | --- |
| [Main walkthrough](index.html) | Static scheduling, execution units and ISA families, dataflow chaining, single-batch clock model, overlapping batches and compact references. |
| [AOT scheduling walkthrough, page 2](index.html#schedule-start) | Timing constraints, validation, placement-first scheduling, clusters, repeated-operation conflicts, integer modeling, exhaustive teaching search and code generation. |
| [Clock synchronization, page 3](index.html#clock-start) | Source-only walkthrough of US10824188B2 (2020), following its nine original figures: counters, markers, adjusted pauses, coarse/fine alignment and reference hierarchy. |
| [Clock reading guide PDF](clock-synchronization-guide.pdf) | Ten-page printable version of the current 2020-patent walkthrough, with original figures and explicit evidence gaps. |
| [Archived clock notes and models](clock-synchronization-archive.html) | Superseded mixed-source explanation; later patent comparisons, constructed simulations and hypothetical repeated-correction bookkeeping. These do not complete the 2020 algorithm. |
| [Architecture reference](architecture-reference.html) | Published hardware counts and figures; detailed stream/timing, memory and matrix explanations; BERT case study; software stack; glossary and source provenance. |
| [Timing experiment](timing-experiment.html#worked) | The original operand-arrival slider, including valid and invalid schedules. |
| [Distributed execution and runtime](distributed-execution.html) | Scheduled networking, partitioning, clock alignment, recovery and the runtime/service boundary. |
| [Research connections](research-notes.html) | Tradeoffs, open questions and Ascend/MLIR/NVLink connections. |

Each HTML page embeds its own styles, scripts and figures, with no external font, image CDN or JavaScript dependency. Keep this directory together to preserve the supporting-page links. The main examples remain readable as a standalone file; archived-PDF links require the vault, and external publication links require a connection.

The collection uses the historical 2020 single-chip TSP, 2022 distributed system and 2022 BERT mapping. Constructed schedules and capacity examples remain labelled. No Groq hardware execution or new benchmark is claimed. The earlier iteration notes below record how the collection developed; descriptions of earlier clock layouts and simulations are historical, not the current reading path.

## Clock page rebuilt from the 2020 patent (2026-12-10)

Page 3 and its PDF now follow **US10824188B2, Figures 1–9**, in source order. All nine drawings are embedded from the archived patent PDF; Figure 8 is rotated for reading. Captions identify the source figure and PDF page. [Crop provenance](clock-2020-figure-provenance.json) records the rendering scale, crop rectangles and rotation.

The explanation distinguishes hardware-counter alignment, marker-triggered software-counter pauses, coarse startup/restart alignment and fine program synchronization. Figure 5 stops a software counter for an adjusted delay; Figure 7 stops a program until its software counter reaches zero. The shared-external-crystal possibility is explicit. Unspecified repeated-correction counter transitions, compiler placement policy, actual timing bounds, board wiring and instruction formats remain open.

The earlier mixed-source notes and both numerical models were moved to [a separate archive](clock-synchronization-archive.html), with a prominent superseded-content warning. Incoming links to old clock anchors redirect there. The two model-check scripts now read that archive; their model algorithms are unchanged. The chip and scheduling pages and their models are preserved.

Verified all nine source images and figure zoom, three-page routing, 390/320px layouts, local links and legacy redirects, no browser errors or network requests while reading, and all existing clock/scheduling model checks. The chip and scheduling markup and model scripts are unchanged. The ten-page PDF was rendered and visually inspected.

Rebuild the current PDF with `node export-clock-guide.cjs` (requires Playwright, or set `PLAYWRIGHT_MODULE` and `PLAYWRIGHT_BROWSERS_PATH` for an existing installation). It prints the current clock page, waits for embedded images to decode, and excludes the archive.

## Source archive and provenance

All PDFs below were retrieved on 2026-12-08. Their vault copies are linked in the HTML. Existing source copyright notices are retained; reproduced figures have individual attributions.

| Vault PDF | Retrieval source | Use |
| --- | --- | --- |
| `attachments/papers/Groq-TSP-ISCA-2020.pdf` | `http://pkamath.com/publications/papers/tsp-isca20.pdf` | Author-hosted copy; title/DOI checked. HTTPS certificate verification failed, so the public HTTP archive was used. Figure 4 stream map and Figure 5 die were rendered from PDF p.4 and cropped without surrounding prose. |
| `attachments/papers/Groq-TSP-Multiprocessor-ISCA-2022.pdf` | `https://cdn.sanity.io/files/chol0sk5/production/81d0c45ed70a10f1804bbd82f2d0076af1186ff0.pdf` | Public copy; title/DOI checked. Figure 12 software stack cropped from PDF p.9. |
| `attachments/papers/Groq-Answer-Fast-BERT-2022.pdf` | `https://arxiv.org/pdf/2206.11062` | arXiv v1. Figure 2 matrix/nonlinear overlap cropped from PDF p.3. |
| `attachments/papers/Groq-TSP-Hot-Chips-2022.pdf` | `https://hc34.hotchips.org/assets/program/conference/day2/Machine%20Learning/HotChips34%20-%20Groq%20-%20Abts%20-%20final.pdf` | Official 69-slide deck; selected slides used to cross-check architectural explanations. No slide image is reproduced in this HTML. |

The document also links the official LATTE 2022 keynote abstract and NVIDIA's NVLink Fusion article, with narrower stated uses. Primary sources support architecture and published measurements; original diagrams explain the mechanisms rather than reproducing a production compiler's internal pipeline.

## Checks

Rendered and inspected at desktop and mobile widths. Verified that all embedded images load, internal anchors resolve, SVG labels stay within their canvases, and no duplicate IDs or JavaScript errors occur. Exercised both valid and invalid timing configurations, reset, figure enlargement/zoom/Escape, and mobile contents navigation. Reading and interacting with the HTML made no network requests. A browser print rendering was inspected; a PDF is not a separate deliverable of this iteration.


## Worked stream chaining (2026-12-08)

Chapter **03b - Worked stream chaining** (`#chaining`) adds a numerical ADD → ReLU → SXM permutation → MUL example. It tracks seven symbolic operand/result streams, eastward and westward transport, three input SRAM reads and one final SRAM write. The SXM inset explicitly moves lane 16 to lane 0 across a superlane boundary.

The diagram preserves the relative resource-region order and shows the trip from central VXM to east SXM and back. Rows outside the inset organize operations rather than physical lane coordinates. Eight selectable dependency events highlight the relevant operations and stream paths; a matching table explains issued instructions versus automatic hops. Event numbers are not hardware cycles or a complete issue order, and the independent C read may overlap earlier work.

Checked the numerical result `[66, 0, 88, 110]`, all event selections and previous/next controls, figure enlargement, desktop/mobile layout, no-JavaScript fallback, anchors, SVG bounds and a print rendering. This is a constructed teaching example, not an executed device program or validated compiler mapping.


## Walkthrough layout revision (2026-12-09)

The chaining chapter now keeps the event selector, previous/next buttons, current symbolic instruction and result in one persistent toolbar directly above a compact landscape diagram. Longer explanation and the full input calculation are expandable. The diagram's height adapts to the available viewport. A focus view expands the same live study panel, retains its controls and selected event, and returns it to the article without losing the reading position. Narrow layouts pan locally to the selected operation. Other source-figure enlargement remains available.

Checked co-visibility of controls and the diagram viewport at 1440×900, 1366×768, 1280×720, 1024×768, 1200×650 and 390×844. All event changes kept the desktop page stationary. Checked full-diagram fit in desktop focus view, focus close/return state, mobile operation visibility after local panning, no-JavaScript fallback, internal anchors, duplicate IDs, SVG text bounds and JavaScript errors. Printing from focus view restores the diagram to its article position before rendering. The example's graph, values and architectural qualifications are unchanged.


## Clock-by-clock topology model (2026-12-09)

Chapter **03c - Clock-by-clock topology** (`#ticks`, live panel `#tick-study`) adds a deterministic 20-tick teaching simulation of the same ADD → ReLU → permutation → MUL calculation. Previous/next tick, reset and a boundary selector show register contents at seven fixed model locations, eastward/westward transport, the instruction wavefront across two superlanes, modeled SXM staging and explicit SRAM writes. The display includes selected lanes 0, 1, 16 and 17. Faded used operands keep propagating. D is partially stored at tick 19 and complete at tick 20. Controls stay above the topology; focus view retains state and returns to the same article position.

The simulation computes the trace from the inputs, permutation and fixed instruction schedule, rather than selecting prewritten event pictures. Each step reads the previous boundary, shifts tracked values and publishes new results simultaneously. Missing scheduled operands and modeled stream collisions are checked. The arithmetic and permutation produce D = `[66, 0, 88, 110]`.

**Evidence boundary:** this is a reduced teaching machine, not Groq assembly, a validated mapping or a cycle-accurate Groq simulator. Horizontal streaming, staggered instruction execution, VXM chaining and SXM permutation are source-backed mechanisms. The seven positions, one-tick operations and permutation input/output timing are invented. The visible permutation staging is explanatory state, not a claim about SXM's actual internal buffers. CAPTURE and EMIT identify phases of one modeled PERMUTE, not two ISA instructions. Fetch/decode, actual stream allocation and wider operand packing are omitted. Rules and the fixed schedule are expandable in the chapter.

Checked all 20 next-tick transitions, previous/reset/jump, exact operand meetings, arithmetic/permutation results, unchanged input SRAM and partial/final D writes. Checked layout and co-visibility at 1440×900, 1366×768, 1280×720, 1024×768, 1200×650, 390×844 and 320×740. On phones the diagram pans inside its viewport. Checked focus state/scroll restoration, all-state SVG text bounds, print restoration from focus, existing event controls/source-figure zoom, unique IDs, anchors, initial topology with JavaScript disabled, and no JavaScript errors or runtime network requests. A small glossary wrapping adjustment also prevents document-wide overflow at 320px.


## Instruction queues and issue timing (2026-12-09)

The clock model now includes seven resource-specific ICU/queue representations, aligned below their owning columns. Each queue supplies one instruction stream shared by SL0 and SL1. It previews the next three pending entries, marks the head, lists model issue ticks and counts later entries. NOP ranges expose remaining planned delays. Purple control arrows distinguish a new queue issue from the same instruction reaching SL1 one tick later. The topology was compacted within the existing viewport, keeping the queues, register state and tick controls visible together on desktop.

Eight useful vector instructions define the example. Execution events are derived from these per-resource programs, rather than independently scheduling the two superlanes. One PERMUTE queue entry produces its input and delayed output phases. The complete queue programs and a tick table separately list queue issue, SL0 execution, SL1 execution and SXM output. Both reference tables and the initial diagram are embedded for reading without JavaScript.

The queue contents, issue times and the seven resource assignments are a teaching construction. Dispatch and SL0 execution share one model tick; instruction-byte fetch/refill and real decode latency remain abstracted. The three-entry preview is not a hardware capacity. The window ends at t=20 without claiming a real halt or queue-underrun mechanism. A new “What is still omitted?” section explicitly records host/data loading, IFETCH and startup synchronization, actual pipeline timing, omitted hardware and unmodeled enable/masking circuitry. The view makes no claim about a per-tick lane mask or how instruction forwarding terminates in disabled tiles.

Checked program coverage for every resource over ticks 1–20, single issue per resource, eight useful instructions, one PERMUTE issue and the shared one-tick superlane wavefront. All 21 register/SRAM/permutation-staging snapshots match the previous model. Browser checks exercised every transition, queue consumption/NOP countdowns, backward/reset/jump, all-state SVG text bounds, desktop/mobile layouts, focus state and scroll restoration, print restoration, old event controls and source zoom, unique IDs/anchors, no-JavaScript queues/tables and no JavaScript errors or runtime network requests.


## Four-batch teaching model (2026-12-09)

Chapter **03d - Multiple batches in flight** (`#batches`, live panel `#batch-study`) adds a second independent model. The original single-batch section and its executable model/view are preserved byte for byte. The new calculation uses four batches of 32 initialized INT8 elements in each of A, B and C, with 128 output elements. It computes every lane; the topology displays lanes 0, 1, 16 and 17. A complete table records all 128 input positions, permutation source lanes, expected results and currently stored results.

A finite burst launches batches b0–b3 in consecutive ticks. The constructed schedule lasts 23 model ticks. At t=7, ADD simultaneously handles b3 on SL0 and b2 on SL1 while ReLU handles b1 and b0. At t=13, modeled SXM input and output phases overlap between batches. Four batch colors and explicit batch digits distinguish all visible stream values, with at most four tracked streams in a displayed register position. The SRAM inspector changes the four-lane header preview without filtering the other batches. Queues show batch-specific instructions, and the timeline/progress readouts distinguish queue issues, tile actions and completed outputs.

Each batch has separate modeled SRAM storage, while all batches reuse the same seven symbolic stream paths. Provenance tags do not add extra channels. The model rejects wrong-batch or missing operands, stream-register collisions, duplicate output writes, multiple useful issues from one resource in a tick, overlapping arithmetic/input phases at a tile, and INT8 overflow. PERMUTE is issued once per batch; its output phase does not consume an extra issue slot. The assumed overlapping permutation pipeline needs at most 64 staged scalar values in this trace. This is not a claim about real SXM capacity, timing or throughput. A longer continuous burst would need a revised memory schedule. Other architectural omissions from the single-batch model still apply.

Checked all 128 results against a direct array-based reference, the unchanged b0 displayed outputs `[66, 0, 88, 110]`, every one of the 23 transitions, shared-channel uniqueness, per-resource queue coverage, partial/final writes and the simultaneous operations at t=7 and t=13. Checked backward/reset/jump, the SRAM inspector, viewport fit at seven desktop/mobile sizes, all-state SVG text bounds, focus/state/scroll restoration, printing and independent operation of the original model. Embedded initial topology and tables work without JavaScript. Checked unique IDs, anchors, legacy event/source-figure controls and no JavaScript errors or runtime network requests. Print snapshots are QA artifacts, not a separate deliverable.


## Shorter reading path and supporting pages (2026-12-09)

The main page now has nine top-level sections, down from nineteen, and six figures, down from seventeen. Four figures are in the default reading path: the introductory hardware drawing and the three settled showcases. The published floorplan and BERT figure remain available in closed details. The complete chaining, single-batch and four-batch sections, their executable model/view code and all numeric examples are unchanged.

Detailed material was moved to the four supporting pages listed above. The original execution-contract explanation, VLIW analogy, memory-capacity calculation, matrix details, BERT mapping/measurement context, software-stack source figure, networking, synchronization, runtime boundary, tradeoffs and research notes remain available there. The redundant constructed 8-to-5-cycle overlap illustration and hypothetical compiler-pipeline diagram were removed; previous commits retain them. Source figures and their attributions remain intact. Figure letters are retained across the collection.

Cross-page anchors and archived-PDF links were checked. Old main-page links/bookmarks for moved sections and figures redirect to the appropriate page; retired-figure anchors lead to the retained related discussion. The operand-arrival slider now initializes only on its experiment page, while the main page initializes the preserved showcases independently.

Checked all five pages at desktop/mobile widths, embedded images, IDs/anchors and local/vault links, source-figure zoom, optional details, mobile contents, source/model evidence boundaries, all three showcase controls and final numeric results, independent model state, focus/scroll restoration, printing, and JavaScript-disabled reading. Confirmed the settled showcase sections and model/view code are preserved byte for byte. Browser checks reported no JavaScript errors or runtime network requests. QA print files are temporary checks, not committed deliverables.


## TauLang scheduling page (2026-12-09)

Added a second reading page inside `index.html`, rather than another HTML file. Its 13 chapters explain the published TauLang scheduling outline and derive the mechanisms using original, fully specified teaching examples. Sources include TauLang v3 §§2–8 and official OR-Tools and MLIR documentation. The explanation distinguishes a TSP-like research compiler from Groq’s production compiler, and reconstruction pseudocode from implementation details that remain unspecified.

Four interactive experiments cover exact operand arrivals, timing-cluster substitution and contradictory pins, finite repeated-operation resource conflicts, and a bounded joint memory-placement/timing search. The last experiment actually enumerates all allowed placements and ADD issue cycles, accounts for rejected candidates, derives per-resource issue programs and compares the fixed-layout completion of 11 with the joint-layout completion of 9. These are teaching cycles, not performance measurements. The browser does not run TauLang or CP-SAT.

The original chaining, single-batch and four-batch sections are preserved byte for byte. Their toolbar offsets accommodate the new page navigation. Switching pages retains each original model’s state. Supporting reference files remain available. All scripts, diagrams and initial experiment snapshots remain embedded; there are no runtime network requests.

Run the dependency-free mathematical checks with:

```sh
node output/groq-tsp-overview/check-scheduling.cjs
```

The checker extracts and tests the actual model embedded in the HTML. It checks 36 aligned-arrival cases, three cluster modes, 600 finite-loop configurations and 1,105 placement/time candidates against independent arithmetic conditions. Browser checks cover all experiment controls, infeasible cases, page links, browser history, original simulation state, mobile contents, six viewport widths, SVG bounds, current-page printing, useful JavaScript-disabled reading, internal/local links, unique IDs and no page errors or external network requests.


## Example-first scheduling reading path (2026-12-09)

Reworked page 2 after readability feedback. The default path follows one `D = A + B` example through four selectable steps: a mismatched operand arrival, corrected read timing, improved input placement, and emitted resource programs. The topology, times and explanation stay together, with persistent step controls. Mobile uses compact diagrams that fit the viewport.

The short narrative introduces pins and timing clusters in words before formal notation. The complete previous technical discussion, pseudocode and four experiments remain under expandable topic chapters. Deep links open the necessary chapters automatically, including on initial load and when revisiting a closed topic. The free-form arrival exercise now starts with the same M0/M1 layout and read times as the guided example.

Verified every guided step and the retained exercises, direct and repeated deep links, architecture navigation and model state, six viewport sizes, diagram text bounds, printing and script/network errors. The existing dependency-free checker still verifies all 1,105 placement/time candidates and 600 loop configurations. Initial diagrams and tables are embedded for JavaScript-disabled reading, with a written four-step fallback.


## Two-chip clock synchronization (2026-12-09)

Added page 3 inside the same `index.html`. The default reading path identifies initiators before showing three selectable protocol phases: HAC reference-counter calibration/alignment, initial program startup, and runtime drift correction. Each of 16 events states its initiator, the crossing message or local action, the relevant counters or timing, and the resulting state.

The worked reference example uses Figure 7(a)'s echoed parent snapshot and half-round-trip delay estimate, with an invented eight-count epoch, symmetric three-tick links, zero jitter and a two-count initial offset. The startup example follows Figure 7(b)'s parent/child program roles: parent launch at 2, transmit at 8, arrival at 11, and separate local wake-ups at 16. The runtime example compares constructed SAC/HAC phase samples and illustrates why an early program waits longer. Its unequal waits meet at teaching boundary 14.

The page explicitly distinguishes timing samples, startup notifications, kernel payloads and chip-local NOTIFY. It does not claim a host invocation for every reference exchange, automatic compiler insertion of all deskew points, oscillator retuning, zero residual error or an implemented SAC rebasing policy. Exact drift/jitter bounds, correction cadence and safe quiescence remain open questions. The runtime drawing freezes additional drift during its normalized correction window and contains no workload transfer in flight.

Run the embedded model's dependency-free checks with:

```sh
node output/groq-tsp-overview/check-clock-sync.cjs
```

Checked 181 counter-offset cases, 2,676 startup schedules and 490 ideal deskew cases, including invalid model domains. Browser checks exercise all events at six viewport widths, initiator labels, diagram bounds, mobile contents, all three reading pages, browser Back, existing tutorial state, deep links, current-page printing, unique IDs, local links, static reading fallbacks and no script errors or external network requests. The original architecture showcases are unchanged. The existing scheduling model checker still passes.


## Device-side runtime instruction view (2026-12-09)

Extended page 3 with an Instructions/Timing switch for the runtime-drift lesson. The instruction view highlights a conceptual coordinating stream executing `RUNTIME_DESKEW 10` then `NOTIFY`, and worker streams parked on `SYNC`. The same prepared operand remains visible on both chips while live corrections produce the different modeled waits. The view distinguishes an operand that is known before execution from a correction that has not yet been sampled.

A new “What actually executes” chapter distinguishes the host runtime from device-side runtime instruction behavior. It documents the relevant mnemonics, conceptual coordinating/worker sequences, implicit live-counter use, safe-point prerequisites and segment-relative scheduling. The coordinating ICU and actual instruction encoding remain explicitly unspecified.

Additional evidence: Groq patent US12277444B2, “Runtime Resynchronization,” describes determining the current correction when the instruction executes; it also describes periodic runtime deskew and a lower correction frequency than HAC alignment in some embodiments. These are patent embodiments, not claims about a named shipping implementation. SAC rebasing and complete internal feedback remain open.

Verified all five instruction-view events, unchanged base operand, worker parking/local release, view switching with preserved event, six viewport widths, chapter links and no browser errors or network requests. Mathematical checks and earlier page models remain in place.


## Independent-clock drift simulation (2026-12-10)

Added an executable event-driven simulation at `index.html#clock-simulation`. It derives a trace from independent oscillator periods rather than presenting preassigned offsets. The reader can advance one physical edge, rewind, skip to the next instruction milestone, run/pause, reset, change B's clock rate or use a focus view. Each edge updates only that chip's raw local cycle count.

A prepared checkpoint after 24 local cycles issues `RUNTIME_DESKEW 10` and parks workers on `SYNC`. The instruction samples the current local/reference difference, latches it, and starts the modeled local countdown. SAC continues advancing through the pause. Only the affected chip's own edges decrement its wait. `NOTIFY` releases workers when the modeled delay expires. Turning correction off compares a separate fixed `NOP 10` program.

The default fast-B run derives a checkpoint at observer time 216, SAC 24 versus ideal reference 21, and a 13-local-cycle wait. Its releases occur at B=333 and A=340; the fixed-wait comparison would release B=306 and A=340. Residual skew is shown, not forced to zero. The model exaggerates frequency differences, assumes an ideally maintained HAC reference, samples at entry, and counts the wait on the local oscillator. It omits complete wait-control feedback, SAC rebasing, link jitter and local NOTIFY propagation, and stops after one correction. It is not a cycle-accurate Groq implementation or a proof of distributed correctness.

Run the dependency-free model checks with:

```sh
node output/groq-tsp-overview/check-clock-drift.cjs
```

Verified 36 oscillator traces and 2,388 snapshots against independent timing/countdown equations, monotone raw counters, latched correction, worker stalls and release times. Browser checks cover edge stepping/rewind, each checkpoint, own-clock countdown behavior, all rate presets, fixed-wait comparison, run/pause, focus/Escape state, six viewport widths, wave labels, existing page behavior, links, static snapshots, printing, and no script errors or external requests.


## 2026-12-10 - Synchronization patent evidence

Added the [patent research note](../../research/Groq%20TSP%20-%20Synchronization%20patents.md) and a matching expandable reference on [page 3](index.html#clock-patents). The source map includes US10824188B2 (2020), US12277444B2 (2025 publication, 2021 priority), WO2026080715A1 (2026) and US20240393825A1 (2024). The 2020 source PDF is archived in `attachments/patents/Groq-Multichip-Timing-Synchronization-US10824188B2.pdf`; the public download is https://patentimages.storage.googleapis.com/43/d0/9e/948bca4c67c0e4/US10824188.pdf. Its Figures 5 and 6 were visually inspected, including the distinction between adjusted counter stopping and the explicit coarse-startup counter load. Other patent entries cite inspected passages online and do not claim complete product or source-code review.

The numeric example uses an ideal reference, two work segments and no additional drift during waits. It first exposes the incomplete freeze-only state, then shows a clearly hypothetical per-correction SAC reload. Exact insertion policy and deployed repeated-correction semantics remain unresolved. Added links from the distributed and research references and a warning at the one-correction simulator; no simulator algorithm was changed.

Validation: checked the numerical release boundaries (110 and 220), the deliberately incorrect second release (210), unique HTML IDs and every local link/fragment in the three changed HTML files. All existing inline scripts are byte-for-byte unchanged. Browser checks covered direct chapter links and automatic expansion, eight evidence chapters, desktop and phone layouts at 1440/1024/768/390/320px, the existing drift milestone control, supporting-reference navigation and no page errors. Inspected desktop and phone screenshots of the new counter tables. No hardware execution or verification of an actual repeated-deskew implementation is claimed.


## 2026-12-10 - Begin the clock chapter with the timing contract

Rebuilt the third reading page's default path for readers unfamiliar with inter-chip synchronization. The sequence is now: a concrete vector-arrival deadline; definitions of frequency/offset/drift; six required assumptions; hardware limits versus calibration and derived budgets; older program pauses; a cumulative flit-count example; selected core-clock period adjustment; and a comparison with explicit source boundaries. The generic 100 ppm/one-cycle budget, patent 50 ppm example, measured link latency and simulator's 24 work cycles are distinguished.

The two new source-linked diagrams are original teaching illustrations: a 100 ns send / 120 ns arrival / 125 ns read deadline, and a 36q/37q clock period using the patent's 18 GHz example (q about 27.78 ps). The chosen times, nominal period and flit-count observations are not hardware measurements. The count observations do not demonstrate convergence or establish the LUT's gain; they explain error direction and why cumulative traffic counters need not be reset after every adjustment. Clock-period synthesis shapes the generated core clock; no per-correction board oscillator retuning is claimed. Beacon alternatives are kept separate.

Existing protocol events, instruction view, message distinctions and one-correction simulator are preserved inside an expandable older-mechanism reference. Their direct links still work and reveal that reference automatically. The one-correction model now explicitly labels 24 as an arbitrary work length. All existing model and UI scripts remain unchanged. The previous two-correction patent appendix and its unknown/reload distinction remain intact. The introductory reading path also has a PDF export; interactive models and the detailed patent appendix remain in the HTML.

+
+Validation: checked the ordered introductory chapters, source and assumption labels, both diagram text bounds, layouts at 1440/1024/768/390/320px, legacy direct-link expansion, the existing drift milestone and focus controls, startup protocol controls and other reading-page routing. No browser errors were observed. The existing oscillator check still passes 36 traces / 2,388 snapshots. All six existing inline scripts are unchanged. Verified q = 1/(2 × 18 GHz), 36q = 1 ns and 37q ≈ 1.028 ns. Rendered and visually inspected the final eight-page PDF, including the revised flit example and separate reference page; it contains the introductory path rather than interactive appendices.
+
+To reproduce the PDF, run `node export-clock-guide.cjs` from this directory with Playwright installed. Alternatively, set `PLAYWRIGHT_MODULE` to an existing Playwright package and, if needed, `PLAYWRIGHT_BROWSERS_PATH` to its browser cache. An optional first argument selects the output PDF path. The helper selects reading page 3 and uses the guide print class to omit detailed interactive appendices; it does not change the source HTML.
+

## 2026-12-10 - Prioritize the 2020 explanation

The default clock chapter now follows the 2020 synchronization patent as its primary source: assumptions; HAC and SAC; prepared markers; the first adjusted pause; the second-correction bookkeeping gap; and timing-bound/planning questions. The new worked sections expose the freeze-only intermediate values and preserve the unknown full counter update. A possible reload is explicitly hypothetical and is not promoted to an established runtime step.

The 2024 design is now a brief optional comparison after the full primary explanation. Its detailed flit-count example, clock-period illustration and comparison table are inside a separate closed reference. They retain their existing direct links. The 2022 models are separately labelled supplementary, because their free-running SAC description must not replace the 2020 counter-stopping embodiment. Early assumptions and planning tables no longer borrow the 2024 permissions mechanism. Source ordering and the PDF export reflect the same priority.

Validation: checked the 2020-first chapter and source order, closed-by-default supplementary sections, no 2024 permissions in the primary planning table, five viewport widths, preserved direct links into both supplementary sections, and the existing drift milestone control. All model/UI scripts remain unchanged. Rendered and inspected the eight-page PDF: pages 1–6 are the primary explanation, page 7 is the optional 2024 comparison, and page 8 contains sources. The counter examples retain their documented/assumed/unknown distinctions.

+
+## 2026-12-10 - Illustrate observable state and required guarantees
+
+Replaced the default six prose cards in “What must be predictable?” with four concrete visual examples: matched 100-work-cycle markers; reference 98 / local 100 and the observed +2 offset; the 100/120/125 ns arrival deadline; and 10-/12-cycle pauses ending at reference 110. All numbers remain teaching assumptions. Badges distinguish described mechanisms, the undisclosed drift bound and an assumed timing margin. A current observation is explicitly separated from a future-error guarantee, and the unresolved counter update stays unresolved. The full six-condition contract and evidence remain in a closed reference.
+
+Validated all four diagram text bounds, the expandable contract, desktop/phone layouts at five widths and absence of browser errors. Visually inspected the changed PDF page and mobile layout. The PDF remains eight pages; all existing model scripts and other chapter contents are unchanged.
+

## Execution units and instruction families (2026-12-10)

The hardware chapter reproduces the original 2020 Table I, covering MEM, VXM, MXM, SXM, C2C and common ICU control, with original names and notation. [The detailed ISA reference](architecture-reference.html#isa) explains operand forms, memory address-generation controls and the distinction between resource programs and per-lane execution.

An expandable supplement separates NIM numeric-conversion slices and the patent-described RISC-V CCU management processor from the 2020 paper's ISA summary. Three linked patent descriptions establish the additional roles and source limits; no complete NIM opcode list, specific RISC-V profile or uniform cross-generation configuration is claimed. The three settled execution models and clock page are unchanged; the clock-only PDF is unaffected.

Checked both ISA tables at desktop and mobile sizes, internal anchors and cross-page deep links, automatic opening of the unit supplement, source references, duplicate IDs and browser errors. No external requests occurred while reading the pages. The existing inline scripts and three execution showcases were compared byte-for-byte with the previous version.


## Original instruction table and operand investigation (2026-12-10)

The paraphrased main-page table has been replaced with an embedded high-resolution crop of ISCA 2020 Table I (printed p.149 / PDF p.5), including its original caption and attribution. Enlarge uses the existing figure viewer. This preserves the original instruction spelling and notation without implying that the paper lists every operand.

[Operand coverage in the main walkthrough](index.html#isa-operands) and [the research note](../../research/Groq%20TSP%20-%20Instruction%20operands%20and%20source%20gaps.md) distinguish verified operands from missing signatures. The public search checked the ISA patent, a hardware API example archive and the official SDK documentation route; a complete public operand reference was not located. In particular, Send/Receive port and stream argument lists remain unresolved.


## Operand discussion in the main walkthrough (2026-12-10)

The complete verified-operand and source-gap discussion now follows the original instruction table on page 1 at `#isa-operands`. It is visible in the reading flow and has a contents entry. The relevant patent and software sources are also included on that page. The old architecture-reference anchor links to the new location. Execution showcases and scheduling/clock pages are unchanged.


## Who establishes instruction choices? (2026-12-10)

The main operand chapter now explains where instruction context comes from: compiler assignment to a slice's ICU sequence, timed producer/consumer streams, earlier weight installation, patent-described SetVL configuration, and scheduled C2C resources. The original `#isa-operands` link opens this explanation; `#isa-operand-coverage` links directly to the existing inventory. Explicitly omitted table fields are distinguished from actual implicit state, and unresolved ReLU/Send/Receive selectors remain unresolved.


## Short examples for instruction configuration (2026-12-10)

The long ownership table at `#isa-operands` is replaced by five compact examples: select a slice, install weights, meet a stream value at the right time, configure active superlanes, and map a C2C transfer. Each shows the actor and hardware effect. The full operand inventory and source gaps remain in the main HTML under a closed disclosure; direct links to `#isa-operand-coverage` open it automatically. Source boundaries and unresolved selectors are retained.


## Worked instruction-configuration examples (2026-12-10)

The abstract five-card overview is replaced by a four-view step-through study in the main HTML: numerical LW/IW staging and weight reuse, choosing between two arriving input pairs, sending the same vector over one of two example physical links, and applying SetVL to a visible 20 × 16 element grid. Controls remain beside the diagram; only one view is shown at a time. Back, Next and Reset expose the intermediate state. Link wiring, matrix size and event ordering are explicitly teaching constructions; no exact port/stream operand encoding or hardware timings are inferred.

The full operand inventory remains collapsed below the study. The existing large execution models, scheduling page and synchronization page are unchanged.

Checked both numerical matrix results, installed-weight reuse, early/late add results, both destination links, all 20 vector lengths, every displayed stage, Back/Next/Reset, keyboard tabs, five viewport widths, SVG label bounds and disclosure deep links. No browser errors or external requests occurred.


## Instruction controls versus configured state (2026-12-10)

The step-through examples are replaced by a compact per-block map at `#isa-operands`: instruction-level controls, configurable/retained state, and fixed structure. The text explicitly distinguishes configuration settings from ordinary stored data and leaves undocumented stream/port/mapping details unresolved. No exact binary encoding is inferred. The detailed operand inventory remains expandable below the map. The removed interactive version remains in Git history.


## ISA source cleanup (2026-12-10)

The original 2020 instruction table is retained. The inferred per-block configuration/state/fixed-structure classification is removed. The main page now lists only directly sourced controls, with separate unknowns and document-specific provenance. Hypothetical Send/Receive signatures and duplicated explanatory ISA tables are removed. The operand research note is consolidated into a source inventory; no register layouts, implicit selectors or SDK emission mechanisms are reconstructed. Established execution, scheduling and clock chapters are unchanged.
