# Design brief for the Triton–Ascend HIVM rewrite prototype

**Deliverable.** Build a small Python script that takes one runnable Triton kernel case, asks an LLM to edit its freshly lowered HIVM IR, and produces a side-by-side report for a compiler engineer. A successful demonstration shows a specific piece of redundant work the agent removed or reduced and agreement of the original and candidate outputs on the supplied case. The measured speedup may be zero.

The [editing-agent brief](hivm-optimization-agent.md) specifies how the agent chooses a region and a rewrite when the engineer supplies only the kernel case.

## What goes in and what comes out

The proposed first input is a Python fixture containing one Triton kernel and one reproducible invocation. It supplies the kernel arguments, shapes and dtypes, compile-time constants, grid, fixed launch options, deterministic inputs and a rule for comparing observable outputs. Start with a small kernel that already runs through the installed Triton–Ascend stack. Upstream uses vector addition to demonstrate compilation and dumping, which makes it a useful smoke test. Select the rewrite demonstration after inspecting an actual capture. [Triton–Ascend debugging guide](https://github.com/triton-lang/triton-ascend/blob/main/docs/en/debug_guide/debugging.md)

One run produces a directory containing the case and replay instructions, the two MLIR modules, a unified diff, the submitted prompt and agent response, the two binary artifacts with their launch metadata, and a Markdown report. Record the toolchain versions, target, effective compiler options and input seed once. These files let an engineer run the saved comparison again, including on a compatible NPU host, without asking the model for the same rewrite.

## Where the edit belongs

**HIVM** names the IR dialect. **HIVMC** names the downstream compiler. Capture the whole module immediately after conversion to HIVM and before the first subsequent HIVM optimization. Earlier Triton and HFusion passes may already have transformed the kernel. The standard Triton debug dump exposes adapter IR earlier in the pipeline. Capturing the input handed to HIVMC may be too late. [AscendNPU-IR architecture](https://ascendnpu-ir.readthedocs.io/en/latest/sources/introduction/architecture.html) · [Triton–Ascend compilation stages](https://github.com/triton-lang/triton-ascend/blob/main/docs/en/debug_guide/debugging.md)

**Where to look first.** In the inspected AscendNPU-IR checkout at `c84826fdf`, `bishengir/lib/Tools/bishengir-compile/PassPipeline.cpp` places `buildConvertToHIVMPipeline` immediately before `buildOptimizeHIVMPipeline`. The register-based route has a separate builder in `regbase/PassPipeline.cpp`. Trace the route selected for the actual device. Record the last conversion pass, the next pass, and how to capture and reparse the module at that boundary. A printable dump is only half the integration. Establish that the remaining passes can consume the captured file with the original options and target state.

## Implementation order

| Step | Action | Evidence to keep |
|---|---|---|
| 1. Establish the reference | Run the unmodified fixture through Triton JIT on the NPU. Freeze the specialization and launch configuration. Record which backend and compiler the JIT invoked. | Stock output, tool versions, compiler invocation and target. |
| 2. Round-trip the original | Capture the checkpoint and finish compiling the **unchanged** module from that point. Run the remaining HIVM optimizations and the normal HIVMC code generation, linking and packaging required by this target. Inject the resulting artifact into the original Triton launch. | The binary selected for launch, its metadata, and outputs matching the stock run under the fixture’s comparison rule. Resolve any discrepancy here before involving the LLM. |
| 3. Request one edit | Give the agent a working copy of the full module, the target and relevant dialect definitions. Ask for one optimization, its location, the work it removes, and any assumptions. Preserve the entry symbol, calling convention, observable behavior and case contract. Allow the agent to return “no proposal.” | Immutable original, edited module, exact prompt and response. The script computes the diff. |
| 4. Compare on the NPU | Compile the candidate through the same suffix with the same options. Run each artifact with its own launch metadata, identical inputs and freshly initialized mutable buffers. Check all declared outputs. For a passing pair, warm up and collect repeated, synchronized device timings with compilation outside the timed region. | Actual artifact digest at each JIT handoff, output comparison, timing samples, units and median per variant. |
| 5. Write the report | Show the edit and its consequences together. If compilation or checking fails, keep the diff and the first failing diagnostic or mismatch. If hardware execution is deferred, identify the pending step in the report. | A readable result for this attempt and the command to replay it. |

**Binary injection.** First inspect the installed backend’s binary stage. Upstream registers an `npubin` stage and selects a target-specific compiler path. A process-local override at that stage, or a compiler shim that supplies the selected prebuilt object at the path Triton expects, are both plausible. Use whichever preserves the fixture’s ordinary launcher and all metadata the installed version consumes, including side files if present. Use isolated JIT processes and caches for the two variants. Record which bytes the handoff actually returned so a cache hit cannot silently turn the experiment into a baseline-versus-baseline comparison. The exact hook and object format are integration questions for the target build. [Triton–Ascend backend source](https://github.com/triton-lang/triton-ascend/blob/main/third_party/ascend/backend/compiler.py)

## What the engineer should see

Lead the report with the changed IR lines and a sentence identifying the operation or data movement saved and where it occurred. Ignore SSA renaming, printing changes and formatting when judging the proposal. Follow the diff with three observations:

- **Compilation and launch.** Identify the checkpoint, target, artifacts and status for each side. Link the logs for failures.
- **Behavior.** Give the inputs or seed, outputs checked, comparison rule and observed difference. Passing this check is evidence for the exercised case.
- **Performance.** Give both medians and their spread, or the reason timing is unavailable. If later code is inspected and the two variants converge, record that observation. Equal timings alone leave the cause open.

**Acceptance.** An engineer can replay the unchanged round trip and one agent-authored rewrite, see which binaries ran, inspect a substantive simplification in the diff, and reproduce matching outputs for the case. A rewrite that a later pass already performs satisfies the IR demonstration. A claim that the production compiler missed a profitable optimization requires additional downstream evidence.
