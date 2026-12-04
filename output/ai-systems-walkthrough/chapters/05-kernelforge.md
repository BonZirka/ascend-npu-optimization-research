# KernelForge

KernelForge is the bundled kernel-development subsystem in the reviewed Hyperloom repository. It can run a campaign directly or receive work through Hyperloom's Forge route. Its central object is a Git workspace containing an implementation and a protected measurement driver.

The concrete example below is the shipped `examples/triton2asm-vector-add` at revision `40b68c4b6f5becd51919855d9e9b283fa07f4602`. It demonstrates an execution path; it explicitly does not promise a speedup.

## 1. Start with vector addition and an independent checker

The task is FP32 elementwise addition. An illustrative input makes the contract visible:

```text
x = [1, -2, 0, 4]
y = [3,  5, 0, -1]
required output = [4, 3, 0, 3]
```

An ordinary masked Triton kernel loads valid elements, adds them and stores the result. The driver launches that implementation and checks it against its oracle. The arrays above are constructed explanatory values, not the shipped test dataset.

The campaign includes the workspace, kernel path, driver path, backend, target, task context and budget. The driver is part of the task contract rather than a file the optimizer may quietly weaken.

## 2. Capture one fixed specialization

For assembly editing, the adapter first resolves a fixed Triton specialization. Autotuning or heuristic choices must already be resolved. It captures the full AMDHSA assembly and specialization metadata while retaining the original caller's argument handling, constexprs and stream behavior.

<div class="data-flow artifact-flow" aria-label="Triton source to assembly to object to AMD code object to original launcher"><div><strong>Triton source</strong><span>fixed specialization</span></div><b aria-hidden="true">→</b><div><strong>Full .s</strong><span>instructions + metadata</span></div><b aria-hidden="true">→</b><div><strong>.o</strong><span>llvm-mc</span></div><b aria-hidden="true">→</b><div><strong>.hsaco</strong><span>ld.lld</span></div><b aria-hidden="true">→</b><div><strong>Original launcher</strong><span>bound to candidate</span></div></div>

Triton IR and LLVM IR exist inside the upstream compiler, but this adapter's editable checkpoint is final AMD assembly. Calling it a generic MLIR-editing harness would misidentify the artifact being changed. [Shipped example](https://github.com/AMD-AGI/Hyperloom/tree/40b68c4b6f5becd51919855d9e9b283fa07f4602/examples/triton2asm-vector-add), [Triton adapter](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/triton.py)

## 3. Prove that the edited path is actually consumed

Before trusting a search, the preparation procedure establishes an unchanged assembly roundtrip. It also uses negative controls:

| Preparation action | Expected observation | What it checks |
| --- | --- | --- |
| Rebuild unchanged assembly | Original and rebuilt path satisfy the task checks | The adapter can roundtrip the specialization |
| Inject an assembler error | Build fails | The declared assembly source is consumed |
| Inject wrong/no-op execution | Correctness check fails | The checker can distinguish a bad candidate |
| Restore the real candidate | Checks pass again | Controls did not silently remain in the workspace |

These tests address a dangerous experimental error: editing a file while the launcher still executes a cached original binary. They do not prove all-input correctness. [Preparation source](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/prepare.py)

## 4. Give the coding agent a bounded edit surface

In this assembly campaign, the agent edits the declared `.s`; the launcher, manifest, oracle, specialization and ABI remain fixed. A hypothetical edit could change an instruction sequence or resource use while retaining the contract. This walkthrough does not invent a winning vector-add rewrite.

Providers such as Claude or Codex supply coding sessions. Kernel backends determine the implementation surface and domain guidance. A provider and a backend are separate choices: “Codex” does not tell us whether the agent edits Triton source, HIP or assembly.

The host collects the candidate, checks protected state, forces relevant rebuilds and performs canonical evaluation. Agent-written claims about a timing are not the acceptance measurement. Multiple reasoning lanes may work in separate workspaces; inspected device measurements are serialized through a queue.

## 5. Rebuild and reconnect the result

Reassembly requires target directives, kernel descriptors and metadata. `llvm-mc` produces a fresh `.o`; `ld.lld` links a `.hsaco` code object. The Triton adapter constructs a distinct compiled-kernel object for the caller rather than replacing a shared JIT cache entry in place.

Changing a dtype, constexpr or compilation option changes specialization identity and requires a separate compatible campaign. Otherwise an apparent improvement might compare different programs or launch contracts. [Assembly compiler](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/compiler.py)

## 6. Run the finite validation contract

The vector-add example checks random/unit/near-zero/zero inputs, exact results, input preservation, a nondefault stream and graph replay after inputs change. Its numerical evidence covers eager/graph modes and repeated execution.

If the output accidentally stays `[4, 3, 0, 3]` after inputs change, replaying the old result would fail a meaningful test. That is more informative than seeing a candidate compile successfully. It still tests finite cases, not arbitrary assembly equivalence.

Assembly campaigns use an additional task-suite gate; generic source backends use their driver gate. The actual contract is backend-specific. [Example driver](https://github.com/AMD-AGI/Hyperloom/tree/40b68c4b6f5becd51919855d9e9b283fa07f4602/examples/triton2asm-vector-add), [gate selection](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/scoring.py)

## 7. Let the host decide KEEP or REVERT

For each scored case, a speedup ratio compares pristine time with candidate time. The campaign aggregates ratios and collects three canonical score measurements. The admission margin depends on spread and has a minimum threshold; assembly adds its task and aggregate-time conditions.

An **illustrative** two-case comparison explains why aggregates need care:

| Case | Pristine time | Candidate time | Ratio |
| --- | ---: | ---: | ---: |
| Small | 2 μs | 1 μs | 2.0× |
| Large | 100 μs | 110 μs | 0.909× |

The arithmetic mean of ratios is about 1.455×, even though the large case regresses. A campaign score is therefore not a universal no-regression guarantee. This table is not a KernelForge run or a complete simulation of its acceptance gate.

Accepted candidates become the new incumbent; others are discarded/reverted. The record retains attempts, outcomes and context. [Canonical verdict](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/attempt_verdict.py)

## 8. Separate campaign output from a compiler improvement

The campaign can return a selected implementation/patch, measurements, history and resumable state. Knowledge-base export is not the same as a portable executable archive. If invoked through Hyperloom, the patch still needs surrounding-workload integration and measurement.

This path is especially relevant to our compile–rewrite–rebind idea. However, AMD code objects, ROCm tools and final assembly are not substitutes for Ascend's IR checkpoints and object/runtime contracts. The fact that a binary edit improves one kernel does not automatically identify a general compiler pass.

Further reading: [full audit](../../../research/approaches/KernelForge.md), [interface inventory](../../../research/approaches/KernelForge%20-%20Interface%20inventory.md), [campaign overview](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/docs/kernelforge/what-is-kernelforge.md).
