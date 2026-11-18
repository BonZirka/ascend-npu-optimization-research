# HIVM-Stage Editing — Implementation Plan

Status: ready for implementation (all toolchain facts below verified empirically and
against source on commit `7c698c403`, PR-4888 build deployed in the A5run wheel).
Owner: to be picked up by a fresh agent session.
Scope: add a second editing stage (`--stage hivm`) to the aof framework, alongside the
existing ttadapter stage. No behavior change for the default stage.

---

## 1. Background

The aof framework (framework/src/aof) demonstrates that an LLM editing agent can locate
and perform optimizations in captured Triton-Ascend IR and run the result on an A5 NPU.
Today there is exactly one editing stage:

```
kernel.ttadapter.mlir  --(captured bishengir-compile command, verbatim)-->  kernel.npubin
```

The agent edits `inputs/kernel.ttadapter.mlir`; the candidate is compiled by replaying
the command captured verbatim at prepare time (input and `-o` swapped). The stock
npubin from the untouched captured command is the baseline; evaluation injects the
candidate into triton's disk cache and runs the fixture twice (stock run establishes
the cache entry, injected run must cache-hit and validate).

This plan adds the HIVM stage:

```
module.hivm.opt.mlir  --(hivmc, derived from captured command)-->  kernel.o (npubin)
```

## 2. Why the HIVM handoff module is the right capture point (verified)

Verified against source (`bishengir/lib/Tools/bishengir-compile/regbase/
BiShengIRCompileMain.cpp`) and empirically on A5run:

1. The regbase driver runs conversion + all HIVM optimization passes (PlanMemory,
   EnableMultiBuffer, GraphSyncSolver, CSE/canonicalize, scf lowering, ...), then
   `addBitcodeAttrsToModule`, then **`handleSaveTemps` dumps `module.hivm.opt.mlir`**
   (regbase/BiShengIRCompileMain.cpp:904-916; the dump path is
   `<save-temps>/module.hivm.opt.mlir`, i.e. under the `bishengir-<random>` dir that
   aof already captures into `dump/<hash>/`).
2. **Immediately after the dump, the driver builds `HIVMCFromBiShengIRConfig` and calls
   `runHIVMCCompileA5(hirCompileMode, hivmcConfig)` in-process** (lines 913-924). The
   production binary is produced by the hivmc A5 pipeline on that exact module object.
3. `runHIVMCCompileA5` (bishengir/lib/Tools/hivmc/A5/HIVMCMainA5.cpp) runs **no HIVM
   optimization**: `ConvertHIVMToLLVM` → `LowerAffine` → `IndexToLLVM` →
   `ArithToLLVM` → `ReconcileUnrealizedCasts` (+ `TritonGlobalKernelArgsToLLVM` when
   triton-compile is enabled) → LLVM translate → external `bisheng` (Process mode) or
   the in-process Native SO.

Consequences, in order of importance:

- **Agent edits flow verbatim into the binary.** Nothing downstream can re-optimize,
  reorder, or undo them. This is a strictly stronger guarantee than the ttadapter
  stage, where the whole HIVM pipeline runs after the edit.
- A standalone `hivmc` CLI run on the dumped module reproduces the production lowering
  byte-for-byte. Empirically verified on A5run (mul-v2): hivmc output and stock
  `mul_kernel.npubin` are byte-identical (20584 bytes, SHA-256 `dc7e930ca71096c1`).
  The byte-identity check therefore doubles as a route-integrity gate (§6.3).
- The dumped module is **scf-free** (lowering to hivm/llvm ops happens before the
  dump). hivmc's A5 pipeline marks `scf.for` illegal — a pre-optimization module
  (e.g. captured via `--mlir-print-ir-after=hivm-plan-memory`) is *rejected* with
  `failed to legalize operation 'scf.for' that was explicitly marked illegal`.
  Only the save-temps handoff state is a viable hivmc input.
- The module carries its own metadata: `hivm.mix_aiv_bitcode` / `hivm.mix_aic_bitcode`
  attrs hold the absolute paths of the meta_op bitcode files, `hacc.target` /
  dlti attrs hold the device spec, `hivm.module_core_type` the lane type. hivmc
  resolves bitcode from these attrs (`getBitcodePathsBySubCoreTarget`), so the
  candidate compile needs **no extra staging files** beyond the module itself.

Module shape (empirical, mul-v2): ops are `hivm.*` (address_space attrs, `hir` scope
ops, `pge`, `vstsx1`, `vldsx1`, `vdups`, `vf_mode`), `llvm.*`, `memref.*`, `arith.*`,
`func.*`; one outlined VF function
(`func.func @<kernel>_fused_0_outlined_vf_0`, attrs `hivm.func_core_type=<AIV>`,
`hivm.vector_function`, `no_inline`). No `scf.*`.

## 3. Environment facts the implementer needs

- **A5run**: ssh alias (user `k84372247`), conda env `A5VK-daily`, CANN 9.3.0 under
  `~/cann93/cann-9.3.0`. Device commands need `bash -ic` (full env). Run everything
  in the home directory — **never under `/tmp`** (another user's `/tmp/inspect.py`
  shadows stdlib `inspect` and breaks python runs).
- Wheel compiler root on A5run:
  `~/.conda/envs/A5VK-daily/lib/python3.11/site-packages/triton/backends/ascend/`.
  `bishengir-compile` and `hivmc` both live in `bishengir/bin/`; `bisheng` lives in
  `~/cann93/cann-9.3.0/bin/` (already on PATH under `bash -ic`). hivmc shells out to
  `bisheng` and errors `Cannot find bisheng under $PATH` without it; prepending the
  bishengir `bin/` dir is also required in non-interactive contexts.
- The model API (csi-provider, GLM-5.3-Flash) is reachable from the dev box only, not
  from A5run. Editing runs on dev; NPU phases run on A5run; transfer via
  `aof pack`/`unpack` (scp fine for <2 MB).
- hivmc has its **own option registry** (`HIVMCMainConfig::registerCLOptions`,
  bishengir/lib/Tools/hivmc/HIVMCConfig.cpp). Unknown flags are a hard CLI error
  (`Unknown command line argument ... Try: 'hivmc --help'`). The bishengir-compile
  option set is NOT a subset.
- Framework code: `framework/src/aof/{cli,roundtrip,agent,checkpoints,checkpoint_archive,triton_archive,archive}.py`.
  Tests: `framework/tests/` (14 green at the time of writing). Current planning docs
  live in `framework/planning/`.

## 4. The hivmc compile command

### 4.1 Verified minimal invocation

For the mul-v2 captured command, this compiled byte-identically to stock:

```
PATH=<wheel>/bishengir/bin:$PATH \
  <wheel>/bishengir/bin/hivmc module.hivm.opt.mlir \
  --target=Ascend950 \
  --enable-triton-kernel-compile=true \
  "--append-bisheng-options=-cce-link-aicore-ll-module <wheel>/lib/libdevice.10.bc" \
  -o kernel.o
```

Flag provenance (each maps to an `HIVMCFromBiShengIRConfig` field,
regbase/BiShengIRCompileMain.cpp:595-657):

| Flag | Config field it reproduces | Why required |
|---|---|---|
| `--target=<captured value>` | `targetBackend(config.getTarget())` | arch derivation (`dav-c220-vec`), bitcode resolution |
| `--enable-triton-kernel-compile=true` | `compileTriton(...)` | adds `-mllvm -replexitval=unusedindvarinloop` to the bisheng invocation (HIVMCMainA5.cpp:321). **Without it bisheng crashes** with `Do not know how to split the result of this operator!` (ccec IndVarSimplify introduces an i65 multiply on triton loops). Also enables `TritonGlobalKernelArgsToLLVM`. |
| `--append-bisheng-options=<captured value verbatim>` | `appendBishengOptions(...)` | links `libdevice.10.bc` and any `-mllvm` opts; **one argv element containing spaces** — keep as a single list element through shlex |

Pass-through when present in the captured command (same flag name in both tools):

| Flag | Note |
|---|---|
| `--link-aicore-bitcode=<path>` | user bitcodes; hivmc's flag is identically named (HIVMCConfig.cpp:638). Map to `setExtraDeviceBCPaths` — same field the in-process route fills. |
| `--enable-sanitizer`, `--enable-debug-info`, `--enable-debug-variables` | affects bisheng args; defaults match for normal runs |

Everything else in the captured command is **dropped**:
- Unknown to hivmc (hard CLI error): `--enable-optimized-metaop`, `--custom-aic-number`,
  `--custom-aiv-number`, `--save-temps=<dir>`, `-o`/input (replaced), and any
  `--mlir-print-*` flags.
- Known-but-no-op for the A5 path (`--enable-auto-multi-buffer`,
  `--enable-auto-bind-sub-block`, `--enable-auto-blockify-loop`, `--disable-ffts`,
  `--enable-hfusion-compile`, `--limit-auto-multi-buffer-of-local-buffer`,
  `--enable-vf-merge-level`): accepted by hivmc's registry but the A5 pipeline runs no
  optimization, so they cannot change the binary. Dropping keeps the command minimal;
  the prepare-time byte-identity gate (§6.3) empirically validates the choice.
- Hardcoded in-process values (`autoVectorizeV2(false)`, `simtOptimizationMode`,
  `enableAutoCVBalance`, `setUseDPX`, ...) all target the HIVM optimization or SIMT
  pipelines that never run on the A5 lowering path — safe to leave at hivmc defaults.

Defaults that silently match the in-process route for our kernel class: `numWarps=4`,
`threadsPerWarp=32`, `enableVFAutoSync=true` (tla-mode absent), `barePtr=true`,
`binRelocation=true`, `inputParamSize` auto-computed from the module.

### 4.2 Construction rule (implement this)

```
hivmc_argv = [dirname(captured_argv0) / "hivmc",
              <inputs/module.hivm.opt.mlir>]
hivmc_argv += [f for f in captured_argv[2:] if f is allowlisted]   # see tables above
hivmc_argv += ["-o", <output>]
```

- The hivmc binary path is derived from the captured command's argv[0]
  (`bishengir-compile` and `hivmc` share `bishengir/bin/`). No new config needed.
- Keep `--append-bisheng-options=...` as ONE argv element (it contains spaces).
  When re-serializing (shlex.join / printing), quote it; when executing, pass the
  list element as-is to subprocess.
- Record the constructed argv list verbatim in the checkpoint as
  `prepare/hivmc-command`. Candidate compile and remote smoke MUST replay the
  recorded command with only the input path and `-o` swapped — same
  "captured command, respectfully patched" principle as the ttadapter stage.
- Execution env: `PATH = <dirname(captured_argv0)>: os.environ["PATH"]`.
  Do not set `BISHENG_BACKEND` (leave Process mode; Native mode was not validated).

## 5. Stage model

- `case.json` gains `stage: "ttadapter" | "hivm"` (default `"ttadapter"`), set at
  prepare. It is the single source of truth: `edit` and `evaluate` read the stage
  from the case and reject incompatible invocations.
- `prepare --stage hivm` performs everything the ttadapter prepare does (baseline
  run, verbatim command capture, ttadapter save, stock npubin, cache snapshot) PLUS
  the HIVM capture (§6). Keeping the ttadapter capture unconditionally is deliberate:
  the ttadapter module stays available for reference/diffing, and prepare can serve
  both stages from one NPU session.
- Existing per-stage artifacts stay untouched: baseline binary is always the stock
  npubin from the captured bishengir-compile command; injection and the two-run
  evaluation are stage-independent.

## 6. Prepare-time additions (`prepare --stage hivm`)

### 6.1 Locate and copy the handoff module

- Glob `<dump-dir>/bishengir-*/module.hivm.opt.mlir` where `<dump-dir>` is the
  per-hash dump dir aof already knows. Require **exactly one** match; on zero or
  multiple, abort with a diagnostic (stale sibling `bishengir-<random>` dirs from an
  earlier invocation of the same hash dir are the known cause of multiplicity —
  surface the candidates and their mtimes; optionally pick newest if a
  `--allow-stale-hivm` escape hatch is wanted, default off).
- Copy to `inputs/module.hivm.opt.mlir` (canonical name, mirroring
  `kernel.ttadapter.mlir`). The baseline module is additionally stored as a
  checkpoint entry `prepare/hivm-module` (content), so pack/unpack and diffing work
  exactly like the ttadapter module.
- Sanity-gate the copy: file must parse as a module with a `hivm.module_core_type`
  attr (cheap string check for `hivm.module_core_type =` is enough) and must NOT
  contain `^scf\.` op lines. Refuse to prepare otherwise — both violations mean the
  save-temps layout changed upstream.

### 6.2 Build and record the hivmc command

Per §4.2; store argv list as `prepare/hivmc-command`. Also store
`prepare/hivmc-log` (stderr, truncated) on any hivmc failure below.

### 6.3 Byte-identity gate

Run the recorded hivmc command (output to a throwaway path) on the **unedited**
module and compare SHA-256 with the stock npubin.

- `ok` → record `prepare/hivmc-identity = ok <stock-sha>` and delete the throwaway.
- mismatch → record the two hashes and **abort prepare** unless the user passed
  `--allow-hivm-mismatch` (then record the mismatch and continue with a loud
  warning in the case). Rationale: without identity, "candidate vs stock" compares
  two different lowering routes, not the edit.
- Identity is deterministic (no timestamps observed in the object); a mismatch
  almost always means flag derivation is wrong for this kernel's option set — the
  recorded log is the debugging artifact.

Failure handling for all of §6: any step failing records `prepare/hivm-capture-failed`
(with reason) and aborts prepare with a non-zero exit. The ttadapter artifacts already
written stay on disk (partial prepare is inspectable), but the case is marked failed
and must not be edited.

## 7. Editing-agent changes (`aof/agent.py`)

- Stage-aware input file: `inputs/module.hivm.opt.mlir` instead of
  `inputs/kernel.ttadapter.mlir`. All transcript/checkpoint mechanics unchanged.
- Starter prompt: add an HIVM-stage variant (same neutral structure, no hints toward
  specific optimizations — this repo's rule). Content requirements:
  - What the file is: post-optimization HIVM IR; the only steps after it are dialect
    lowering to LLVM and `bisheng` codegen; whatever the agent writes is compiled
    verbatim.
  - Module contract (must-preserve list): module attrs (`hacc.target`, dlti
    target-system spec, `hivm.module_core_type`, `hivm.mix_*_bitcode`), function
    signature, `hivm.address_space` memref types, `hivm.vector_function` /
    `no_inline` / `hivm.func_core_type` attrs, `hivm.vf_mode`, `hir` scope ops.
  - Hard rules: no `scf.*` may appear after the edit (illegal in the lowering);
    never change memref shapes/strides (PlanMemory already assigned buffers and
    offsets); never remove or reorder sync ops (barrier/fence pairing).
  - Safe edit classes to name generically (they are descriptions of legality, not
    optimization hints): operations with no users, duplicated computations,
    redundant copies/fills of already-initialized buffers, constants that can fold.
  - Compile feedback meaning: hivmc errors are legalization/link errors; a clean run
    produces `kernel.o`.
- `compile_check` / smoke loop:
  - `--smoke-host A5run` (the supported path; dev has no `bisheng`): rsync the
    edited module to `~/aof-smoke/<name>/`, run the **recorded hivmc-command** with
    input swapped to the staged file and `-o` to a staged path, under
    `PATH=<wheel bin>:$PATH`, remote env `bash -ic`. No other staging needed.
  - `--smoke-compiler local` must refuse for stage=hivm with a clear message
    (no bisheng on dev). Validation: reuse the existing smoke plumbing; the only
    change is which command is executed and which file is rsynced.
  - Compile failures feed back into the same conversation, max 3 rounds (existing).

## 8. Evaluate changes (`aof/roundtrip.py`)

- Candidate compile branch on case stage:
  - `ttadapter` → existing path (captured bishengir-compile command).
  - `hivm` → recorded hivmc-command, input = edited
    `inputs/module.hivm.opt.mlir`, `-o` = candidate npubin path.
- Compile failure → existing `COMPILE_FAIL` checkpoint recording (unchanged).
- Injection, stock run, cache-key establishment, injected run, validation: unchanged.
- `report-candidate.md` gains lines: `stage: hivm`, the recorded hivmc command
  (shlex-joined), and `hivm-identity: ok <sha>` from the case. Report-baseline
  unchanged.

## 9. Pack/unpack (`aof/archive.py`, `checkpoint_archive.py`)

- Manifest must carry: `inputs/module.hivm.opt.mlir` (file, with the existing
  recorded-root binding for the work dir), `prepare/hivmc-command`,
  `prepare/hivmc-identity`, `stage`.
- No new binding classes; the inputs-tree binding already relocates
  `inputs/*`. Add regression coverage: pack → unpack into a moved directory →
  evaluate --candidate-from-agent still works (this is exactly the bug class fixed
  for ttadapter in the relocation work).

## 10. Roundtrip (`aof roundtrip`)

- Gains `--stage` (pass-through to prepare). The no-agent path then exercises the
  whole pipeline without an LLM — use it as the first integration check on A5run
  before any agent session.

## 11. Tests (extend `framework/tests/`)

1. `test_hivmc_command.py`:
   - Filter table: given the real captured mul-v2 argv (embed it as a fixture
     string in the test), the built command equals the expected argv (assert the
     three required flags survive, the drop-list flags are gone, the
     append-bisheng element stays one element).
   - Unknown-flag safety: a captured command containing
     `--custom-aic-number=28` must not leak into the hivmc argv.
2. `test_hivm_prepare.py` (fake compiler, like existing prepare tests):
   - hivm-module copy + entries written; scf-bearing module rejected;
     multi-glob rejected; identity mismatch aborts (and passes through with
     `--allow-hivm-mismatch`).
3. `test_archive_hivm.py`: manifest roundtrip includes the new entries; relocated
   unpack keeps evaluate working.
4. Keep all 14 existing tests green — no behavior change at default stage.

## 12. Worked example (acceptance session)

On A5run (device host), from home:

```bash
bash -ic "PYTHONPATH=~/aof/src python3 -m aof.cli prepare \
    ~/aof/examples/three_op.py --kernel three_op_kernel \
    --work-dir ~/aof-work/hivm-demo --stage hivm"
# expect: prepare checkpoint 1, hivmc-identity ok, hivm-module entry written
```

On dev (API-reachable host):

```bash
rsync -a A5run:~/aof-work/hivm-demo/ ~/aof-work-dev/hivm-demo/
PYTHONPATH=<vault>/framework/src python3 -m aof.cli edit ~/aof-work-dev/hivm-demo \
    --model GLM-5.3-Flash --smoke-host A5run
PYTHONPATH=<vault>/framework/src python3 -m aof.cli pack ~/aof-work-dev/hivm-demo hivm-demo.aof
```

Back on A5run:

```bash
bash -ic "PYTHONPATH=~/aof/src python3 -m aof.cli unpack ~/hivm-demo.aof ~/aof-work/hivm-demo-v2 \
  && PYTHONPATH=~/aof/src python3 -m aof.cli evaluate ~/aof-work/hivm-demo-v2 \
  && PYTHONPATH=~/aof/src python3 -m aof.cli evaluate ~/aof-work/hivm-demo-v2 --candidate-from-agent"
# expect: verdict PASS twice; report-candidate.md shows stage: hivm
```

## 13. Known failure modes (do not rediscover these)

| Symptom | Cause | Fix |
|---|---|---|
| `hivmc: Unknown command line argument '--enable-optimized-metaop=True'` (hard exit) | bishengir-compile flags fed unfiltered | filter per §4.2 |
| `Cannot find bisheng under $PATH` | hivmc shells out to bisheng | prepend `dirname(bishengir-compile)` to PATH |
| `fatal error: error in backend: Do not know how to split the result of this operator!` | missing `--enable-triton-kernel-compile=true` (no `-replexitval=unusedindvarinloop` guard) | keep the flag |
| `failed to legalize operation 'scf.for' that was explicitly marked illegal` | a pre-optimization module was fed to hivmc | only the save-temps handoff state is valid; re-prepare |
| multiple `bishengir-*/module.hivm.opt.mlir` matches | stale dump dirs from a previous compile of the same hash | abort with candidates (§6.1) |
| `undefined symbol alias id 'map'` when extracting printed IR | alias defs (`#map = ...`) printed before `module` were cut off | extraction must keep the alias block (only relevant if §6.1 is ever switched to printed-IR capture — it should not be) |

## 14. Non-goals / follow-ups

- Pre-optimization HIVM capture (right after dialect conversion): would need an
  upstream pipeline split point or `--mlir-print-ir-after` + extending hivmc's
  pipeline with the optimization passes; out of scope. Note bishengir's own
  `--bishengir-print-ir-after` is whitelisted to sync passes only
  (PassManagerOptions.cpp:37 `kAllowedPassList`), and MLIR's
  `--mlir-print-ir-after` is suppressed by triton's `--mlir-print-ir-after-failure`
  on successful compiles — both documented here so a future agent does not re-derive.
- Attempt-level checkpoints and the §2.5 repair-loop budget from
  `hivm-optimization-agent.md` (still open, stage-independent).
- Native (`BISHENG_BACKEND`) mode parity for hivmc; not validated, not needed.
- hivmc on the dev box (requires shipping bisheng); remote smoke is the answer.

## 15. Acceptance checklist

- [ ] `prepare --stage hivm` on a fresh A5run fixture: identity gate `ok`.
- [ ] `roundtrip --stage hivm` (no agent) passes end-to-end on A5run.
- [ ] One agent session (`edit --smoke-host A5run`) produces a compile-verified
      HIVM candidate; checkpoint history shows the attempts.
- [ ] `evaluate` (baseline) and `evaluate --candidate-from-agent` both PASS on
      device; `report-candidate.md` carries stage + hivmc command + identity sha.
- [ ] pack → unpack (relocated dir) → evaluate works.
- [ ] All existing 14 tests + new tests green on dev.
