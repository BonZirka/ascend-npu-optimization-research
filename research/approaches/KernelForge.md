# KernelForge approach review and implementation inventory

**Template:** [[templates/Approach Review]]. **Review date:** 2026-12-02. **Source:** [AMD-AGI/Hyperloom, `40b68c4b6f5becd51919855d9e9b283fa07f4602`](https://github.com/AMD-AGI/Hyperloom/tree/40b68c4b6f5becd51919855d9e9b283fa07f4602), the 2026-11-25 revision underlying our diagrams. **Evidence:** static source inspection, including command registration, backend prompts, campaign execution, measurement/checking, assembly rebinding, providers, memory and exports. No GPU campaign, profiler or LLM run was performed.

The companion [[research/approaches/KernelForge - Interface inventory]] lists CLI declarations, selected data schemas, literal configuration-variable names and the Python source-file index. Its index covers 388 Python files / 91,726 lines under `src/kernelforge`, excluding `tests`; this includes bundled resource/example scripts. Indexing a file is not a claim that every line was audited. External compilers and libraries have their own version-dependent implementations.

KernelForge is the bundled kernel-development subsystem of Hyperloom, with its own `kernelforge` command. Its central abstraction is a **campaign over a Git workspace, a kernel implementation and a protected measurement driver**. Most backends supply language/domain instructions to a general coding agent. The host owns candidate collection, canonical checking, timing, scoring, commit/revert and persistence.

## 1. Problem and scope

The direct objective is a faster checked implementation of an operator or kernel family on AMD GPUs. Tasks can involve one source file, several tracked implementation files or repository-level integration. A campaign normally retains the compiler implementation and changes kernel code, dispatch or assembly. Its successful output is not automatically a generalized compiler pass.

The outer [[research/approaches/Hyperloom]] runtime may invoke the KernelForge rewrite controller after supplying workload and profiling context. An engineer can also invoke a single `forge-loop` campaign directly. GEAK is a separate backend selected by the outer runtime; it is not a synonym for KernelForge. [Command registration][cli] [Outer dispatch][dispatch]

### Packaging and dependencies

- Distribution at this snapshot: `hyperloom-inference_optimizer`, version `1.2.0`, Python `>=3.10`.
- The bare distribution declares no third-party runtime dependencies. `[forge]` installs CLI/config/agent dependencies; `[forge-profiling]` supplies Python dependencies for the system-installed ROCm Compute Profiler.
- ROCm PyTorch is deliberately not installed through a generic Torch dependency: the environment must supply the appropriate build.
- Triton, FlyDSL, AveLang, CK, AITER, hipBLASLt, ROCm tools, GPU drivers and framework checkouts are environment dependencies, not ten toolchains implemented inside KernelForge.
- Claude, Codex and DeepSeek Harness are agent-provider integrations. They are separate from kernel backends. [Package metadata][package] [Provider registry][providers]

### Hardware

Architecture policy distinguishes CDNA and RDNA profiles, including profiler availability, occupancy assumptions and permitted backends. Known product aliases map to gfx targets; the same gfx ISA can identify more than one product, so product and target identity should not be conflated. The code contains gfx942/gfx950 and RDNA paths such as gfx1100/gfx1151/gfx1201. Presence of a profile is not a reproduction of all backends on all devices. [GPU architecture policy][arch]

## 2. Inputs and outputs

### Commands

| Command | Input and purpose | Output/boundary |
| --- | --- | --- |
| `forge-loop` | Kernel, protected driver, Git workspace, backend, task context, hardware and budget. | Selected implementation, measurements, candidate history and resumable campaign state. |
| `kernel-rewrite-controller` | Handoff directory containing `workload.md`, `serving-context.md`, `trace-evidence.md`, `repositories.json`; total budget and output directory. | Selected operator tasks, child campaigns and published patches. It chooses what to investigate; it is not the per-kernel editor alone. |
| `forge-rewrite-by-flydsl` | Existing implementation, source/workspace/driver contract and rewrite settings. | Correctness-only PORT into FlyDSL, nested OPTIMIZE campaign, optional framework apply-back and report. This is a language migration workflow. |
| `forge-fuse` | Framework/model/source context, discovery evidence and serving/check settings. | Source-confirmed fusion proposals, authored changes, A/B checks and integration evidence. Includes a path to claim an existing vLLM compile pass that is present but disabled. |
| `gemm-tune run` | Model/framework/precision, observed or derived GEMM shapes, GPU selection and tuning budget. | Routed deterministic tuner results and dispatch/configuration artifacts. |
| `gemm-tune plan` | Routing inputs. | Tuning plan without performing the full tuning run. |
| `gemm-tune evidence` | Serving evidence inputs. | Shape/demand evidence for routing and coverage work. |
| `roofline-ceiling` | Timed command or task configuration, sources/cases and device context. | Analyst-authored per-case ideal latency report plus derivation and evidence. |
| `export-runs` | One or more campaign log roots and an output path. | JSON for KB ingestion; not a portable executable campaign archive. |

Exact command names come from registration, not shortened prose labels. The generated interface inventory retains flags and declaration locations, including shared option groups. [CLI registration][cli] [CLI reference][cli-doc] [Rewrite runner][rewrite] [Fusion claim path][compile-pass]

### Central campaign contract and defaults

| Setting | Source behavior at this revision |
| --- | --- |
| `--workspace` | Required Git workspace. Canonical kernel/driver paths and history are tied to it. |
| `--kernel`, `--driver` | Fresh-campaign inputs. Resume loads the stored campaign contract. |
| `--program-md-file` | Optional task description copied and hashed into the campaign. |
| `--source-files`, `--target-functions` | Orientation, source mapping, profiling and identity hints. They are explicitly **not** a general edit/function allowlist. |
| `--kernel-backend` | Selects one domain prompt. Unknown backend names have a FlyDSL fallback in campaign configuration; validate selection explicitly. |
| `--max-hours` | Default `1.0`; CLI enforces at least one hour. Shared absolute deadlines and per-session limits are separate controls. |
| `--lanes` | Default maximum `3`, range `1..8`; actual width depends on the analysis focuses. |
| `--nproc-per-node` | Default `1`; larger values use the distributed driver contract. |
| `--bench-repeat` | Default `1`; larger values ask the driver for additional in-process repetitions. |
| `--case-aggregate` | `arithmetic` by default; `geometric` is available and immutable per campaign. |
| `--snr-threshold` | Default `30` dB for the driver pre-filter. Not a universal numerical-equivalence specification. |
| `--prepare-task` | On for fresh campaigns: deterministic preflight, then a preparation agent when repair is needed. Resume uses the frozen driver contract. |
| `--profiling` | On, but short runs and target availability constrain whether hardware profiling is requested. CLI describes the long-horizon profiling tier for budgets over two hours. |
| `--roofline-ceiling` | Off by default. Enabling it spends time on an analyst session/evidence collection. |
| `--roofline-target` | Default `0.0`, disabled; optional attainment-based stopping, not candidate acceptance. |
| `--commit-new-path` | Repeatable admission of new files. Protected measurement paths remain excluded; `**` is rejected. |

The immutable configuration stores driver/context digests, backend, target, base commit, branch, framework/operator identity, implementation signature, scored-case aggregation, repeats, ranks, allowed new paths and agent relay policy. It is more specific than a prompt plus an IR file. [Loop CLI][loop-cli] [Campaign schema][campaign]

## 3. Representation and permitted changes

### Registered kernel backends

The registry contains ten names. Except for concrete helpers such as assembly capture/rebuild, these chiefly select agent expertise and knowledge. Registration does not imply an independent compiler adapter or that the environment has the required library installed. [Registry][backends] [Prompt assembly][backend-base]

| Name | Agent-facing implementation | Main choices/constraints |
| --- | --- | --- |
| `triton` | Python `@triton.jit` kernels and dispatch. | Blocks, warps, stages, tiling, fusion, autotuning and resource pressure. |
| `gluon` | Triton Gluon Python kernels. | Explicit layouts, shared storage, software pipelines and lower-level GPU operations. Shares Triton infrastructure. |
| `flydsl` | Python FlyDSL producing MLIR. | Layouts, tiled copies/MMA, synchronization and hardware-specific scheduling. |
| `ave` | Existing AveLang source. | Installed language/compiler syntax, register tiling, LDS, memory and synchronization; prompt prohibits switching DSL. |
| `hip` | HIP C++ and HipKittens code. | Explicit GPU operations, memory layout, inline assembly, launch/tile configuration. |
| `ck` | Composable Kernel C++ templates. | Tile/pipeline parameters, instances and factories. |
| `hipblaslt` | Library integration, algorithm/solution selection and TensileLite-related configuration. | GEMM layouts, precision, epilogues, workspace and solution search. |
| `aiter` | AITER operator integration and tracked implementation source. | Dispatch, existing operators and measured alternatives; prompt may direct the agent to other language implementations available in the repository. |
| `fusion` | Framework integration and fused kernels, particularly serving paths. | Fewer launches, graph-safe execution, numerical behavior and integration checks. |
| `assembly` | Full AMDHSA `.s` source, not instruction-only disassembly. | Fixed frontend/launcher/oracle/specialization; edit instructions/resource declarations while preserving the launch contract. |

### IR, source and artifact inventory

| Representation | Where it enters the system | Editable search object or supporting artifact? |
| --- | --- | --- |
| Python task/model/operator source | Source backends, fusion, repository tasks. | Editable implementation, subject to protected-file rules. Not itself an IR. |
| Triton IR / TTIR | External Triton compilation; discussed in bundled lowering knowledge. | Compiler representation. The direct assembly adapter reads final `amdgcn`, not a generic TTIR checkpoint. |
| TritonGPU IR / TTGIR | External Triton/Gluon layout and GPU lowering. | Compiler representation explained to the agent, not a registered arbitrary-TTGIR editing mode. |
| TritonAMDGPU stage | External AMD lowering documented in Triton/Gluon knowledge. | Target-lowering context; do not count it as a separate Forge-owned compiler. |
| Fly MLIR dialect | FlyDSL compiler; bundled authoring knowledge describes tracing to Fly MLIR. | Usually produced from edited Python. Assembly capture can parse/hash retained source MLIR. |
| MLIR `gpu`, `arith`, `scf`, `memref`, `vector` operations | FlyDSL tracing described in bundled authoring guidance. | These are constituent dialects of that external compiler's MLIR, not five independent KernelForge input modes. Python `for`/`if` rewriting is described as producing `scf.for`/`scf.if`. |
| MLIR GPU module | FlyDSL assembly adapter imports MLIR `ir` and `gpu` bindings. | Used to reconstruct/rebind a compiled function and its binary. This is a real MLIR API integration, not a generic optimization-pass search engine. |
| ROCDL | External FlyDSL lowering documented in bundled language guidance. | Target-specific compiler layer. Installed compiler version determines the complete dialect/pass list. |
| LLVM IR | External compiler stage described in FlyDSL guidance and the HIP/ROCm toolchain. | Not a dedicated registered LLVM-IR rewrite backend; no Alive2-based gate in the inspected core. |
| AMDGCN / AMDHSA assembly | Triton `compiled.asm['amdgcn']`, FlyDSL `*_final_isa.s`, HIP saved compiler temporaries. | Direct editable object in assembly campaigns. Target directives and complete kernel metadata are required. |
| Relocatable `.o` | `llvm-mc` output during assembly rebuild. | Intermediate build artifact, not normally agent-authored. |
| `.hsaco` code object | `ld.lld` output or external compiler binary. | Executable artifact reconnected to the original launcher; not the text-editing interface. |
| TensileLite YAML / algorithm configurations | hipBLASLt expertise and external tuning/library workflows. | Configuration/implementation knowledge, not a new IR universally parsed by Forge. |
| vLLM compile-pass flags and graph effects | Fusion's existing-pass claim path. | Can enable a pass and verify activation/serving effect; this is not evidence that Forge synthesizes arbitrary new compiler passes. |

The detailed external compiler pipelines above are backed partly by bundled language knowledge, whereas capture/rebuild behavior is backed by executable adapter code. KernelForge does not own a single universal IR shared by all ten backends. [Triton lowering knowledge][triton-ir] [FlyDSL authoring knowledge][fly-ir] [FlyDSL adapter][fly-asm] [Triton adapter][triton-asm]

### Assembly adapter specifics

- Triton/Gluon requires a direct fixed `JITFunction`/compiled specialization; autotune/heuristics must first resolve to a fixed choice.
- The Triton manifest fingerprints the compiler version and compiled specialization. A mismatch requires a separate campaign. The fingerprint is not a digest of tensor addresses or runtime grid values.
- The Triton adapter compares ABI/shared-memory declarations but deliberately allows register-resource count fields to differ. It builds a distinct `CompiledKernel`, rather than overwriting Triton's shared JIT cache.
- FlyDSL capture requires retained source IR from a fresh specialization, normalizes/hashes it with MLIR APIs and finds exactly one fresh final-ISA dump. Cached artifacts lacking the source are refused.
- HIP capture invokes `hipcc` with `--genco`, `-save-temps=obj`, explicit target and stable compilation-unit identity, requiring one device ISA file. Original defines/includes belong in the supplied flags.
- Reassembly requires `.amdgcn_target`, AMDHSA kernel descriptors and AMDGPU metadata. Requested target features must match.
- `llvm-mc` emits a fresh object; `ld.lld -shared --no-undefined` emits HSACO. Staging beside the destination allows atomic replacement.
- Preparation compares the original source with its unchanged assembly roundtrip. The source remains the incumbent; preparation alone is not a performance KEEP.
- Only the declared assembly file is the intended edit surface; the launcher, manifest, driver, ABI and specialization are frozen. [Assembly compiler][assembler] [Capture][capture] [HIP capture][hip-asm] [Preparation][assembly-prep]

## 4. Responsibilities

### Agents and deterministic components

| Component | Reads/does | Authority boundary |
| --- | --- | --- |
| Task-preparation agent | Repairs/authors a driver that fails deterministic measurement preflight. | Preparation can change the harness before it is frozen. A protected driver is not automatically a human-certified oracle. |
| Analysis agent | Current canonical source, case map, timings, knowledge, optional hardware profiles; produces evidence and lane focuses. | Does not optimize the canonical implementation. Evidence is tied to a commit and can become stale. |
| Implementer | Task description, editable targets, domain prompt, analysis, prior iterations/lessons and deadline. | Writable coding session; may compile, run tools, test and revise inside its session. |
| Merge Implementer | Lane candidates and measurements. | Starts with the best-scoring lane; incorporates other changes subject to its own measurements and the final canonical gate. |
| Supervisor | Stalled trajectory and current evidence. | Redirects search; a stall does not itself terminate the campaign. |
| Session record/distillation work | Iteration outcomes, lessons, insights and summaries. | Carries experience into future prompts; it does not certify correctness. |
| Rewrite-controller analysis | Workload handoff and repositories. | Selects operator tasks/priorities and starts child campaigns. It is above a single forge-loop. |
| Roofline analyst | Device identity, observed timings, trace and sources. | Authors the estimate and derivation; arithmetic is not independently recomputed by the report reader. |
| Python host | Admission, workspace checks, builds, canonical checks/measurements, scoring, commits, archives and recovery. | Final candidate KEEP/REVERT is not based on the LLM's claimed speedup. |

### Provider-specific behavior

Built-ins are `claude`, `codex` and `deepseek`; third parties can register via `kernelforge.agent_providers`. Selection, credential/model ownership, availability probes and fallback are explicit runtime policy. DeepSeek is not auto-selected. Snapshot model defaults are `claude-opus-5-5`, `gpt-6-astra`, `deepseek-v4-flash`; shared default reasoning effort is `high`. These are source defaults, not recommendations or assertions of current vendor availability. [Provider registry][providers] [Model defaults][models]

The Claude provider declares stop hooks, native subagents, MCP, workspace guarding, session environment/process marking and shared prompt caching. Codex declares resumability, native subagents, MCP, sandbox support, workspace guarding and environment propagation, but not stop hooks. DeepSeek declares resumability, sandbox/probe/environment/guard support without the same MCP/subagent/hook surface. A provider capability flag is a contract, not proof of complete process isolation. [Provider contract][provider-base]

Parallel lanes require environment propagation so build caches cannot be shared accidentally. Missing stop hooks cause a warning rather than automatic refusal: protected-state checks still occur at the lane/canonical boundary. [Lane policy][lanes]

### Prompt composition

The Implementer system prompt combines task/program context, one backend's expertise, knowledge pointers, measurement gate instructions, deadline and workspace/process rules. The per-session prompt names the task and prior experience. The coding session can use read/search/write/shell tools. Optional in-session checks let it repair failures before returning; only compatible, unchanged-tree benchmark evidence can be reused by the host. [Implementer construction][agent]

The default knowledge strategy uses compact pointers rather than placing the entire local wiki in every prompt. Hardware, methodology, language and framework material are separate sources. Current source, historical measurements and model inference should not be treated as interchangeable evidence. [Knowledge construction][knowledge] [Analysis bundle][analysis-bundle]

### Experience and reuse

Past iterations contribute candidate digests, full patches, error signatures, lessons and accumulated insights. A dedicated measured-negatives prompt section labels a prior direction `IN SCOPE`, `RE-OPENABLE` or `UNSCOPED` according to recorded cases and fixed conditions. It has a 6,000-character overall budget and a 200-character minimum allocation per retained entry. This is scoped advice to the agent, not a deterministic ban on proposing a previously rejected edit. It is relevant to our rejected-candidate direction, but it does not settle how to suppress engineer-rejected false positives. [Measured negatives][negatives]

KB warm-starts are applied in an isolated workspace, rebuilt, checked and timed on the current machine before adoption. Historical speedup claims alone do not qualify a candidate. Missing/unusable evidence can leave a solution as reference material, rather than an accepted starting point. Local and remote KB modes are distinct; export has a narrower contract than campaign recovery, as described below. [Warm-start][warmstart]

## 5. Workflow and concrete example

### Core forge-loop

1. Resolve fresh/resumed campaign, Git branch, identities, configuration, provider and budgets. Refuse incompatible resume state.
2. Verify the driver emits required correctness, timing, graph and loaded-source evidence. On a fresh campaign, a preparation agent may repair it; then preflight runs again.
3. Establish original-source per-case timings and correctness. Optional KB warm-start candidates must be applied, rebuilt, checked and remeasured locally.
4. For assembly: capture/bind compiler output, prove the edited source is consumed, check numerical independence and record roundtrip evidence.
5. Resolve commit-bound Analysis, with static or profiled evidence. Plan one or more focuses; use Supervisor review when due.
6. Run Implementer lane sessions. Multiple lanes use separate workspace copies and a shared device queue; GPU measurements are serialized even when agent reasoning overlaps.
7. Merge multiple changed lanes into one candidate when needed. Refuse protected-file changes, lingering workspace/device contention or empty changes as appropriate.
8. Force relevant rebuilds, run build, driver correctness, repeated timing, register inspection and backend-specific acceptance.
9. Commit a qualifying candidate as the new best; otherwise revert/discard candidate changes. Persist evidence and update experience.
10. Continue according to budgets, operator stop, target settings and safety/recovery state. Diversification and Supervisor intervention respond to stalls rather than proving search completion.
11. Publish selected patch, canonical measurements, history, usage and checkpoint information. Assembly returns the original source if no accepted candidate beats it. [Loop bootstrap][bootstrap] [Iteration collection][iteration] [Verdict][verdict] [Scoring runtime][score-runtime]

### Concrete shipped example

`examples/triton2asm-vector-add` starts with masked FP32 addition. Its driver covers random/unit/near-zero/zero inputs, exact outputs, input preservation, a nondefault stream and graph replay after changing inputs. The numerical contract includes eager/graph modes and five repetitions. These are finite tests of that vector-add task, not generic compiler verification. The example explicitly promises execution validation, not a speedup. [Example and driver][example]

### Other workflows

- **FlyDSL rewrite:** ingest and seed a workspace, preflight a dual-path driver, PORT for correctness, OPTIMIZE through forge-loop, then optional apply-back to the framework. Apply-back validates imports and emits a patch; it is not automatically a model-serving benchmark.
- **Fusion:** discover source-supported patterns, author guarded kernel/integration changes, compare unfused/fused behavior/performance and, when configured, run serving checks. The existing vLLM-pass route flips a default, checks that the installed pass is enabled and examines activation rather than inventing a new pass.
- **GEMM tuning:** deterministic routing using framework, precision/quantization, target and observed shape/demand evidence. Registered tuner implementations include `fmoe_ck`, `a8w8`, `a8w8_blockscale`, `a8w8_bpreshuffle`, `a8w8_blockscale_bpreshuffle`, `a4w4_blockscale`, `vllm_moe_triton`, `vllm_dense_tunableop` and `sglang_dense_bf16`. They use external implementations/tuners and dispatch tables. This is not necessarily an LLM campaign. [Rewrite][rewrite] [Fusion][fusion] [Compile-pass claim][compile-pass] [GEMM routing and implementations][gemm]

## 6. Analyses and feedback

### Measurement and inspection tools

| Tool/mechanism | Actual role | Boundary |
| --- | --- | --- |
| Task's Python driver | Authoritative correctness/timing interface over subprocess stdout. | Core loop does not universally time arbitrary code without a driver. |
| PyTorch GPU events and graph replay | Concrete timing mechanisms in shipped drivers and distributed harnesses. | Driver-specific; CPU elapsed subprocess time is not automatically kernel time. |
| `torch.profiler` / `ProfilerActivity.CUDA` | Fusion harness instructions require observed device-kernel names to match the traced eager path and measured launch counts for both arms. | This is a contract for an agent-authored harness, not evidence that a common collector runs it for every forge-loop candidate. `torch.cuda` naming also appears in ROCm PyTorch APIs. |
| `rocprof-compute` | Optional detailed hardware profiling: Top Stats, System Speed-of-Light, optional roofline/counters. | Installed profiler/runtime dependencies and supported targets required. |
| Bundled `rocpc_profile.py` | Finds usable profiler runtime/interpreter; preflights Torch/profiler compatibility; runs profile then analyze; keeps raw workload artifacts. | Can return unavailable/failure; not a guarantee every candidate is profiled. |
| `rocprofv3` | Kernel traces/stats; target-supported PMC collection; distributed per-rank profiling. | Counter selection/availability and kernel isolation matter. |
| `rocprofv3-avail` | Agent guidance for enumerating target counters. | A tool the agent may invoke, not a fixed per-candidate scoring stage. |
| Legacy `rocprof` | Fallback kernel-trace/stats collection in roofline evidence capture. | A fallback, not an equal detailed-analysis backend. |
| `llvm-objdump -d` | Inspect first compiled `.so` found in configured build directory. | Artifact inspection after compilation, not predictive pre-build analysis. |
| `readelf -n` | Register-analysis fallback when disassembly fails. | Parsing can return zero/unknown fields; success alone does not prove useful metadata was found. |
| Register-output parser | VGPR/AGPR/SGPR, LDS, scratch/spills and occupancy fields from text/metadata. | Architecture thresholds are heuristics; not measured occupancy or full static cost modeling. |
| `rocminfo` | GPU/target and marketing identity discovery. | Identity, not a performance metric. |
| `rocm-smi` | Device/partition probes and some tuning/serving preflight checks. | Identity/environment state, not correctness verification. |
| `hipblaslt-bench` | Benchmark/client tool described in hipBLASLt agent expertise. | Agent/library-specific option; not the universal forge-loop benchmark runner. |
| AITER tuning scripts / PyTorch TunableOp | GEMM tuner-specific measurement/configuration machinery. | Operates under the selected external library/version. |
| Roofline analyst | Produces per-case `t_ideal_ms` estimates and derivation. | Estimated potential, not a measured replacement implementation or a checked analytic model. |
| TraceLens | Can supply outer Hyperloom profiling context to the controller. | Not the core KernelForge timing primitive or a profiler automatically run after every edit. |

Build tools should not be counted as measurement tools: assembly uses ROCm `llvm-mc` and `ld.lld`; HIP capture uses `hipcc`; other backends rely on their installed compilers/libraries. Mentions of `nsys` in a command-denial rule do not establish a supported Nsight integration. No built-in `llvm-mca`, Alive2 or generic MLIR translation-validation gate was identified in the inspected core. [Benchmark runner][bench] [Profiler wrapper][rocpc] [Register inspection][registers] [Roofline evidence][ceiling-evidence] [Assembly tools][assembler]

The fusion harness contract separately asks for at least 500 warmups per arm and at least 200 timed iterations, with median microseconds, per-shape SNR/max-absolute error, observed eager kernel names and launch counts. It instructs the author to reject the wrong eager code path and to reduce launches. The executable launch gate rejects equal/increased counts when measured, but permits missing counts with a `launches UNVERIFIED` note. Thus prompt requirements and enforced evidence are not identical. These are not the generic forge-loop's 10/30 defaults. The AITER graph-retiming helper and distributed harness contain executable GPU-event/graph timing, including synchronization; the distributed path combines ranks using the slowest rank. [Fusion harness contract][fusion-harness] [Fusion validation][fusion-validation] [AITER graph timing][graph-time] [Distributed harness][dist-harness]

### Driver protocol and measurements

- Correctness invokes the driver with no extra arguments. Nonzero exit and timeout fail.
- Parsed correctness signals are `SNR: <number> dB`, `allclose: true/false`, and diagnostic `max_diff`. Missing correctness metrics fail. An emitted false `allclose` fails even when SNR exceeds its threshold.
- Normal benchmark invocation appends `--warmup 10 --iters 30 --bench-mode`; `--repeat` is added when requested.
- Timings arrive as `wall_ms:`, `median_ms:` or `mean_ms:`; per-case values use `case_ms: <id> <milliseconds>`. Values/case coverage must be usable for the campaign baseline. Cases can be explicitly marked `unscored`; that is not an implicit permission to omit arbitrary baseline cases.
- The host collects three canonical measurement scores and per-case timing series. It also retains aggregate timing diagnostics, score spread, sample counts and failure output.
- One-case constant sweeps are exploratory: default warmup `3`, iterations `20`, optional `--bench-case`, and `FORGE_SWEEP_` values with consumed-value echoing. Reserved process/toolchain/device/cache variables cannot be swept as ordinary kernel constants. Exploratory sweeps are not final KEEP evidence.
- Counter/profile findings include compute/memory activity, waits, instruction use, traffic, bandwidth and dispatch/time breakdown as supplied by the target/tool. The documentation's wait/MFMA thresholds are heuristics, not universal hardware truths.
- Register inspection is diagnostic in the traced verdict path; the value can be unavailable without automatically invalidating an otherwise measurable candidate. [Driver parser][driver] [Benchmark runner][bench] [Verdict][verdict]

### Analysis and roofline are different facilities

Analysis produces commit-bound source/case/evidence artifacts, a report and lane focuses. Static sessions must not present source reasoning as measured counters. Profiled sessions must retain raw artifacts and isolate cases; pooled multi-case counters are not valid per-case evidence. Refresh/reuse policy considers evidence status, commit and progress. [Analysis agent][analysis] [Analysis bundle][analysis-bundle]

The separate roofline facility records device identity, observed cases/times and traces, then asks an analyst to derive ideal per-case latencies. `performance_ceiling.json` is checked for shape and finite positive values; the reader recomputes its mean but **does not validate the analyst's physical model, peak figures or arithmetic**. Measured versus recalled roofs belong in the published derivation. Optional attainment stopping can therefore stop on a poor estimate. Ceiling values do not decide KEEP. [Ceiling evidence][ceiling-evidence] [Ceiling report contract][ceiling-contract]

Attainment is `t_ideal_ms / t_current_ms`, using the campaign's current per-case median times and its selected arithmetic/geometric aggregation. The implementation excludes missing, unscored or invalid cases and estimates contradicted by an already faster measured kernel; it exposes exclusions and checks full scored-case coverage before acting on the target. These consistency checks do not validate the underlying roofline model. [Attainment implementation][attainment]

## 7. Correctness and performance assessment

### Driver and assembly checks

Generic source backends use the driver's complete suite and configured SNR/allclose behavior. The assembly backend additionally consumes task `config.yaml` with `compile_command`, `correctness_command` and `numerical_validation`. Assembly preparation injects both a deliberate assembler error and no-op execution, requiring the expected failure signals before restoring and checking the real candidate. This tests candidate consumption, not universal semantics. [Driver checks][driver] [Canonical suite][canonical] [Preparation][assembly-prep]

The numerical schema checks fresh invocation identity, exact declared case coverage, finite outputs, repetition counts and source-before/candidate/source-after evidence. `measure_outputs` takes synchronized, independently owned float64 CPU snapshots; oracle and repeated-output errors use a fixed reference L2 norm, with absolute L2 for a zero reference. At least three repetitions are required. Contract bounds include absolute oracle error and source-relative error/stability envelopes. The example chooses exact agreement, but the general schema is configurable. [Numerical evidence][numerical]

This is testing against an oracle and tolerance contract. It does not prove all-input equivalence, memory-safety/refinement of arbitrary assembly, correctness of the oracle, or validity of an unrestricted MLIR rewrite.

### Exact score and acceptance rule

For scored case `i`, a measurement's speedup is `pristine_time[i] / candidate_time[i]`. The campaign combines those ratios with an equal-weight arithmetic mean by default, or geometric mean when selected. The pristine per-case anchor remains fixed; the incumbent best score changes after KEEP.

The gate requires exactly three score measurements. It compares their mean with:

`best_score + max(t_critical * sigma / sqrt(3), best_score * 0.001)`

The implementation uses one-sided 95% Student-t critical values for its supported sigma sample sizes. A near-threshold result whose variance is dominated by a cheap case can trigger additional measurements/rescaled sigma; constants permit batches of three and at most two remeasurement rounds. This is the implemented rule, not a statistical guarantee across an unbounded adaptive search.

Assembly also requires its raw aggregate time to beat the original source and the task's additional numerical suite to pass. Aggregate improvement is not a blanket per-case no-regression guarantee. An arithmetic/geometric score and raw mean can disagree; publication code reconciles whether an improvement badge is supportable. A kernel KEEP does not establish end-to-end serving improvement. [Score definition][scoring] [Runtime score handling][score-runtime] [Verdict][verdict] [Best publication][publication]

### Measurement-surface protection

Protected patterns include harnesses, configuration YAML, reference/test files, benchmark/test/perf/script directories and the canonical driver. Canonical driver bytes are hashed and rechecked. Source files and target-function hints do not generally restrict all edits to those exact files; tracked implementation changes are admitted subject to the real workspace policy. Assembly has the stricter edit surface described above.

Providers with hooks can deny prohibited edits during a session; boundary guards still check the resulting workspace. These are not identical to an operating-system security boundary. Source replacement must invalidate relevant JIT/build caches, and a device hazard can block measurement while session processes or other holders remain active. [Edit policy][edit-policy] [Candidate collection][iteration] [Lane capabilities][lanes] [JIT rebuild][jit] [Device hazard][hazard]

## 8. Evidence and limitations

### Documentation statements that need qualification

| Documentation wording | What the inspected implementation establishes |
| --- | --- |
| Every decision is grounded in hardware counters. | Profiling is optional and can degrade to static/unavailable evidence. KEEP is decided from correctness and timing, not mandatory PMC collection per candidate. |
| Registers predict usage before building. | The traced `check_registers` reads a compiled `.so` through objdump/readelf; the loop calls it after measurement. |
| Every regression is reverted. | Candidates are judged on an aggregate score, with additional assembly constraints. Individual cases can regress while the aggregate improves. |
| Ten backend implementations. | Ten registry entries mainly contribute prompts/knowledge; compiler/library availability is external. The overview table itself omits the assembly row despite saying ten. |
| A universal enforced correctness gate. | Generic source backends and assembly have different gates; driver quality and declared coverage matter. |
| A theoretical ceiling is established. | The analyst's parseable positive ideal latencies are accepted without independent model/arithmetic verification. |
| Exported run information is complete raw evidence. | `export-runs` deliberately does not collect raw logs; it writes an empty raw-log placeholder for the KB ingestion contract. |
| Default/overnight billing is a fixed deployment distinction. | Provider/credential configuration selects actual runtime behavior. A descriptive deployment table should not override the provider contracts and installed authentication route. |

The first two mismatches are visible by comparing the overview/optimization-loop documentation with the verdict, profile-plan and register-inspection code. They should not be copied into our pitch as implementation facts. [Overview documentation][overview] [Loop documentation][loop-doc] [Register code][registers] [CLI source][loop-cli] [Export source][export]

The GPU capture tests include rejection/replay checks but skip without ROCm Torch/AMD hardware. Their presence establishes test intent and code coverage targets, not successful execution in our environment. The minimal vector-add example explicitly does not promise a speedup. No claim of expert-hours saved or benefit from a particular number of agents was validated in this review. [Assembly GPU test][gpu-test] [Example][example]

### Persistence, recovery and artifacts

Core records under `forge_experiments/` include:

```text
campaign_config.json       immutable configuration and digests
run_state.json            current control checkpoint and best anchor
events.jsonl              durable event history
candidates/index.jsonl    candidate index
candidates/iter_NNN/      meta.json, source snapshot, change.diff, validation.txt
handoffs/iter_NNN.json    iteration handoffs
lessons/iter_NNN.md       lessons and measured negatives
insights.md               accumulated insight list
analysis/                 commit-bound analysis bundles and per-case evidence
rounds/iter_NNN/          lane work/results
device_usage.jsonl        device queue wait/hold records
device_hazard.json        persistent contention finding, when present
```

Analysis bundles include request/workflow/events, artifact catalog, source map, case inventory, progress and command records. Records distinguish source facts, profiles, stale evidence and incomplete analysis. Candidate and best-publication artifacts preserve patches, checks, scores and relevant model/profile provenance. Usage accounting includes input/output/cache tokens, provider-reported cost availability and calls; an unavailable price must not become a real zero cost. [Layout][layout] [Analysis bundle][analysis-bundle] [Experiment schema][experiment]

KEEP publication/checkpoint work occurs before the next search session and has interrupted-publication recovery paths. Resume validates campaign fingerprints, hashes, Git HEAD/branch, baseline per-case timings and pending state; it is not a free restart against arbitrary files. Workspace locks, event/state reconciliation and atomic durable writes protect parts of this sequence. Some archive/report writes can degrade and are recorded as persistence errors; do not describe every artifact as unconditionally durable. [Recovery][recovery] [Publication][publication] [Archive][archive]

`export-runs` produces KB ingestion JSON, not a self-contained ZIP containing toolchains, runtime, model credentials, Git history and all profiler data. This review has not established automatic cross-machine continuation; exact environment/path/device rebinding would need its own test. [Export][export]

## 9. Relevance to AscendNPU-IR

The closest implementation reference is assembly capture/rebinding plus forge-loop, not just outer Hyperloom orchestration. Both our prototype and that path retain a caller, substitute a compiled implementation, exercise a protected oracle, measure and retain before/after evidence.

| Candidate reuse/study | Ascend-specific prerequisite |
| --- | --- |
| Negative controls proving the candidate is really built and executed. | Deliberate invalid HIVM/MLIR edit and a runnable wrong-result control that the fixture reliably detects. |
| Fixed task/measurement contract and source identity. | Compiler build, checkpoint, resolved flags, kernel ABI/workspace/shape/layout identity and replay bindings. |
| Strict candidate scope and protected harness. | Protect our actual reference/input/measurement files; support backend-specific invariants. |
| Statistical timing gate and per-case aggregation. | Choose our no-regression/aggregation policy and validate noise/drift behavior on NPU. |
| Evidence-linked prompt, measured negatives and lane scheduling. | Ascend dialect documentation, valid diagnostics, metric availability and device queue integration. |
| Commit-bound analysis with stale-evidence marking. | Map analysis to our MLIR checkpoint and distinguish static estimates from NPU profiles. |
| Crash recovery and result publication. | Demonstrate our archive/checkpoint replay across the intended local/remote environments. |

ROCm code objects, AMD ISA descriptors, ROCm profiler counters, occupancy rules and Triton launcher APIs cannot simply stand in for HIVM/object/Ascend runtime behavior. KernelForge's assembly path operates after much compiler optimization; our selected MLIR checkpoint still has downstream compilation that may erase or change an apparent improvement. Native generic raw-MLIR editing/checking and Ascend support were not identified as registered backends. These are adaptation questions, not conclusions that a port is impossible.

Related: [[questions/Q06 - Metrics for assessing LLVM IR and MLIR improvements]], [[questions/Q08 - Compilation continuation and validation routes]], [[questions/Q09 - Agent prompt construction and information delivery]], [[questions/Q10 - Agent tools and editing constraints]] and [[directions/D06 - Suppressing engineer-rejected optimization candidates]].

## 10. Open questions

1. Can a minimal compiler-output substitution test exercise our own fixture's fresh build, wrong-result detection, graph/stream behavior and original fallback?
2. Which KernelForge contracts can be reused independently of its AMD-specific knowledge and target/runtime assumptions?
3. Which existing code paths truly reduce device evaluations or expert review effort under matched budgets? Source presence alone does not answer this.
4. Would our measurements use per-case no-regression, a weighted objective, arithmetic/geometric mean, or another contract?
5. How should prepared or agent-authored oracles be reviewed, versioned and protected before search begins?
6. Is an LLM-derived ceiling useful enough for stopping, and what deterministic cross-checks would make its limitations acceptable?
7. Which captured-stage edits identify a general missing compiler optimization rather than a particular kernel implementation/tuning choice?
8. What is required to resume one campaign on another host without treating old device measurements or paths as automatically compatible?

## 11. Material for internal discussion

Use three concrete mechanisms before generic multi-agent language: **compiler-generated assembly reconnected to the original launcher**, **negative controls proving candidate consumption**, and **a protected, measured KEEP/REVERT loop with retained experience**.

Show the distinctions that affect architecture: source vs assembly campaigns; the rewrite controller vs a single forge-loop; static Analysis vs hardware profiling; kernel score vs serving gain; parsed analyst estimates vs checked measurements. The diagrams discussed in chat should be qualified by these backend/option boundaries.

Do not claim ten owned compiler integrations, a generic IR validator, mandatory per-candidate PMC collection, guaranteed per-case non-regression, verified ceiling arithmetic, portable self-contained exports, reproduced speedups or established expert-time savings.

## 12. Sources

All repository links below use the same pinned revision. The interface inventory has declaration-level links and the full source-file index. Source material is AMD's MIT-licensed public repository; this note summarizes it and distinguishes our interpretation.

[package]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/pyproject.toml
[cli]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/__init__.py
[cli-doc]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/docs/kernelforge/reference/cli.md
[loop-cli]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py
[campaign]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/campaign/campaign_config.py
[backends]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/constants.py
[backend-base]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/base.py
[arch]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/utils/gpu_arch.py
[dispatch]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/docs/reference/kernel-execution-path.md
[triton-ir]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/local_wiki/resources/languages/triton/skills/optimize/triton_levers/triton_lowering.md
[fly-ir]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/local_wiki/resources/languages/flydsl/API_docs/flydsl-kernel-authoring.md
[fly-asm]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/flydsl.py
[triton-asm]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/triton.py
[hip-asm]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/hip_source.py
[capture]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/capture.py
[assembler]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/compiler.py
[assembly-prep]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/prepare.py
[providers]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/registry.py
[provider-base]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/base.py
[models]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/hyperloom_common/llm/llm_config.py#L182-L186
[agent]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/roles/agent.py
[knowledge]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/local_wiki/index.py
[analysis]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/roles/analysis.py
[analysis-bundle]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/roles/analysis_bundle.py
[lanes]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/bootstrap/lanes.py
[bootstrap]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/bootstrap/run.py
[iteration]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/iteration_phases.py
[verdict]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/attempt_verdict.py
[score-runtime]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/scoring_runtime.py
[bench]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/benchmark/runner.py
[driver]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/correctness/driver.py
[canonical]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/correctness/canonical.py
[numerical]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/correctness/numerical.py
[scoring]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/scoring.py
[rocpc]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/local_wiki/resources/common_methodology/profiling/rocpc_profile.py
[registers]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/profiling/registers.py
[ceiling-evidence]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/roofline_ceiling/evidence.py
[ceiling-contract]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/roofline_ceiling/contract.py
[rewrite]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/flydsl_rewrite/runner.py
[fusion]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/pipeline.py
[compile-pass]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/compile_pass_claim.py
[gemm]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/pipeline.py
[edit-policy]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/config/edit_policy.py
[jit]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/jit_rebuild.py
[hazard]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/device_hazard.py
[layout]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/campaign/experiments_layout.py
[experiment]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/campaign/schema.py
[publication]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/best_publication.py
[recovery]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/resume_recovery.py
[archive]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/campaign/archive.py
[export]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/export/document.py
[overview]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/docs/kernelforge/what-is-kernelforge.md
[loop-doc]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/docs/kernelforge/conceptual/optimization-loop.md
[example]: https://github.com/AMD-AGI/Hyperloom/tree/40b68c4b6f5becd51919855d9e9b283fa07f4602/examples/triton2asm-vector-add
[gpu-test]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/tests/kernel_backends/assembly/test_assembly_triton_gpu.py
[negatives]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/memory/measured_negatives.py
[warmstart]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/memory/kb_warmstart.py
[fusion-harness]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/harness_contract.py
[graph-time]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/aiter_graph_retime.py
[dist-harness]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/preparation/dist_harness.py
[attainment]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/roofline_ceiling/attainment.py
[fusion-validation]: https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/validate.py
