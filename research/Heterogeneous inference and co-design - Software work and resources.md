# Heterogeneous inference and co-design - Software work and resources

**Review date:** 2026-12-07. **Purpose:** record the discussion about NVIDIA/Groq, Intel/SambaNova, AMD/Taalas and OpenAI Jalapeno, with initial technical reading specific to those initiatives. This expands the research context; it does not select a new framework scope or implementation project.

**Evidence:** selected official architecture articles, engineering write-ups, historical compiler material and public repository documentation. No accelerator, compiler SDK, serving deployment or benchmark was run. Historical material is identified explicitly. Possible projects below are our interpretation, not claims that the vendors offer the required extension interfaces.

## 1. What kind of software can we work on?

Software-hardware co-design means that software requirements influence architecture and hardware capabilities influence software design. Optimizing code for a fixed device is hardware-aware software optimization. It becomes a co-design contribution when the evidence also informs hardware choices, such as memory capacity, communication primitives or synchronization support.

| Software artifact | Input | Output | Concrete work |
| --- | --- | --- | --- |
| Heterogeneous graph compiler | Model graph, device capabilities and constraints. | Per-device programs and explicit transfers. | Partition operations, select layouts and lower each partition to its backend. |
| Memory and communication scheduler | Operations, dependencies, memory limits and transfer costs. | Buffer allocation and an execution schedule. | Reuse storage safely, keep useful tensors local and overlap transfers with computation. |
| Inference runtime | Requests, cached state and resource availability. | Routing, batching and execution decisions. | Coordinate prefill/decode pools, handle backpressure and avoid redundant work. |
| Performance model or simulator | Workload plus a hardware or deployment configuration. | Estimated latency, utilization, traffic and bottlenecks. | Compare configurations and explain when communication cancels a compute improvement. |
| Optimization and validation framework | A baseline implementation or execution plan. | Checked alternatives and reproducible comparisons. | Search rewrites, fusion boundaries, layouts, schedules or placement. |
| Model-to-hardware compiler | Model, parameters, numerical contract and implementation constraints. | A hardware representation for downstream EDA tools. | Specialize computations, choose precision and generate implementations for verification and physical evaluation. |

These are possible software products. They need not all belong to one project. The last is closest to circuit design and requires more hardware knowledge; the others can be pursued primarily through compiler and systems software.

## 2. NVIDIA + Groq

### Documented architecture and co-design boundary

The December 2025 agreement was a non-exclusive technology licence with key personnel joining NVIDIA; Groq remained independent. See the [official transaction announcement](https://groq.com/newsroom/groq-and-nvidia-enter-non-exclusive-inference-technology-licensing-agreement-to-accelerate-ai-inference-at-global-scale).

NVIDIA's Groq 3 LPX description assigns prefill and decode attention to Rubin GPUs, with latency-sensitive FFN/MoE work on LPUs. Decode repeatedly exchanges intermediate activations. The LPU compiler controls computation, movement and synchronization, including explicit use of on-chip memory. This is architecture-compiler co-design, with an additional heterogeneous runtime layer. See [NVIDIA's technical article](https://developer.nvidia.com/blog/inside-nvidia-groq-3-lpx-the-low-latency-inference-accelerator-for-the-nvidia-vera-rubin-platform/).

### Software work this motivates

- A compiler scheduler that produces a legal, timed placement of operations and data movement, rather than relying on dynamic hardware scheduling to resolve everything.
- A GPU/LPU partitioning and communication planner that evaluates complete request latency, including activation transfers and resource contention.
- Tools for identifying avoidable movement, schedule gaps and synchronization costs in a compiled execution plan.

These are candidate projects. Access to the current LPU compiler, schedule format and profiling interfaces remains to be established.

### Initial reading

1. **Current system:** [Inside NVIDIA Groq 3 LPX](https://developer.nvidia.com/blog/inside-nvidia-groq-3-lpx-the-low-latency-inference-accelerator-for-the-nvidia-vera-rubin-platform/), 2026-03-16. Read **Tensor-first compute and explicit data movement**, **Deterministic, compiler-orchestrated execution**, and **Decode phase: A repeated multi-engine loop**. Figures 6-7 explain the GPU/LPU boundary. This is the current architecture overview, not an SDK tutorial.
2. **Single-chip compiler contract:** [Think Fast: A Tensor Streaming Processor (TSP) for Accelerating Deep Learning Workloads](https://doi.org/10.1109/ISCA45697.2020.00023), ISCA 2020. Start with the stream programming model and instruction timing: how the compiler makes operands and instructions meet at the right place and time. Historical first-generation architecture; its capacities and ISA details should not be assigned to Groq 3. Metadata and indexed excerpts checked; full reading remains open. [Historical vendor PDF](https://groq.humain.ai/wp-content/uploads/2020/06/ISCA-TSP.pdf).
3. **Multi-chip compiler contract:** [A Software-defined Tensor Streaming Multiprocessor for Large-scale Machine Learning](https://doi.org/10.1145/3470496.3527405), ISCA 2022. Investigate software-scheduled communication, topology, synchronization and runtime deskew. Historical multi-chip design; metadata and indexed excerpts checked. [Historical vendor PDF](https://www.groq.com/wp-content/uploads/2023/05/GroqISCAPaper2022_ASoftwareDefinedTensorStreamingMultiprocessorForLargeScaleMachineLearning-1.pdf).
4. **An accessible technical explanation:** [Stanford seminar: Dataflow for convergence of AI and HPC - GroqChip!](https://www.youtube.com/watch?v=kPUxl00xys4), Dennis Abts / Oskar Mencer, 2022. A primary-author walkthrough of streams, locality, compiler scheduling and scale-out. Talk description checked; video not watched in this review.

The historical PDF and DOI endpoints could not be fetched directly by the browsing tool during this review, although indexed paper excerpts were available. They are reading leads, not locally archived or fully reviewed papers. The seminar and current NVIDIA article provide alternative starting points.

### Questions to investigate

- Which compiler IR, schedule dumps, simulator and profiling interfaces can external developers actually obtain?
- Which GPU/LPU boundaries are configurable, and what is the contract for moving intermediate activations?

## 3. Intel + SambaNova

### Documented architecture and co-design boundary

The joint blueprint assigns GPUs to prefill, SambaNova RDUs to decode, and Xeon CPUs to orchestration and agent tools. The November 2026 demonstration pairs Intel GPU D-Series with SambaNova SN50. Its serving path uses Dynamo, vLLM and NIXL over UCX/RDMA for KV-cache transfer. See the [blueprint](https://sambanova.ai/press/sambanova-announces-collaboration-with-intel-on-ai-solution) and [demonstrated system](https://sambanova.ai/blog/the-air-cooled-token-factory-intel-gpu-d-series-sambarack-sn50).

The most immediate software opportunity is system integration and execution planning across existing device types. The collaboration alone does not establish a jointly redesigned processor ISA.

### Software work this motivates

- A runtime policy that places requests using load, cached prefixes, prompt length and expected decode work.
- KV-cache transfer and lifetime management: representation compatibility, ownership, asynchronous completion and safe reuse.
- Profiling and deployment models that separate prefill, transfer, queueing and decode costs before recommending resource allocations.
- RDU compiler transformations and tuning, if the necessary compiler interfaces are accessible.

### Initial reading and code

1. **Actual integration:** [The Air-Cooled Token Factory: Intel GPU D-Series + SambaRack SN50](https://sambanova.ai/blog/the-air-cooled-token-factory-intel-gpu-d-series-sambarack-sn50), 2026-11-15. Start at **The Blueprint for Air-Cooled Data Centers**. Trace request routing, KV handoff and prefix reuse. It names the relevant software components; it does not publish the entire demonstrated deployment.
2. **Current RDU mapping:** [Hot Chips 2026: Dataflow at Scale](https://sambanova.ai/blog/hot-chips-2026-dataflow-at-scale), by SambaNova's chief architect, 2026-09-02. Read **How Dataflow Turns Bandwidth into Tokens** for compiler mapping, persistent execution, buffering and communication. Retain the article's distinction between modeled scaling and measured evidence.
3. **Concrete compiler/runtime decomposition:** [DataScale: Software Overview](https://www.alcf.anl.gov/sites/default/files/2024-11/DatascaleSoftwareOverviewFinal.pdf), SambaNova slides hosted by Argonne, May 2024. PDF pages 5-8 cover graph compiler, kernel compiler, PEF executable, fusion modes and heuristics; pages 10-15 cover runtime and diagnostics. It names **SambaTune**. This is historical DataScale/SambaFlow material, not documentation of today's SN50 integration or a promise that its controls remain unchanged.
4. **Actual compilation API example:** [SambaNova `hello_world/logreg.py`](https://github.com/sambanova/tutorials/blob/main/hello_world/logreg.py). Inspect `samba.from_torch_model_`, `samba.session.compile`, the generated PEF and the separate execution path. This is a historical training/tutorial example, not an SN50 LLM deployment recipe. Requires a compatible proprietary SambaFlow environment; it was not run.
5. **Code for components explicitly named in the joint system:** [Dynamo](https://github.com/ai-dynamo/dynamo), its [disaggregated-serving explanation](https://docs.nvidia.com/dynamo/dev/knowledge-base/concepts/system-architecture/disaggregated-serving), and [NIXL](https://github.com/ai-dynamo/nixl). For NIXL, start with [`docs/nixl.md`](https://github.com/ai-dynamo/nixl/blob/main/docs/nixl.md), [`docs/python_api.md`](https://github.com/ai-dynamo/nixl/blob/main/docs/python_api.md) and `examples/python/expanded_two_peers.py`. These expose orchestration and transfer abstractions actually relevant to the announced system; repository availability does not establish that its exact Intel/SN50 adapters are public.

The SambaFlow developer getting-started endpoint referenced by the tutorial could not be retrieved during this review. The accessible source example and vendor-authored Argonne slides are the initial alternatives. Repository links track mutable branches; a deeper source audit should pin revisions.

### Questions to investigate

- Are the demonstrated Intel/SN50 vLLM integrations and their KV-cache handoff contracts publicly obtainable?
- Which scheduling, transfer and compiler-tuning controls are exposed to users, and which require vendor access?

## 4. AMD + Taalas

### Documented architecture and co-design boundary

Taalas describes converting individual models into specialized silicon. Its HC1 demonstrator implements Llama 3.1 8B; the launch account describes low-precision parameters, configurable context length and LoRA support. This is model-hardware specialization. Treating EDA as an optimization backend is our interpretation of that boundary, not a published description of the proprietary toolchain. See [Taalas's technical launch account](https://taalas.com/the-path-to-ubiquitous-ai/).

AMD's [November 2026 filing](https://ir.amd.com/financial-information/sec-filings/content/0001193125-26-472370/d171551ds3asr.htm) records completion of the acquisition on November 17. Acquisition does not by itself establish a shipped AMD/Taalas compiler or public SDK.

### Software work this motivates

- Model preprocessing, precision selection and numerical validation before hardware specialization.
- A model-to-hardware generation pipeline, if its intermediate representations and backend interfaces become accessible.
- Experiment tooling that relates model quality and performance to implementation cost; serving/runtime tooling for the flexibility that remains exposed.

These are inferred work categories. We have not established that an external user can modify the Taalas compiler, generate a chip implementation or run its hardware simulator.

### Initial reading

1. **Start here:** [The path to ubiquitous AI](https://taalas.com/the-path-to-ubiquitous-ai/), Ljubisa Bajic; mission log dates it 2026-02-19. Focus on **Total specialization**, **Merging storage and computation**, and **Early Products**. The numerical format and remaining LoRA/context flexibility matter to understanding what is fixed and what software can still change. Vendor performance claims and quantization-induced quality changes must be considered together.
2. **Concrete supported demonstrator:** [HC1 product page](https://taalas.com/products/). Establishes the named model and offered service/API entry point. It is a product description, not an ISA, compiler manual or hardware-generation API.
3. **AMD integration context:** [AMD acquisition announcement](https://ir.amd.com/news-events/press-releases/detail/1296/amd-acquires-taalas-to-advance-compute-solutions-for-rapidly-growing-ai-inference-market). Read for the intended role alongside AMD's accelerator/system portfolio. It establishes intent, not a technical integration recipe; the later filing above establishes closure.

No detailed Taalas compiler manual, public model-to-hardware source release or EDA flow was established from these sources. General EDA tutorials would not fill that vendor-specific evidence gap, so they are not substituted here.

### Questions to investigate

- What is the actual customization input: graph, weights, numerical formats, adapters, or a restricted combination?
- Which costs and constraints can be evaluated in software before fabrication, and can outsiders access those evaluators?

## 5. OpenAI Jalapeno

### Documented architecture and co-design boundary

Jalapeno is a programmable LLM inference accelerator developed with Broadcom and Celestica. OpenAI describes local tensors, explicit communication, predictable synchronization, and explicit placement of model state. New model families still require kernels and model-specific optimization. See the [announcement](https://openai.com/index/openai-broadcom-jalapeno-inference-chip/) and [architecture/results article](https://openai.com/index/jalapeno-first-results/).

Separate two loops: optimizing programs that execute on the chip, and optimizing the hardware descriptions from which a chip is built. Both use software tools; their validation and metrics differ.

### Software work this motivates

- Compiler lowering and kernel generation for explicit placement, movement and synchronization.
- Mapping and scheduling across a connected accelerator system, evaluated on complete inference requests.
- Agent harnesses for proposing kernel changes with trusted evaluation.
- For hardware development, harnesses around RTL changes, behavioral verification and power/performance/area evaluation. This requires additional hardware expertise.

The publications establish these work categories, but the reviewed sources do not provide a public Jalapeno compiler source tree, complete ISA specification or runnable device simulator.

### Initial reading

1. **Programming and system behavior:** [Jalapeno's first results](https://openai.com/index/jalapeno-first-results/), 2026-08-25. Start with **Architecting for speed and efficiency within a single chip** and **We used AI to design the chip, and designed the chip so AI could program it**. These are the most directly relevant sections for a compiler/software reader. Whole-system comparisons and selected-kernel improvements are different results.
2. **Hardware optimization workflow:** [Advancing chip design with OpenAI models](https://openai.com/index/advancing-chip-design-with-our-models/), 2026-11-18. Read **Improving Jalapeno's compute blocks**, then the AMD collaboration for a clearer description of RTL rewriting, behavioral checks and Synopsys evaluation. Power/performance/area and block-level cell-area results should not be presented as application speedups. This explains the hardware-development loop, not Jalapeno's compiler API.
3. **Primary speaker explanation:** [Richard Ho on Jalapeno's early performance](https://forum.openai.com/public/videos/richard-ho-on-openai-jalapeno-chips-early-performance-2026-08-25). Useful as an introduction to the co-design rationale. The public summary was checked; playback may require sign-in and the video was not reviewed in this pass.

### Questions to investigate

- What are the kernel language, compiler IR and interfaces for controlling placement and synchronization?
- Which programming tools and performance information are available outside OpenAI and its partners?

## 6. How this could connect to our framework

A possible extension would search execution plans as well as local IR rewrites: partitioning, layouts, fusion boundaries, buffer placement and communication schedules. Another would analyze why a candidate stalls or transfers too much data before asking an agent to modify it. Neither extension is selected here.

A simulator could add a co-design dimension by varying hardware parameters while keeping the workload and compilation strategy explicit. Predictions would need calibration; simulator improvement is not demonstrated hardware improvement. No target-specific public simulator was established for the four initiatives in this initial review.

The immediate reading path is: NVIDIA's current GPU/LPU architecture plus the older Groq compiler model; Intel/SambaNova's integration article plus the historical compiler slides; Taalas's launch account to establish its specialization boundary; Jalapeno's programming discussion and its separate hardware-design workflow. This should reveal which interfaces are worth investigating before proposing implementation work.

Related: [[papers/README]], [[research/Fusion and cross-layer execution - Resource map]], [[research/approaches/KernelForge]], [[research/approaches/CAKE]].
