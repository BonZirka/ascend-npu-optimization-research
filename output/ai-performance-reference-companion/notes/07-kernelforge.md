# KernelForge: one kernel campaign in detail

**Open when the main discussion mentions:** kernel optimization agents, protected drivers, reusable experience, assembly editing or measured KEEP/REVERT decisions.

## Open first

[Pinned campaign overview](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/docs/kernelforge/what-is-kernelforge.md) · [Shipped Triton-to-assembly example](https://github.com/AMD-AGI/Hyperloom/tree/40b68c4b6f5becd51919855d9e9b283fa07f4602/examples/triton2asm-vector-add) · [Full local audit](../../../research/approaches/KernelForge.md) · [Interface inventory](../../../research/approaches/KernelForge%20-%20Interface%20inventory.md)

**Snapshot:** the same Hyperloom commit as the previous entry. KernelForge is bundled in that repository and can also run a campaign directly. It is not a universal IR compiler.

## Example to examine: source, assembly and the original launcher

The shipped example begins with masked FP32 vector addition. Trace the concrete artifacts:

1. Resolve a fixed Triton specialization and capture its full AMDHSA assembly and metadata.
2. Establish an unchanged assembly roundtrip before trusting the editing path.
3. Let the agent edit the declared `.s` file while keeping the launcher, manifest, oracle and specialization frozen.
4. Reassemble through `llvm-mc` to `.o`, link through `ld.lld` to `.hsaco`, then reconnect a distinct compiled kernel to the launcher.
5. Check the candidate through the protected task/driver and measure canonical outcomes before accepting it.

These are the inspected adapter boundaries, not a generic command script. [Sources: example](https://github.com/AMD-AGI/Hyperloom/tree/40b68c4b6f5becd51919855d9e9b283fa07f4602/examples/triton2asm-vector-add), [Triton adapter](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/triton.py) and [assembly rebuild](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/compiler.py).

## Inputs, outputs and control

| Boundary | Concrete role |
| --- | --- |
| Campaign input | Git workspace, kernel, protected driver, backend, task/hardware context and budget. |
| Agent/provider | Coding session using task/domain guidance, source, tools, previous results and optional analysis. Claude/Codex/DeepSeek providers are separate from kernel backends. |
| Backend | Determines the implementation surface: examples include Triton source, HIP, FlyDSL or full assembly. |
| Python host | Collect changes, enforce protected state, rebuild, check, measure, score, commit/revert and persist. |
| Output | Selected implementation/patch, canonical measurements, history and resumable campaign state. Exporting KB JSON is a different artifact from a portable executable archive. |

Multiple reasoning lanes use separate workspaces; the inspected campaign serializes device measurements through its queue. Agent-side benchmark claims do not replace the host's canonical gate. [Source: campaign execution and verdict](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/attempt_verdict.py).

## Example to examine: acceptance is host policy

```python
def runs_task_suite_acceptance(kernel_backend: str) -> bool:
    # Docstring omitted from this excerpt.
    return kernel_backend == "assembly"

def canonical_gate_prompt(kernel_backend: str) -> str:
    if runs_task_suite_acceptance(kernel_backend):
        return _TASK_SUITE_GATE_PROMPT
    return _DRIVER_GATE_PROMPT
```

*Excerpt from [scoring.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/scoring.py), with its long docstrings omitted. The excerpt shows gate selection, not the whole correctness implementation. AMD source, MIT license.*

Generic driver checks and assembly task-suite acceptance differ. The inspected score compares three canonical measurements against the incumbent with a spread-dependent margin; a compiling candidate or one favorable timing is insufficient. Optional profiles and register inspection are supporting evidence, not a mandatory hardware-counter gate for every edit.

## Evidence and limits

The vector-add example demonstrates execution validation, not a promised speedup. It tests a finite numerical/input/stream/graph contract. Neither that driver nor the core campaign proves arbitrary assembly/MLIR equivalence. A kernel KEEP also does not establish a serving improvement.

The source exposes ten backend names, mostly selecting language/domain expertise. That does not imply ten Forge-owned compilers or arbitrary TTIR/TTGIR/LLVM/MLIR rewrite modes. Read the full audit when a particular representation or measurement tool matters.

## Discussion prompts

- What prevents editing the measurement rather than improving the implementation?
- How does the system know the edited binary is actually consumed?
- Which evidence can be reused after a source, specialization or environment change?
- Which ideas transfer to an Ascend investigation without importing the entire AMD stack?

**Next useful comparison:** [CAKE](05-cake.md) supplies its own agent-facing schedule environment. [Fusion toolchains](08-fusion-toolchains.md) show decisions made by existing compilers and libraries.
