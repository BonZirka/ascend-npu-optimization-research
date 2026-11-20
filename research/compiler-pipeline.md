# BiShengHIR compilation pipeline: pass map, dispatch, and reproduction

Host: A5run, env `A5VK-aof` (bishengir-compile inside the wheel, not the CANN install).
Tool: `triton_autodump.py` (from `~/projects/mlir-scripts`, installed into the env's
`triton/__init__.py`; nothing captured unless `TRITON_AUTODUMP` is set).
Probe kernel: `scale_shift`, n=4096, genuine device run (`VALIDATION: PASS`).
Dump dir: `~/triton-compilation-logs/20261119_214528_scale_shift_kernel_BLOCK=1024`
(174 files: 3 stage dumps + per-pass dumps + diffs + `index.tsv` + `cmd.txt`).

## Answers in one paragraph

1. **Dynamic planning: at pipeline-entry level, yes.** `bishengir-compile` contains
   at least two full internal pipelines — a *regbase* pipeline and an
   *hfusion/vector* pipeline — and selects one before running any pass. The
   selection is driven by command-line flags (`--enable-hfusion-compile=true` →
   vector pipeline; without it the driver defaults to regbase). We found **no**
   result-driven pipeline retries or fallbacks: the autodump `attempt` column is
   0 for all 90 dumps and no retry banners appear. Inside the pipeline, passes
   carry sub-plans (memory planner modes, GSS solver versions, vectorizer
   strategy options) but those are deterministic cost-model decisions over the
   IR, not previous-result routing.
2. **Bypass: yes.** The choice is pinned by CLI flags; moreover the driver
   *injects* command-line flags into the pass options (e.g.
   `--custom-aic-number=28 --custom-aiv-number=56` materialize inside
   `hacc-append-device-spec{...}`; the multi-buffer flags land inside
   `hivm-mark-multi-buffer{...}`). Every pass option of the executed pipeline is
   recoverable exactly (see crash-reproducer trick below).
3. **Reproduction: proven at the binary level.** Feeding the autodump's
   `0002_kernel_ttadapter.mlir` plus the captured flag set to the wheel
   `bishengir-compile` reproduces our stock npubin **byte-identically**
   (`61264dbec6abb385…` — the very sha we validated on device). The per-pass
   dumps are therefore a faithful map of the genuine pipeline. Reproducing via
   `bishengir-opt` with the pipeline string is the next step (not yet tested).

## How the evidence was captured

### Per-pass IR dumps (TRITON_AUTODUMP=1)

- Genuine compile, one dump per pass invocation; `index.tsv` gives seq, pass
  name, scope (`stage`/`module`/`nested`), sha1; `cmd.txt` the exact command
  (autodump adds `--mlir-print-ir-after-all --mlir-print-ir-after-change` — the
  genuine command only has `--mlir-print-ir-after-failure`).
- 90 pass dumps: 40 module-scope, 47 nested, 3 stage.

### Crash-reproducer trick (the pipeline ground truth)

`-mlir-pass-pipeline-crash-reproducer=<file>` makes MLIR write the **complete
pipeline string** — every pass, its nesting (`builtin.module(...)` vs
`func.func(...)`), and all pass options — when any pass fails. To trigger a
failure without breaking the real flow, feed an IR that a pass will reject:

- input = late-stage LLVM-dialect dump, minimal flags → driver picks **regbase**
  pipeline, fails at core-count validation → `rep.yaml` (54 KB, regbase string).
- input = mid-stage dump (post-`AutoVectorizeV2`), full genuine flag set →
  driver picks **vector** pipeline, fails in a conversion
  (`failed to legalize unresolved materialization`) → `rep-vector.yaml`
  (20 KB, vector string).

Both YAMLs are in this directory. The vector pipeline is the one that actually
ran on our kernel; its string is ~14.7k chars with ~334 pass entries
(including the many canonicalize/cse rounds).

### Byte-identity A/B (dump mechanism is non-invasive)

Compiled the same `0002_kernel_ttadapter.mlir` twice with the captured flag set —
once without the print flags (genuine), once with
`--mlir-print-ir-after-all --mlir-print-ir-after-change` (dump-augmented):

```
61264dbec6abb385…  a/kernel.o   (no print flags)
61264dbec6abb385…  b/kernel.o   (with print flags)
```

So printing per-pass IR changes nothing — order and arguments extracted from
dumps describe the genuine pipeline. (Also independently re-proves the
reproduction path: a standalone `bishengir-compile` on the dumped ttadapter IR
reproduced the device-validated stock binary.)

## Per-function dump multiplicity — how much of an issue?

Phenomenon: after `OutlineVectorFunction` the module holds 2–3 functions
(`@scale_shift_kernel`, `@scale_shift_kernel_fused_0_outlined_vf_0`,
`@scale_shift_kernel_outlined_vf_0`); a nested (func.func-level) pass prints one
dump *per function instance*, and `--mlir-print-ir-after-change` suppresses
functions it did not touch → a nested pass yields 1..nfuncs adjacent rows
(e.g. `CloneTensorEmpty` at seq 42 = changed vf dump, seq 43 = unchanged kernel
dump). Module-level passes always print one whole-module dump.

**Impact on identifying the correct order: manageable.**

- The `scope` column directly reveals the nesting level of every pass —
  `module` rows are anchors of the module pipeline, `nested` rows belong to
  `func.func(...)` sub-pipelines. This is exactly the structure needed to
  rebuild an `-pass-pipeline="..."` string.
- Adjacent same-pass rows collapse to one pipeline step (one invocation visiting
  N functions in processing order).
- Same-named passes invoked at several pipeline positions (Canonicalizer ×4,
  CSE ×2, CloneTensorEmpty ×4, MarkMultiBuffer ×2, MarkRealCoreType ×2+2,
  DropEquivalentBufferResults ×3+1) are disambiguated by sequence position
  between module anchors.
- Residual risk: a pass that changes *nothing anywhere* can vanish from the
  mode-1 dump entirely (fingerprint noise usually keeps it, but not
  guaranteed). The crash-reproducer string is immune to this — it is the
  ground truth for the full order, including no-op passes.

**Impact on identifying the correct arguments: none.** Printing does not alter
pass behavior (proven by the byte-identity A/B). The genuine flag set lives in
`cmd.txt`; flag→pass plumbing is visible inside the reproducer strings.

## The vector (hfusion) pipeline — key segments

Pipeline entry → early vector dialect (from `rep-vector.yaml`, abridged):

```
builtin.module(
  hacc-append-device-spec{custom-aic-number=28 custom-aiv-number=56 target=Ascend950 ...},
  canonicalize-module,
  func.func(hfusion-uplift-while-to-for{...}, hfusion-legalize-bool{enable-clamp=true}, ...),
  erase-symbol / hfusion-legalize-scalar, convert-arith-to-hfusion,
  convert-math-to-hfusion{enable-fma=true}, symbol-dce, convert-gpu-to-hfusion,
  adapt-triton-kernel{hivmc-version=}, symbol-dce, convert-tensor-to-hfusion,
  func.func(canonicalize-tensor-reshape), cse, canonicalize{...},
  func.func(normalize-tensor-ops{skip-aligned-slice=true}), ...
```

Mid: `hfusion-generalize`, `hfusion-fold-unit-dims`, `hfusion-optimize-scalar-transfers`,
`convert-linalg-to-hfusion`, ..., `hfusion-auto-vectorize-v2{vector-length=256
max-fused-ops=15 enable-multiple-consumer-fusion=true tree-reduce=true ...}`,
`outline-scope{outline-marked-scopes-only=true}`, `convert-hfusion-to-vector`, ...

Late: bufferization (`hivm-clone-tensor-empty`, bufferize...), `hivm-plan-memory{mem-plan-mode=global-work-space-plan simt-vf-dynamic-size=216 ...}`,
`hivm-cross-core-gss{solver-version=v2 ...}` (graph sync solver),
`hivm-mark-real-core-type`, `hivm-split-mix-kernel`, `hivm-bind-sub-block{...}`,
memory re-planning, `lower-memref-ext`, LLVM lowering chain, and
`hfusion-simplify-vf-arg`, `func.func(hivm-clone-tensor-empty, hivm-inline-otf-load-store)` at the tail.

Dump-name ↔ pipeline-name mapping: `AppendTargetDeviceSpec` ↔
`hacc-append-device-spec`, `AdaptTritonKernel` ↔ `adapt-triton-kernel`,
`AutoVectorizeV2` ↔ `hfusion-auto-vectorize-v2`,
`ConvertHIVMToLLVM` ↔ the LLVM conversion chain, etc. (CamelCase tool-side
names vs kebab-case pipeline names.)

## Recipe: reproduce the stock binary standalone (proven)

```bash
BC=$HOME/.conda/envs/A5VK-aof/lib/python3.11/site-packages/triton/backends/ascend/bishengir/bin/bishengir-compile
LD=$HOME/.conda/envs/A5VK-aof/lib/python3.11/site-packages/triton/backends/ascend/lib/libdevice.10.bc
$BC kernel.ttadapter.mlir \
    --target=Ascend950 --enable-auto-multi-buffer=True --enable-auto-bind-sub-block=True \
    --enable-optimized-metaop=True --custom-aic-number=28 --custom-aiv-number=56 \
    --disable-ffts --limit-auto-multi-buffer-of-local-buffer=no-limit \
    --enable-auto-blockify-loop --enable-hfusion-compile=true \
    --enable-triton-kernel-compile=true --enable-vf-merge-level=1 \
    --append-bisheng-options="-cce-link-aicore-ll-module $LD" \
    -o kernel.o
# sha256 == 61264dbec6abb385… == device-validated stock npubin
```

Notes:
- The **wheel** binary must be used; `~/cann93/cann-9.3.0/bin/bishengir-compile`
  is a different build.
- The flags are exactly the ones the Triton-Ascend backend passes for this
  kernel/target (`cmd.txt`); they are target- and option-derived, so a new
  kernel's flag set comes from its own autodump `cmd.txt`.
- The final `.o` is emitted by the driver itself after the IR pipeline; the
  reproducer string ends at the last IR pass — binary emission is a separate
  driver step (the hivmc path our framework already captures and replays).

## Environment note

conda on A5run is currently broken: `~/.bashrc:122` sources
`/data/start_conda.sh` which no longer exists, so `conda activate A5VK-aof`
fails. Use the env's interpreter directly
(`~/.conda/envs/A5VK-aof/bin/python3`) and keep `bash -ic` so the CANN
`set_env.sh` (bashrc line 121) still sets device paths. The autodump tool is
installed in the env; set `TRITON_AUTODUMP=1` per run.

## Artifacts

- `research/rep-vector.yaml` — vector pipeline string (the one that ran).
- `research/rep.yaml` — regbase pipeline string.
- A5run `~/triton-compilation-logs/20261119_214528_scale_shift_kernel_BLOCK=1024/`
  — the full per-pass dump corpus + `index.tsv` + `cmd.txt`.
- A5run `~/pipeline-probe/` — the A/B byte-identity and reproducer experiments.
