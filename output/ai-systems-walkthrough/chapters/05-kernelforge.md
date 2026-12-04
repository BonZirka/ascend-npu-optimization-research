# KernelForge

KernelForge is the bundled kernel-development subsystem in the reviewed Hyperloom repository. It can run a campaign directly or receive work through Hyperloom's Forge route. Its central object is a Git workspace containing an implementation and a protected measurement driver.

Two examples show different kinds of work. First, the shipped Gluon softmax starting point supports a concrete layout-edit hypothesis. Second, the shipped Triton-to-assembly vector-add path shows binary reconstruction and validation. Sources use revision `40b68c4b6f5becd51919855d9e9b283fa07f4602`. The proposed softmax edit is constructed; it is not presented as a measured agent result.

## 1. Carry the CAKE comparison into this chapter

Both systems can use an agent to search faster GPU implementations. Both need an evaluation harness. The difference is the interface offered to the agent and the relationship to the compiler, rather than one system doing “real optimization” and the other merely running tests.

| Concrete question | CAKE, covered earlier | KernelForge in this chapter |
| --- | --- | --- |
| What does the agent edit? | A CAKE IR schedule exposing resources, roles, pipelines and synchronization | The implementation surface selected for the campaign: here, Gluon source; in the later example, AMD assembly |
| Where does the language come from? | CAKE's own schedule representation and lowering environment | An existing toolchain such as Gluon/Triton, HIP or an assembler |
| How are physical decisions exposed? | CAKE constructs make selected scheduling decisions explicit | Backend-specific source may already expose them; Gluon explicitly describes element ownership |
| What guides an edit? | Compiler verification, localized diagnostics, supported cost/hardware models and execution evidence | Task/backend guidance, existing compiler output, optional analysis/profiling and canonical runtime evidence |
| What controls acceptance? | The task contract and CAKE's evaluation workflow | The protected driver, backend-specific checks and host KEEP/REVERT policy |
| What can change in the compiler? | A separate reviewed maintenance loop can extend CAKE's environment | An ordinary campaign changes implementation code under the existing toolchain; it does not require extending the compiler |

For example, reducing memory wait might lead a CAKE agent to revise pipeline roles or staging. A Forge agent using Gluon could revise element layout and launch choices. Both are physical implementation decisions. This comparison does not imply that Gluon lacks low-level control or that KernelForge lacks analysis. [CAKE §§2–4](https://arxiv.org/abs/2608.12629v1), [KernelForge backend inventory](../../../research/approaches/KernelForge.md)

## 2. Give the agent a real optimization task: Gluon softmax

The pinned repository ships `src/kernelforge/examples/gluon-softmax-forge-loop`. It deliberately starts with a conservative layout and asks the agent to improve the kernel while preserving `softmax(x)` and the protected driver.

The mathematical job normalizes each row:

```text
For row x:
    shifted = x − max(x)
    numerator = exp(shifted)
    output = numerator / sum(numerator)

Constructed four-element illustration:
    x          = [0, 0, ln(2), ln(4)]
    numerator  = [0.25, 0.25, 0.5, 1]
    sum        = 2
    output     = [0.125, 0.125, 0.25, 0.5]
```

The four-element row explains the arithmetic. The actual driver scores `(1024, 256)` and `(4096, 1024)` FP16 matrices, with FP32 internal normalization/reduction. The baseline is already fused: it loads a row, normalizes it and stores the result in one kernel. The optimization we follow is a layout/launch change, not discovering softmax fusion. [Shipped kernel](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/gluon-softmax-forge-loop/softmax_kernel.py), [task instructions](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/gluon-softmax-forge-loop/program.md)

## 3. Inspect the concrete source choices

These are shortened excerpts from the shipped baseline. Imports, argument plumbing and the kernel body are omitted. AMD source, MIT license.

```python
# Baseline defaults in softmax_kernel.py
_NUM_WARPS = 4
_SIZE_PER_THREAD = 1

# Inside the Gluon kernel:
layout: gl.constexpr = gl.BlockedLayout(
    size_per_thread=[SIZE_PER_THREAD],
    threads_per_warp=[64],
    warps_per_cta=[NUM_WARPS],
    order=[0],
)
```

Gluon's layout describes how a row's elements are distributed over registers, lanes and warps. This example targets CDNA, with 64 lanes per wavefront. The code uses the API name `num_warps`; the 64-lane arithmetic here is target-specific.

The host helper starts from four warps and increases the count until the declared layout covers the padded row:

```python
num_warps = _NUM_WARPS
size_per_thread = _SIZE_PER_THREAD
while size_per_thread * _WAVEFRONT * num_warps < block_size:
    num_warps *= 2
block_size = max(block_size, size_per_thread * _WAVEFRONT * num_warps)
```

For a width of 1,024, `block_size = 1024`. With one element per thread, four warps cover only `1 × 64 × 4 = 256` elements. The helper doubles to eight, then sixteen warps. The resulting declared tile is `1 × 64 × 16 = 1024`.

## 4. Propose a specific edit

The following is a **constructed candidate**, not a recovered agent patch or reported successful run. It retains the baseline settings for the narrow scored case and uses four elements per thread for the wide one:

```diff
 num_warps = _NUM_WARPS
-size_per_thread = _SIZE_PER_THREAD
+size_per_thread = 4 if n_cols == 1024 else _SIZE_PER_THREAD
 while size_per_thread * _WAVEFRONT * num_warps < block_size:
     num_warps *= 2
```

The existing loop now stops at four warps for a width of 1,024, since `4 × 64 × 4 = 1024`. The 256-column case retains one element per thread and four warps. Other widths follow the original path. This is a declared shape specialization within the kernel's existing public interface.

<div class="ownership-viz" role="img" aria-label="Illustrative element ownership for a 1024-element row. Before: sixteen 64-lane warps, one element per thread. Candidate: four 64-lane warps, four contiguous elements per thread."><section><h3>Baseline · wide row</h3><p>16 warps × 64 lanes × 1 element</p><dl><dt>Warp 0, lane 0</dt><dd>column 0</dd><dt>Warp 0, lane 1</dt><dd>column 1</dd><dt>Warp 0, lane 2</dt><dd>column 2</dd><dt>Warp 0, lane 63</dt><dd>column 63</dd></dl><p>Warp 1 covers 64–127; …<br>warp 15 covers 960–1023.</p></section><section><h3>Candidate · wide row</h3><p>4 warps × 64 lanes × 4 elements</p><dl><dt>Warp 0, lane 0</dt><dd>columns 0, 1, 2, 3</dd><dt>Warp 0, lane 1</dt><dd>columns 4, 5, 6, 7</dd><dt>Warp 0, lane 2</dt><dd>columns 8, 9, 10, 11</dd><dt>Warp 0, lane 63</dt><dd>columns 252–255</dd></dl><p>Warp 1 covers 256–511; …<br>warp 3 covers 768–1023.</p></section></div>

*The drawing illustrates logical ownership for this blocked layout, not a dump of generated instructions or measured memory transactions.*

This changes work distribution while retaining the row operation, one-program-per-row scheme, masks and FP32 internal computation. It may make wider per-thread accesses possible and change reduction communication/resource use. The baseline can already have coalesced accesses across lanes, so the argument is not simply “uncoalesced becomes coalesced.”

The candidate could also lose: more live values per thread can increase register pressure; fewer participating threads can change available parallelism; the compiler may generate an unfavorable implementation. Inspecting source does not establish a speedup or a particular load instruction. Those are questions for the generated code and measurement.

## 5. Follow the candidate into the host's decision

The agent edits `softmax_kernel.py`; the Gluon/Triton toolchain compiles it. The protected driver imports `softmax(x)`, compares its result with `torch.softmax`, and measures the declared cases through its graph harness. KernelForge then applies its canonical gate rather than accepting the agent's narrative.

| Observation after this edit | What the host can conclude |
| --- | --- |
| The new layout does not compile | Reject this candidate and return the compiler failure as evidence |
| It compiles but fails the declared numerical checks | Reject; a timing improvement cannot compensate for that failure |
| Checks pass but the aggregate improvement is insufficient | Do not KEEP this candidate |
| Checks pass and canonical measurements meet the configured gate | It can become the incumbent for this campaign's task contract |

For the narrow case, launch/other fixed overhead can dominate. A layout change targeted at the wide case need not improve both cases. Changed reduction order can also change rounding, even though the mathematical formula is unchanged. The fixed numerical contract and both scored cases therefore remain relevant. [Shipped driver](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/gluon-softmax-forge-loop/driver.py)

No timing is invented for this candidate. The examples index separately reports a 1.56× wide-case gain, but it does not ship the optimized patch; the inspected description does not establish that the exact edit above produced that number. This walkthrough therefore uses the shipped starting point and a transparent hypothesis, not a fabricated success story. [Pinned examples index](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/README.md)

## 6. Recognize the range of possible work

The Gluon task also points to layout/warp coupling, supported AMD buffer operations and work-per-program changes. Each has its own legality, compiler-version and performance questions. These are instructions for an agent to investigate, not built-in transformations that the framework guarantees will win.

Other declared campaigns broaden the scope: Triton source softmax can tune launch choices; a Triton-to-FlyDSL task first ports for correctness and then optimizes; fusion tasks can author eligible implementation/integration changes. Changing language is not permitted arbitrarily inside the current Gluon task. The task/backend contract determines the allowed surface.

KernelForge's contribution is organizing and checking that search across existing implementation toolchains. CAKE's distinctive contribution is co-designing the schedule representation, compiler feedback and agent environment. Their capabilities overlap: both can expose low-level choices and both still need runtime evidence.

The remaining example goes lower: it follows an existing kernel into assembly and back into its original launcher. That path explains how the framework could test direct instruction edits without inventing a second high-level compiler.


## 7. Start with vector addition and an independent checker

The task is FP32 elementwise addition. An illustrative input makes the contract visible:

```text
x = [1, -2, 0, 4]
y = [3,  5, 0, -1]
required output = [4, 3, 0, 3]
```

An ordinary masked Triton kernel loads valid elements, adds them and stores the result. The driver launches that implementation and checks it against its oracle. The arrays above are constructed explanatory values, not the shipped test dataset.

The campaign includes the workspace, kernel path, driver path, backend, target, task context and budget. The driver is part of the task contract rather than a file the optimizer may quietly weaken.

## 8. Capture one fixed specialization

For assembly editing, the adapter first resolves a fixed Triton specialization. Autotuning or heuristic choices must already be resolved. It captures the full AMDHSA assembly and specialization metadata while retaining the original caller's argument handling, constexprs and stream behavior.

<div class="data-flow artifact-flow" aria-label="Triton source to assembly to object to AMD code object to original launcher"><div><strong>Triton source</strong><span>fixed specialization</span></div><b aria-hidden="true">→</b><div><strong>Full .s</strong><span>instructions + metadata</span></div><b aria-hidden="true">→</b><div><strong>.o</strong><span>llvm-mc</span></div><b aria-hidden="true">→</b><div><strong>.hsaco</strong><span>ld.lld</span></div><b aria-hidden="true">→</b><div><strong>Original launcher</strong><span>bound to candidate</span></div></div>

Triton IR and LLVM IR exist inside the upstream compiler, but this adapter's editable checkpoint is final AMD assembly. Calling it a generic MLIR-editing harness would misidentify the artifact being changed. [Shipped example](https://github.com/AMD-AGI/Hyperloom/tree/40b68c4b6f5becd51919855d9e9b283fa07f4602/examples/triton2asm-vector-add), [Triton adapter](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/triton.py)

## 9. Prove that the edited path is actually consumed

Before trusting a search, the preparation procedure establishes an unchanged assembly roundtrip. It also uses negative controls:

| Preparation action | Expected observation | What it checks |
| --- | --- | --- |
| Rebuild unchanged assembly | Original and rebuilt path satisfy the task checks | The adapter can roundtrip the specialization |
| Inject an assembler error | Build fails | The declared assembly source is consumed |
| Inject wrong/no-op execution | Correctness check fails | The checker can distinguish a bad candidate |
| Restore the real candidate | Checks pass again | Controls did not silently remain in the workspace |

These tests address a dangerous experimental error: editing a file while the launcher still executes a cached original binary. They do not prove all-input correctness. [Preparation source](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/prepare.py)

## 10. Give the coding agent a bounded edit surface

In this assembly campaign, the agent edits the declared `.s`; the launcher, manifest, oracle, specialization and ABI remain fixed. A hypothetical edit could change an instruction sequence or resource use while retaining the contract. This walkthrough does not invent a winning vector-add rewrite.

Providers such as Claude or Codex supply coding sessions. Kernel backends determine the implementation surface and domain guidance. A provider and a backend are separate choices: “Codex” does not tell us whether the agent edits Triton source, HIP or assembly.

The host collects the candidate, checks protected state, forces relevant rebuilds and performs canonical evaluation. Agent-written claims about a timing are not the acceptance measurement. Multiple reasoning lanes may work in separate workspaces; inspected device measurements are serialized through a queue.

## 11. Rebuild and reconnect the result

Reassembly requires target directives, kernel descriptors and metadata. `llvm-mc` produces a fresh `.o`; `ld.lld` links a `.hsaco` code object. The Triton adapter constructs a distinct compiled-kernel object for the caller rather than replacing a shared JIT cache entry in place.

Changing a dtype, constexpr or compilation option changes specialization identity and requires a separate compatible campaign. Otherwise an apparent improvement might compare different programs or launch contracts. [Assembly compiler](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/compiler.py)

## 12. Run the finite validation contract

The vector-add example checks random/unit/near-zero/zero inputs, exact results, input preservation, a nondefault stream and graph replay after inputs change. Its numerical evidence covers eager/graph modes and repeated execution.

If the output accidentally stays `[4, 3, 0, 3]` after inputs change, replaying the old result would fail a meaningful test. That is more informative than seeing a candidate compile successfully. It still tests finite cases, not arbitrary assembly equivalence.

Assembly campaigns use an additional task-suite gate; generic source backends use their driver gate. The actual contract is backend-specific. [Example driver](https://github.com/AMD-AGI/Hyperloom/tree/40b68c4b6f5becd51919855d9e9b283fa07f4602/examples/triton2asm-vector-add), [gate selection](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/scoring.py)

## 13. Let the host decide KEEP or REVERT

For each scored case, a speedup ratio compares pristine time with candidate time. The campaign aggregates ratios and collects three canonical score measurements. The admission margin depends on spread and has a minimum threshold; assembly adds its task and aggregate-time conditions.

An **illustrative** two-case comparison explains why aggregates need care:

| Case | Pristine time | Candidate time | Ratio |
| --- | ---: | ---: | ---: |
| Small | 2 μs | 1 μs | 2.0× |
| Large | 100 μs | 110 μs | 0.909× |

The arithmetic mean of ratios is about 1.455×, even though the large case regresses. A campaign score is therefore not a universal no-regression guarantee. This table is not a KernelForge run or a complete simulation of its acceptance gate.

Accepted candidates become the new incumbent; others are discarded/reverted. The record retains attempts, outcomes and context. [Canonical verdict](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/attempt_verdict.py)

## 14. Separate campaign output from a compiler improvement

The campaign can return a selected implementation/patch, measurements, history and resumable state. Knowledge-base export is not the same as a portable executable archive. If invoked through Hyperloom, the patch still needs surrounding-workload integration and measurement.

This path is especially relevant to our compile–rewrite–rebind idea. However, AMD code objects, ROCm tools and final assembly are not substitutes for Ascend's IR checkpoints and object/runtime contracts. The fact that a binary edit improves one kernel does not automatically identify a general compiler pass.

Further reading: [full audit](../../../research/approaches/KernelForge.md), [interface inventory](../../../research/approaches/KernelForge%20-%20Interface%20inventory.md), [campaign overview](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/docs/kernelforge/what-is-kernelforge.md).
