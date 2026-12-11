# CTRL[60] and CTRL[48] in the PD-1972 agent edit

Investigated 2026-12-12. **Conclusion:** these are supported saturation-control writes that repeat the compiler’s existing configuration. The visible IR supports treating them as redundant state updates, not as enabling a new faster arithmetic mode. A timing contribution remains unmeasured; backend scheduling effects cannot be excluded from source inspection alone.

## What the bits mean

| Bit | Meaning relevant here | Written value |
| --- | --- | --- |
| `CTRL[60]` | Selects the saturation source for the affected conversion instructions: 0 uses instruction-level saturation parameters; 1 uses global control fields. | `false` / 0 |
| `CTRL[48]` | Selects non-saturating (1) versus saturating (0) behavior for its supported floating-point operations/conversions. | `true` / 1 |

The manufacturer’s [SetCtrlSpr documentation](https://www.hiascend.com/doc_center/source/en/CANNCommunityEdition/900/API/ascendcopapi/atlasascendc_api_07_00091.html) gives the general field definitions and type restrictions. The compiler’s [InitEntryKernel implementation](https://github.com/Ascend/AscendNPU-IR/blob/master/bishengir/lib/Dialect/HIVM/Transforms/InitEntryKernel.cpp#L45-L87) makes an important distinction: for certain narrowing conversions it selects per-instruction behavior via bit 60, while other conversion/truncation forms use bit 48 directly. Therefore “bit 48 is always ignored when bit 60 is zero” is not a sufficiently precise summary of the compiler’s contract.

The compiler emits exactly `set_ctrl false at ctrl[60]` followed by `set_ctrl true at ctrl[48]` for register-based device-entry initialization. It restores bit 60 to 1 at the exit. These fields are not a general fast-math switch. The checked register-based cube helpers use separate bits 46/47 for HF32 mode/transpose mode and preserve other CTRL bits when modifying them.

## What the added pair does in this kernel

The [actual s142 AIC diff](../s142.aic.diff) and the [before](../s142.aic.before.mlir)/[after](../s142.aic.after.mlir) show this structure (schematic):

```text
outer loop:
    CTRL[60] = 0       # already present before the agent edit
    CTRL[48] = 1       # already present before the agent edit
    if active tile:
        N-tile loop, eight iterations:
            CTRL[60] = 0   # added by the agent
            CTRL[48] = 1   # added by the agent
            existing DMA / matrix / FIXPIPE work
    CTRL[60] = 1       # existing restoration, after the entire N-tile loop
```

The outer pair dominates every entry into the inner loop. The visible AIC IR has no intervening write to either bit within the N-tile loop; the restoration is outside it. Thus repeating the added pair reasserts the already selected bit values. In register-value terms, `F(x) = (x & ~(1 << 60)) | (1 << 48)` satisfies `F(F(x)) = F(x)`; this algebra says nothing about write latency or scheduling effects. Even in later outer iterations, the existing outer pair executes before the N-tile loop again.

The added operations are legal at this scalar control location and the recorded compile accepted them. At the visible register-value level they are idempotent. That is narrower than a proof of complete device equivalence: the exact vendor helper bitcode and final executable were not available for a post-link side-effect audit. The checked local template source updates other CTRL fields for HF32 while preserving these two; it does not establish a need to reset bits 48/60 on every N-tile iteration.

## They survive to the archived handoff

The archive’s `optchain/final-snapshot.mlir` contains the outer configuration in AIC basic block `^bb2`, the extra pair in `^bb5`, and the restoration in `^bb10`. Constants `%8` and `%9` are 48 and 60 respectively. The extra pair has become:

```mlir
    %78 = "hivm.intr.hivm.GET.CTRL"() : () -> i64
    %79 = "hivm.intr.hivm.SBITSET0"(%78, %9) : (i64, i64) -> i64
    "hivm.intr.hivm.SET.CTRL"(%79) : (i64) -> ()
    %80 = "hivm.intr.hivm.GET.CTRL"() : () -> i64
    %81 = "hivm.intr.hivm.SBITSET1"(%80, %8) : (i64, i64) -> i64
    "hivm.intr.hivm.SET.CTRL"(%81) : (i64) -> ()
```

This is six IR intrinsic calls, not a measured six-cycle cost or a guarantee of six final machine instructions. The bit updates read-modify-write the register, preserving other fields. If retained, they add 16 CTRL writes / 48 such IR calls across the eight inner iterations of an active outer-loop iteration. The final backend may combine or eliminate operations; the archive stores the final candidate IR and its object hash, but not the candidate executable itself.

The inspected AIC handoff contains f32 arithmetic/data paths and no explicit f16/bf16/f8 types. More importantly, the settings were already present in the baseline, so a new saturation-mode change is not supported as an explanation of the reported improvement.

## Could they explain the speedup?

**No demonstrated causal link.** Rewriting an already-set mode does not remove any arithmetic or DMA work. Additional control-register accesses would ordinarily be suspected of overhead. Nevertheless, source-level redundancy does not imply identical generated timing: retaining or removing the writes can perturb backend instruction ordering, register allocation or code layout. No documentation inspected here establishes that a same-value CTRL write acts as a useful fence, flush or performance optimization. Such a hardware story must not be invented to explain the measurement.

The reported 4–5% benefit belongs to the whole edited lineage. There is no per-edit or per-CTRL-pair ablation, so neither attributing that benefit to these writes nor declaring their contribution exactly zero is justified.

## Prepared ablation — not run

- [Recorded candidate handoff](candidate-recorded.handoff.mlir): byte-exact archive entry whose recorded final object hash begins `ffcc7409396ae2d1`.
- [Candidate without the extra pair](candidate-without-extra-ctrl.handoff.mlir): removes only the six intrinsic calls above from the AIC `^bb5` block.
- [Exact ablation diff](remove-extra-ctrl.diff): six deleted lines, no additions; all existing outer configuration and restoration are retained.
- [Provenance and recorded compile recipe](provenance.json): source hashes, archive key, source revision, exact removed operations and the original hivmc command.

The variant is a text-level experimental input, **not compiled, parser-validated or device-validated here**. Its four removed SSA results have no remaining uses in the AIC function. Exported originals were hash-checked through `CheckpointStore`.

To isolate the contribution:

1. Use the same toolchain, link bitcode, target and compiler options to compile the recorded candidate and the pair-removed variant. First reproduce the recorded candidate hash; validate the pair-removed binary on the same captured M=32 specialization before timing.
2. Compare binaries/disassembly. If they are byte-identical, this removal does not change the measured executable. If different, inspect the changed instructions before assigning a hardware mechanism.
3. Measure stock, recorded candidate and pair-removed candidate in repeated interleaved runs with randomized order, the same launch metadata/inputs, an idle device, sufficient warmup and saved per-round timings. Compare the candidate directly with its pair-removed counterpart; a new stock comparison alone would not isolate these writes.
4. An optional stock-plus-only-the-extra-pair case tests whether any timing effect generalizes beyond the edited lineage. It is not required for the initial candidate-versus-ablation comparison.

No device execution or compiler invocation was performed for this investigation.

## Source/version limits

The local compiler checkout inspected is `c84826fdf3a8febd068f0675f0b2c24d5eed99b3` (2026-10-14), not the experiment’s recorded `259b7509be87` build. The relevant initialization is also present in the public source linked above; the archived final IR independently confirms the actual GET/bit-update/SET lowering used by this experiment. [Provenance](provenance.json) records hashes and line ranges of the inspected local files. The source checkout had unrelated edits and was left untouched.
