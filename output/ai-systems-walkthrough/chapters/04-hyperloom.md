# Hyperloom

Hyperloom investigates an inference-serving workload across settings, framework code and kernels. KernelForge can be one selected backend for kernel work. Understanding the outer investigation first explains why a fast kernel alone is not its final result.

This walkthrough uses source snapshot `40b68c4b6f5becd51919855d9e9b283fa07f4602`. The existing review inspects selected runtime contracts and implementation paths; it does not reproduce a serving session.

## 1. Supply an optimization mission

An operator supplies a workload, model, serving framework, hardware, objective, evaluation settings and budget. For a concrete path, imagine a long-context serving workload on AMD hardware. “Improve throughput” is incomplete until request lengths, concurrency, accuracy requirements and baseline are fixed.

```text
Mission → runnable server → baseline workload → evidence

Evidence may point to:
    server configuration,
    framework / memory-management behavior,
    a specific operator or kernel.
```

These are different possible targets. The system should not assume the problem is a kernel rewrite before collecting workload evidence.

## 2. Follow a useful non-kernel finding

The reviewed upstream SGLang PR #45295 concerns models mixing sliding-window and full attention. Its change improves detection and memory handling. The PR attributes discovery to Hyperloom and records human review, writing and testing.

The reported Gemma 3 12B case increases output throughput from 670 to 766 tokens/s with 12,288 input tokens, 2,048 output tokens and concurrency 128 on MI325X. Other cases show smaller or negligible gains. Backend exceptions and correctness tests matter to the patch. This is an example of a framework/memory-capacity improvement, not an IR peephole transformation. [Upstream PR and test conditions](https://github.com/sgl-project/sglang/pull/45295)

Follow the causal question: was memory handling limiting the surrounding workload? Changing an attention kernel instruction would not necessarily address that cause. The actual task is to investigate the stack and integrate an eligible change.

## 3. Understand who authorizes execution

An orchestration model proposes investigation actions; specialists can investigate or author changes. The Python coordinator owns phase transitions, action admission, execution/resource ownership and recorded outcomes. Optional TraceLens evidence can add timing, roofline and communication context.

The reviewed progression is Prelude, optional Enablement, Framework optimization, Kernel optimization, Cycle end and Close. A phase name does not imply a separate LLM for every box. [Pinned runtime contract](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/docs/conceptual/optimization-loop.md)

## 4. Cross the kernel-backend boundary explicitly

![Original Hyperloom documentation route diagram](../assets/hyperloom-route.png)

*Original pinned documentation image. It illustrates the GEAK route, not a universal executable map for every backend.*

The detailed source distinguishes the default GEAK path from the explicit Forge path. GEAK owns its own kernel-phase investigation. Under the Forge route, applicable tuning/profiling/fusion work precedes a handoff to the rewrite controller. The paths are alternatives governed by configuration; GEAK is not another name for KernelForge.

The Forge handoff carries `workload.md`, `serving-context.md`, `trace-evidence.md` and `repositories.json`. The controller can select operator tasks and run child campaigns. Published patches return to integration and workload measurement. [Kernel execution contract](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/docs/reference/kernel-execution-path.md)

## 5. Re-evaluate the surrounding workload

Suppose a child campaign returns a kernel that wins its local driver test. That gives Hyperloom a candidate integration, not the final serving claim. The actual server must consume the patched implementation, preserve applicable accuracy requirements and improve the configured workload objective.

A local kernel can be too infrequent to matter, or integration can change dispatch and memory behavior. Conversely, a framework patch can improve serving without changing the fastest kernel. This is why baseline and final workload context remain part of the output.

## 6. Read the persisted result

The session retains a manifest, state, coordinator database and attempt artifacts. These preserve what was tried and the evidence surrounding acceptance. The documented stopped-session resume requires an explicit operator `--resume-from` decision; persisted state alone does not establish automatic unattended recovery.

For our work, controlled actions, reconstructed evidence and environment-qualified lessons are plausible mechanisms to study. Adopting the entire serving optimizer would introduce a much broader deployment scope.

Further reading: [local Hyperloom review](../../../research/approaches/Hyperloom.md), [session schema](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/docs/reference/session-breakdown.md), [next: the actual KernelForge campaign](#kernelforge).
