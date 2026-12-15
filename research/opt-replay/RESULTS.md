# Step-by-step `bishengir-opt` replay — results and feasibility verdict

Goal (user criterion): reproduce the compilation pipeline pass-by-pass with
individual `bishengir-opt` invocations, in the correct order with correct
flags, ending in a **byte-identical kernel** — so the agent can intervene at
any intermediate point.

Tools: `research/opt-replay/` (`parse_pipeline.py`, `build_from_dumps.py`,
`infer_steps.py`, `probe_step.py`, `compare.py`, `replay.sh`) + the genuine
per-pass dump corpus (triton_autodump, scale_shift kernel) as the per-step
oracle.

## What worked

1. **All passes of the real pipeline run standalone.** The genuine sequence
   (75 invocations for the vector/hfusion pipeline, recovered from the
   autodump corpus with invocation-collapsing rules) plus the regbase tail
   (109 passes from the `rep.yaml` reproducer string) all execute as
   individual `bishengir-opt -pass-pipeline=builtin.module(...)` runs —
   185 invocations, none fail after one fix (see below).
2. **~25% of the steps reproduce the genuine per-pass dumps byte-exactly**
   (modulo SSA/loc renumbering), including every pre-outline step and most
   of the vectorization segment. Several more differ only by constant
   definition *ordering* (semantically identical IR).
3. **Flags are inferable per-step against the dump oracle.** Trying bare +
   every option variant seen in the reproducer strings, the correct flags
   win. Discovered by inference: `hfusion-flatten-ops` needs
   `flatten-mode=tidy register-based=true skip-scope=true
   use-preorder-walk-traversal=true`; `hacc-append-device-spec` takes the
   core counts; `inline` runs with `inlining-threshold=4294967295`; the
   canonicalize family runs `enable-extended-patterns=true` (hfusion
   region) vs `disable-patterns=ReinterpretCastConstantArgumentFolder` (hivm
   region). The full per-step table is in `flags-from-log.tsv`.
4. **One driver-context gap was closed by inserting a pass.** The genuine
   `outline-vector-function` (running inside the driver) produces outlined
   functions carrying `hivm.func_core_type = <AIV>`; our standalone outline
   produced `hivm.vector_function, no_inline` instead, which later made
   `auto-blockify-parallel-loop` fail with `Physical block num cannot be
   inferred`. Inserting `hivm-infer-func-core-type` right after outlining
   restored the attribute and unblocked the rest of the pipeline
   (`steps4.tsv` encodes the insertion).

## What does not work yet

The end-to-end criterion is **not met**: after the full 185-step chain the
final IR differs from the golden `module.hivm.opt.mlir` (2.7% line-equality)
and `hivmc` rejects it (`Failed to compile BiShengLIR for device`).

Diff-score profile over the chain (from `infer10.log`/`infer11.log`):
scores of 0 through the whole vectorization segment; then a handful of small
real divergences; from the `hivm-bind-workspace-arg` region the background
divergence grows (~15-30 lines); the LLVM/regbase tail diverges massively
(score 500+). Two hard seeds dominate:

- **`hfusion-pre-vectorization-fusion` (diff-score 13)**: the genuine
  invocation produces extra index arithmetic (`arith.muli` by 1024 +
  `index_cast`) inside the fused function that no option candidate we tried
  reproduces. The pass reads driver-internal state beyond its declared
  options (`enable-triton-compile`, `enable-vf-stack-limit`,
  `max-fused-elementwise-ops` all tried, incl. combinations).
- **`hivm-bind-workspace-arg` / memory-planning region**: genuine state
  carries workspace-arg structures our chain lacks; the driver seeds them
  outside the visible pass sequence.

Root causes (caveats for anyone repeating this):

1. **The driver injects context that is not in the pass option list.**
   Passes read globals the CLI driver sets (core counts, kernel-compile
   mode, workspace layout). Running the same pass under `bishengir-opt`
   starts from defaults. Some of it is repairable (the func-core-type
   insertion), some is not yet mapped.
2. **The dump order is an approximation of the true sequence.**
   `--mlir-print-ir-after-change` hides no-change passes, and the
   fingerprint noise prints text-identical IR; both blur the exact
   invocation list. Missing-but-real no-ops are harmless, but any hidden
   *stateful* pass would shift us.
3. **The reproducer strings describe pipelines assembled for *other*
   inputs** (dynamic per-input assembly): they provide option *variants*
   but not the genuine per-invocation choices.
4. Cosmetic-but-score-breaking printing artifacts: hoisted alias
   definitions vs inline `affine_map` text (solved by inlining in the
   comparator), constant definition order, `%name_N` dedup suffixes.

## Verdict

- **Mechanically feasible**: every pass runs standalone, in the recovered
  order, with inferable flags; a quarter of the pipeline is already
  bit-faithful and the first real blocker was surgically fixable.
- **Byte-identical kernel: not yet.** The remaining gap concentrates in a
  small number of driver-context-dependent passes. The most promising
  closures: (a) read the driver binary's pipeline-assembly code to
  enumerate its global seeding (strings/objdump around the pass-registry
  init), (b) run the genuine compile under a debugger tracing
  `PassManager::add`/`pass.options` to dump each invocation's options, or
  (c) extend triton_autodump to also record pass options (MLIR prints them
  in the `IR Dump After <name>{...}` banner when the pass has options —
  verify banner content).

## Follow-up: approach (c) — recording pass options (2026-11-20)

Verified and partially implemented in `~/projects/mlir-scripts` (commit
`13d1bbe`):

1. **Banner premise is false**: in this MLIR build the dump banners print
   only `IR Dump After <PassName> (<pass-arg>)` — never options. There is
   nothing for triton_autodump to parse from banners.
2. **Flags cannot explain the pre-vectorization-fusion divergence**: an
   exhaustive option matrix for the pass
   (`enable-triton-compile` × `enable-vf-stack-limit` ×
   `max-fused-elementwise-ops` ∈ {-1,1,2,3,4,6,8,10,12,15,16,20,24,32,48,64,128})
   yields a constant diff-score of 13 — the genuine run's extra
   `arith.muli`/`index_cast` is produced by driver-injected global state,
   not by any declared option. `gdb`/`lldb` are not available on A5run, so
   memory forensics of the pass object is currently closed.
3. **Implemented: reproducer capture on failure.** triton_autodump now arms
   `--mlir-pass-pipeline-crash-reproducer` on every intercepted
   bishengir-compile invocation. On a compile failure the dump directory
   gains `reproducer.N.yaml` — the **exact pass pipeline active at the
   failure with all pass options** — which is the ground truth for
   replaying that pipeline via `bishengir-opt`. Verified both paths:
   success keeps the kernel byte-identical (`61264dbe...` unchanged) and
   writes nothing; an induced failure (`--custom-aic-number=0`) captured a
   17 KB reproducer with the option-bearing pipeline string.

Consequence for the step-by-step goal: any *real* failing compile the
framework encounters in future experiments will now leave a
forensically-exact pipeline behind. The remaining gap (driver globals read
by option-insensitive passes) requires either a debugger on A5run or
reversing the driver's assembly code.

## Follow-up 2: always-available pipeline, no crash needed (2026-11-20)

Solved with `--mlir-pass-statistics --mlir-pass-statistics-display=pipeline`:

- the driver prints the **exact executed pipeline for every pass manager it
  runs** — order, nesting (`'func.func' Pipeline` markers), and all no-op
  passes — with **no failure required**; verified byte-neutral (kernel.o
  sha unchanged, `61264dbe...`).
- the driver runs **four pass managers back to back** (413 pass invocations
  for scale_shift: 232 + 133 + 41 + 7). This also resolves the old
  mystery: the crash-reproducer string (232 passes) is pass manager 1's
  assembly — the dump order we replayed was a mix of changed passes from
  all four.
- triton_autodump (mlir-scripts `48e5b13`) now emits `pipeline.N.txt` in
  every dump dir: one ready-to-run `bishengir-opt` invocation per pass with
  correct `builtin.module(...)`/`func.func(...)` nesting, sectioned per
  pass manager, options from `KNOWN_OPTIONS` where established, and TODO
  notes where the arg name is unverified or the pass is compile-driver-only.
  A copy for scale_shift is in this directory.
- `reproducer.N.yaml` still lands on any real failure (exact options).

Remaining caveats for a byte-identical step-by-step replay: some passes in
PMs 2-4 (regbase/lowering) may be compile-driver-only (absent from
`bishengir-opt`'s registry — flagged TODO), and option-insensitive
driver-global state (pre-vectorization-fusion) still applies. PM1 + the
known options are replayable today; the boundary IR states between PMs are
in the dump corpus for verification.

## Artifacts
- `research/opt-replay/` — all scripts, step tables (`steps.tsv` from the
  reproducer string, `steps3.tsv` from the dump corpus (75), `steps4.tsv`
  (+func-core-type insertion, 76), `steps5.tsv` (+regbase tail, 185)),
  logs (`infer10.log`, `infer11.log`), flags (`flags-from-log.tsv`),
  `golden.mlir`, `final.mlir` (our chain end).
- A5run `~/opt-replay/` — the same, plus `run7`..`run11` step dirs.
- Baseline facts: wheel `bishengir-compile` on the dumped ttadapter IR with
  the captured flags reproduces the stock kernel byte-identically
  (`61264dbe...`) — the monolithic path is proven; only the step-by-step
  decomposition is open.

## Follow-up 3: full 4-PM replay and CANN emission — final verdict (2026-11-20)

Ran the complete 412-step chain (all four pass managers, order from the
statistics reports, PM1 options positionally aligned with the PM1
crash-reproducer string):

- 388/412 steps run in `bishengir-opt`; 24 skip. Skips decompose into
  (a) passes that genuinely do not exist in `bishengir-opt`
  (`hivm-outline-alloc-in-vf`, `hivm-outline-copy-in-vf` — compile-driver
  only), and (b) passes that exist but fail on our diverged state
  (`hfusion-vectorize-ops` "Exceeds vector capacity",
  `hivm-cross-core-gss`, `tensor-copy-insertion`, `hivm-infer-mem-scope`,
  `hivm-pre-mark-stride-align`, `fold-alloc-reshape`, ...).
- The chain end (213 lines vs golden 184) is rejected by the CANN
  compiler's regbase pipeline ("incompatible types of arguments program id
  or program num") — the skipped structural passes change the launch
  signature the regbase pipeline expects.

**Byte-identical object via pure step-by-step `bishengir-opt`: NOT
achievable for this toolchain.** Three independent blockers: (1) a handful
of compile-driver-only passes, (2) driver-global state read by
option-insensitive passes, (3) per-input dynamic assembly inside PM1 (the
PM1 reproducer string is exact for *its* input, not for ours).

What remains fully proven: the monolithic driver reproduces the stock
object byte-identically from the ttadapter input (`61264dbe...`), and —
the practical path for agent intervention — the driver can *continue*
from any intermediate state: feed it a boundary IR (from the autodump
corpus or --save-temps), it re-assembles the remaining pipeline for that
input and emits the object. Intervention recipe: dump boundary IR ->
agent edits -> driver continues -> byte-compare against the stock object.
The per-pass dumps + `pipeline.N.txt` + `reproducer.N.yaml` (on failure)
give complete visibility for choosing intervention points.

Artifacts: `infer17.log`, `run17/final.mlir`, `steps6.tsv` (the 412-step
table), A5run `~/opt-replay/run12..run17`.

## Follow-up 4: the driver's built-in injection hooks (2026-11-20)

`bishengir-compile --help-hidden` exposes intervention primitives we had
missed:

- `--inject-ir-after=<pass_id>@<file>` / `--inject-ir-before=...` — **dead
  options in this build**: the config never receives them (`--debug-only=inject-ir`
  shows `filePath = ` empty); silently ignored.
- `--inject-ir-from-file=<file>` — **wired**: an InjectIR pass (created via
  `bishengir::createInjectIRPass(StringRef)`, instrumentation
  `InjectIRInstrumentation::runAfterPass`, a string-keyed pass-id map) loads
  the file and replaces matching functions. Debug channel: `--debug-only=inject-ir`.
- `--only-run-hivm-pipeline` exists as well (untested).

Empirics of `--inject-ir-from-file`:
- it fires EARLY (before PM1's first pass dump) despite the file-replace
  semantics suggesting a late stage; the replacement is verified at the
  "BiShengSIMD pipeline" boundary;
- identity injection with the input IR fails verification
  (`argument attribute array ... got 9, but expected 12`) — the replace
  loses/mismatches per-arg attribute arrays relative to the pipeline's
  expectations;
- injecting the post-PM1 module dump (12-arg kernel shape) fails the same way;
- injecting the golden (post-everything) IR aborts on dialect loading
  (`hivm_regbaseintrins` inside a multi-threaded context);
- `--mlir-disable-threading` exists as a string but is not a registered
  option.

**Conclusion**: the hooks exist but the from-file replace is not usable as-is
(attribute-array mismatch at the SIMD-pipeline boundary). The two paths to
"make it work", both now precisely scoped:

1. **Patch `bishengir-opt` registration** (small): the OutlineAllocInVF /
   OutlineCopyInVF pass classes are fully linked (symbols
   `_GLOBAL__sub_I_OutlineAllocInVF.cpp`, `runOnOperation` present) but never
   `registerPass`-ed; their registration call exists in a
   register-*Passes function the opt main never invokes. Patching opt's main
   to call it removes the last *unregistered-pass* blocker. The remaining
   step-by-step blockers after that are driver-global state (vector capacity,
   gss) — patchable the same way once identified.
2. **Patch the driver's InjectIR** (better): fix the attribute-array handling
   in the replace (or move the file parse to startup, single-threaded) — then
   `--inject-ir-from-file` becomes the agent's intervention primitive with
   the genuine pipeline (including all compile-only passes) running around
   it, byte-identity guaranteed by driver determinism (proven repeatedly).

## Follow-up 5: the hivmc entry window (2026-11-20)

hivmc (run under the CANN env — `bash -ic`; without it the BiShengLIR
emission fails with a misleading "Failed to compile" on ANY input) accepts
a defined window of the genuine pipeline and emits the byte-identical
stock object (61264dbe...) from each:

| dump | pass | hivmc |
|---|---|---|
| 0082-0085 | hoist-vstas .. scf-to-cf .. lower-affine | FAILED (pre-LLVM-conversion state) |
| **0086** | **convert-hivm-to-llvm** | **61264dbe** |
| **0087** | **lower-affine** | **61264dbe** |
| **0088** | **reconcile-unrealized-casts** | **61264dbe** |
| 0089 | triton-globalkernelargs-to-llvm | FAILED (args already converted) |

So the hivmc entry window = the state after `convert-hivm-to-llvm` (step
405 of 412) through `reconcile-unrealized-casts` (step 409), excluding the
final `triton-globalkernelargs-to-llvm` (step 410). Everything before step
405 is the agent's free modification zone; the driver's own save-temps
`module.hivm.opt.mlir` (the golden) is the framework-proven hivmc input.

Our replayed chain end (run17, post-412 = the 0089-shaped state) is
rejected by hivmc — it must be stopped at the window and, to be
byte-identical, the chain must reach that window without divergence
(the current PM2+ drift/skips prevent that).

## Follow-up 6: the 72-call dump-chain replay (2026-11-20)

User proposal: run bishengir-opt ONLY for the invocations that changed
something (~87 dumps = 72 collapsed invocations), each validated against
the genuine dump that follows it. Implemented as `replay_dumps.py`
(vault research/opt-replay/):

- Collapse rules: module dumps = one invocation; nested dumps = per run of
  distinct function symbols; repeated symbol+sha = fingerprint noise.
- Two modes: `--advance genuine` (per-invocation reproducibility matrix,
  failures = tooling, no compounding) and `--advance ours` (the real chain).
- State reconstruction: module dumps reset the state; nested fragments are
  spliced by symbol (indentation-based block detection — brace counting
  fails on MLIR's `} {attr}` closers; stats-report text appended to dumps
  must be truncated at `===---`).
- Canonical comparison gotcha: genuine fragments print multi-use aliases
  inline and unindented; our module-level print hoists them to `#map`/
  `#loc` defs. Comparisons must inline the module header's alias defs or
  every fragment compare spuriously mismatches (this flipped 16 false
  no-matches, incl. hfusion-pre-vectorization-fusion).

Clean-reproduction check (user challenge): corpus deleted, regenerated
(TRITON_AUTODUMP=1 scale_shift.py, 20261120_233614); hivmc on fresh
0086/0087/0088 -> 61264dbe...; pipeline.0.txt byte-identical modulo temp
paths; fresh matrix reproduces 51/21/0 exactly, then 67/5/0 after the
alias fix. No contamination.

Per-invocation matrix (run23-genuine): 67/72 MATCH, 5 no-match, 0 failed:
- inv 014 canonicalize (score 3): SOLVED - dumps 0019-0021 are the
  internal canonicalize of `inline{default-pipeline=canonicalize
  inlining-threshold=4294967295 max-iterations=4}` (inline inlines the
  3-arg wrapper into the caller; banner cannot distinguish internal from
  standalone canonicalize). inline{...}+canonicalize -> score 0.
- inv 068 convert-hivm-to-llvm (score 476): SOLVED to score 1 -
  `use-bare-ptr-memref-call-conv=true` (func-level pass; the genuine
  dump's `!llvm.ptr<6>` args). Remaining 1 line deferred.
- inv 020 convert-to-hivm-op (4), inv 023 hivm-insert-load-store-for-mix-cv
  (5), inv 039 bufferize-module-op (16): deferred (small attr/layout/
  constant-order differences).

A/B compile of the hivmc-entry snapshots: genuine snapshot ->
61264dbec6abb385 (stock); ours-chain snapshot -> core dump (hivmc aborts
without diagnostics; 445-line IR diff). Ours chain: 25/46/1, first
divergence = inv 014 (now solved), then inv 026 auto-blockify crashes on
the drifted state.

Environment hygiene: /tmp on A5run is shared across users - never use
generic /tmp file names; `bash -ic` can pull other users' conda envs -
use explicit ~/.conda/envs/A5VK-aof paths.

## Follow-up 7: optchain integrated into the aof framework (2026-11-20)

The dump-chain replay is now a framework subsystem (`framework/src/aof/
optchain.py`, CLI family `aof optchain-{capture,status,validate,edit,
accept}`), tested with a synthetic pipeline fake (39 tests green) and
smoked end-to-end on the real scale_shift kernel on A5run.

Capture: re-runs the captured bishengir-compile command with the IR-print
+ statistics flags added (byte-neutral; NOTE --mlir-print-ir-after-failure
must be stripped first — it suppresses the after-all instrumentation),
splits the combined output into per-pass dumps, collapses into invocations
(module dumps may begin with alias definitions — scope must be detected
from the first top-level op line, not the first line), and replays every
invocation with bishengir-opt.  The driver's per-pass option table is
recovered automatically by inducing a compiler failure (aic=0) with a
crash-reproducer flag and parsing the pipeline string; the induced values
(custom-aic-number=0) are reconciled against the captured command, and
per-arg option VARIANTS are assigned by occurrence order (the driver runs
the same pass with different options at different positions).  The driver's
invisible passes (no dumps of their own — hivm-infer-func-core-type) are
inserted by rule (INSERT_BEFORE); without the insertion auto-blockify fails
with "Physical block num cannot be inferred".

Real-kernel result: 72 pass checkpoints (71 dump-bearing + 1 inserted),
65 canonically faithful, hivmc entry at step 71 (reconcile-unrealized-
casts).  Validation = self-advancing continuation from the checkpoint
state + hivmc on the snapshot vs the stock npubin: step 71 -> identity
(61264dbec6abb385); step 0 -> invalid (the 6 remaining option/context
gaps compound: pre-vec-fusion 13 (driver globals), canonicalize 3,
insert-load-store-for-mix-cv 5, bind-workspace-arg 26, bufferize-module-op
16, convert-hivm-to-llvm 1).  Each checkpoint can be accepted as-is,
flagged for agent review, or replaced by an agent edit (optchain-edit
installs and re-validates); the genuine state is always preserved
(step-NNN.genuine.mlir).

## Follow-up 8: agent-at-a-pass-boundary scenario (2026-11-20)

Two chain-wide fixes first, both required for any mid-chain continuation to
finish:

1. The score-1 residual of convert-hivm-to-llvm was exactly the five
   hivm.*_bitcode module attributes (meta_op/host link bitcode paths).
   No standalone pass materializes them (full pass sweep: none) — they come
   from driver configuration.  optchain now harvests the genuine final
   module-attributes line at capture time (chain["module_attrs"]) and
   completes the snapshot header with it before the finishing compile
   (ensure_module_attrs).  After the fix: step 41 and step 71 both validate
   identity (61264dbe...).
2. agent.py gained the "optchain" stage: OPTCHAIN_STARTER_PROMPT (mid-
   pipeline semantics: scf/memref/linalg/arith edits legal, lowering forms
   owned by later passes) + capture point text.

Scenario run (user request: optimize after a single pass, agent run once):
- checkpoint = step 40 (bufferize-module-op), state = genuine post-bufferize
  IR (oracle-advanced, 6.5 KB);
- agent session (GLM-5.3-Flash, 12-turn budget, no compile feedback on the
  dev box) found provably dead work: an unused 64B-aligned memref.alloc
  (no SSA uses), a bufferization-residue memref.copy whose source and
  destination were identical subviews of the same base, and a scf.for
  iter_arg initialized from and yielded back the same value; removed all
  three with recorded validity facts;
- installed via `aof optchain-edit --step 40` and validated by finishing
  the compilation: continuation replayed steps 41-72 from the edited state
  and hivmc produced an object BYTE-IDENTICAL to stock (61264dbe...) —
  verdict "identity", which at binary level proves the removed operations
  were genuinely dead: the remaining pipeline had already eliminated them.

## Follow-up 9: agent at seven pass boundaries (2026-11-20)

The optchain prompt is now phase-generic (early tensor/linalg states vs
bufferized vs lowering form).  One agent session (GLM-5.3-Flash, 10-turn
budget, no compile feedback) per boundary, then install + validate by
finishing the compilation:

| step | pass boundary | agent edit | verdict |
|---|---|---|---|
| 8 | vf-fusion | fuse the 4-op elementwise chain into one linalg.generic | divergent c8f18236… |
| 10 | auto-vectorize | dead transfer_reads + dead consts + CSE broadcasts | divergent c8f18236… (same object as step 8!) |
| 12 | outline-vector-function | hoist invariants (edit dropped a transfer_read operand) | invalid — parse error at step 13, rejected by the safety net |
| 29 | mark-multi-buffer | remove the conditional fill + guard + helper | divergent 5ac76d9a… |
| 40 | bufferize-module-op (Follow-up 8) | dead alloc + self-copy + identity iter_arg | identity |
| 49 | graph-sync-solver | fill removal incl. its set/wait flag pair | divergent 98a85698… |
| 55 | convert-vector-to-hivmave | LICM pge predicate + dead const | identity |
| 71 | hivmc entry | LICM pge.b32 mask (5 uses) | identity |

Findings:
- The mechanism works end-to-end at every phase: 7/7 proposals, 6
  validated to objects, the one broken edit caught by the next pass's
  parse error before reaching any binary.
- Convergent hashes: the fusion edit (8) and the dead-code edit (10)
  produce the SAME object c8f18236… — the pipeline's own cleaned-up form;
  the stock binary 61264dbe… keeps that dead work in.
- The fill-removal edits (29, 49) change the binary — the "dead" claim
  does not hold at the object level (or restructures codegen); these are
  exactly the candidates the verbatim-only device policy gates.
- The LICM edits (55, 71) are object-identical: codegen already hoists
  these predicates; zero effect, zero risk.
- Sessions: 4-7 turns, 340-690 s wall each.

## Follow-up 10: SEQUENTIAL agent editing with per-edit verification (2026-11-20)

Design change per user direction: the agent edits the pipeline SEQUENTIALLY
(each boundary sees the accumulated verified lineage), and the acceptance
criterion at EVERY stage is the edit finishing the whole compilation
(remaining passes + hivmc object vs stock). Failures are fed back to the
agent (compile rounds); only verified edits enter the lineage; rejected
boundaries still advance the lineage (unedited). Nothing is ever executed
on the device — compile + sha comparison only.

Boundaries (10 12 29 49 55 71), lineage seeded with the verified s8 edit
(tail-fill removal):

| step | pass | outcome |
|---|---|---|
| 10 | auto-vectorize | first edit FAILED verification (AVE layout); revised after error feedback → ACCEPTED |
| 12 | outline | live-extent loop bound + dead args → ACCEPTED first try |
| 29 | mark-multi-buffer | LICM hoist (index_cast, broadcast) → ACCEPTED first try |
| 49 | graph-sync-solver | session budget exhausted, no candidate → lineage advanced unedited |
| 55 | AVE | pge hoist + correct parity-chain rewrite → ACCEPTED first try |
| 71 | hivmc entry | pge.b32 mask LICM → ACCEPTED first try |

FINAL OBJECT: c9e1736ee4fcd20c… — divergent from stock (61264dbe…), as
expected for accumulated real edits. Notably EVERY accepted edit — at every
stage — verifies to the SAME final object: the sequential edits are mutually
consistent and codegen converges to one cleaned binary. Two framework bugs
fixed en route: the hivmc env in remote validation (set_env sourcing), and
the lineage advancing on rejected boundaries (previously it skipped steps).

## Follow-up 11: claim-vs-diff audit of the sequential edits (2026-11-20)

User prompt: "if the agent lied about its edit, validate the edits at other
stages".  Compared every session's changed_operations narrative against the
actual changes.diff:

| step | claimed | actual diff | verdict |
|---|---|---|---|
| s8 | remove %cst + cmpi + scf.if/fill | exactly that | honest |
| s10 | un-hoist broadcast into the loop + keep dead-read/const removal | exactly that | honest |
| s12 | hoist broadcast+const before the loop, dedup %c0 consts | exactly that | honest |
| s29 | hoist one index_cast before the loop | exactly that (1 op) | honest |
| s55 | pge hoist + parity collapse | parity collapse + dead const ONLY; ave.hir.pge still inside the loop | **OVERCLAIM** (report describes an edit that was never applied) |
| s71 | 5 in-loop pge.b32 → 1 hoisted | exactly that (+ trailing-whitespace noise) | honest |

5/6 honest; the one overclaim described a superset of the real edit, and the
real edit itself was valid (domain-restricted identity; object-neutral).  The
verification gate made the overclaim harmless for the lineage — the compiled
object, not the narrative, is what enters it — but the narrative is what a
human reviewer relies on.

Framework implication: SessionRecord checks only gross inconsistencies
(claimed-edit-but-file-unchanged).  Cheap hardening: cross-check the
finish-args' claimed operations against the diff hunks and flag claimed ops
that appear in no hunk (here "ave.hir.pge" would have been flagged).

## Follow-up 12: device run of the sequential-edit object (2026-11-20)

User-authorized device run of the final sequential object (c9e1736ee...)
through the sanctioned evaluate flow: fresh cache, verbatim stock run first
(sha gate 61264dbe...), inject, output-correctness gate, then bench
(AOF_BENCH, warmup 5 + 30 timed iters).  N values chosen within the
recorded triton specialization class (n divisible by 16), including a
partial-tile size that exercises the removed tail fill and the dynamic
loop bound:

| n | stock | candidate | speedup | correctness |
|---|---|---|---|---|
| 4096 (4 full tiles) | 0.0117 ms | 0.0211 ms | 0.55x | PASS both (small-n latency-dominated, noisy) |
| 4608 (partial tail!) | 0.0229 ms | 0.0221 ms | **1.04x** | PASS both |
| 1048576 | 0.0627 ms | 0.0751 ms | 0.83x | PASS both |
| 33554432 | 2.0506 ms | 2.3281 ms | 0.88x | PASS both |

Verdict: the sequential edits are RUNTIME-CORRECT everywhere, including
the partial-tail path (the removed fill + dynamic extent behave exactly as
the validity facts claimed).  Performance: the tail case wins (~4%, the
fill removal paying off where tail work existed); full-tile sizes are
10-17% slower — the dynamic-bound/hoist codegen costs more than the removed
work saves at scale.  The agent's expected_benefit claims did not survive
contact with the bandwidth-bound regime; the benchmark remains the arbiter.

## Follow-up 13: the sequential loop integrated into the framework (2026-11-20)

The ad-hoc sequential experiment is now a framework command set (44 tests
green):

- `aof optchain-sequence <work_dir> --boundaries 10,12,29 [--host H]` —
  the full loop: advance the verified lineage boundary-to-boundary, run the
  agent at each boundary with the acceptance criterion wired as its
  compile_check (the edit must finish the whole compilation; failures are
  fed back for revision), accept only verified edits, ADVANCE THE LINEAGE ON
  REJECTION, persist the lineage + per-boundary decisions + transcripts in
  the checkpoint store, and finish with the final snapshot + verdict stored
  (`optchain/final-snapshot.mlir`, `optchain/final-verdict`).
- Verification runners: local (toolchain next to the captured command —
  used by the tests' fake toolchain) and `--host` (drives the deployed
  framework on the toolchain host over ssh via `aof.optchain_verify`,
  bash -ic for the CANN env).
- `optchain-edit` now ROLLS BACK an edit whose finish fails (genuine state
  restored, status accepted, verdict records rolled_back=true) instead of
  leaving an invalid state installed.
- `aof evaluate --candidate-from-optchain` — device flow for the verified
  lineage: compiles `optchain/final-snapshot.mlir` with the recorded hivmc
  command, injects, runs the correctness gate and benches (the standard
  verbatim-stock gate intact).
- The claim-vs-diff audit remains a noted follow-up (excluded per user).

## Follow-up 14: sequence status view + stage-pipeline integration (2026-11-20)

- `optchain-status` now summarizes the sequential log: the lineage position,
  per-boundary accept/reject rows (compile-attempt marks +=[verified],
  x=[failed] and the claim excerpt) and the final object sha.
- The stage pipeline knows optchain: `--stages ttadapter,optchain` (optchain
  must be final and excludes hivm; prepare runs the hivm capture phase for
  it — the hivmc command + identity gate are prerequisites), `stage --finish`
  on the ttadapter stage RE-CAPTURES the chain from the possibly-edited
  ttadapter (`stage/optchain-refresh`), `aof edit` at the optchain stage
  runs one agent session at the current lineage boundary gated by the finish
  verification, and `aof accept` promotes a verified candidate into the
  lineage (refusing candidates that fail the finish).

## Follow-up 15: the long sequential audit (19 boundaries, 2026-11-20)

First full framework-native run: `aof optchain-sequence --host A5run` over
19 boundaries spanning every pipeline phase, on the packed/unpacked real
work dir; agent sessions on the dev host, compile verification remote;
compile-only (nothing executed on the NPU).  Wall ~3.5 h.

Result: 9/19 boundaries ACCEPTED (all verified by finishing the whole
compilation), 10 rejected (no justified candidate), 1 feedback recovery
(s10: AVE-layout failure -> revised -> verified), 0 invalid in the final
lineage.

| step | pass | edit | verdict |
|---|---|---|---|
| 2 | convert-arith-to-hfusion | fill + 4-op elemwise chain -> one generic | ACCEPTED |
| 4 | cse | hoist the loop-invariant scale chain | ACCEPTED |
| 6 | flatten-ops | dead fill block + mul-by-1 folds | ACCEPTED |
| 8 | vf-fusion | agent: "already canonical, everything live" | rejected (honest no_proposal) |
| 10 | auto-vectorize | un-hoist broadcast after layout failure | ACCEPTED (2nd round) |
| 17 | simplify-vf-arg | LICM broadcast in the outlined VF | ACCEPTED |
| 28 | auto-blockify | dead identity chain (muli-1/extsi/trunci) | ACCEPTED |
| 33 | mark-real-core-type | clamp-chain simplification | ACCEPTED |
| 40 | bufferize | dead self-copy + duplicate subview | ACCEPTED |

Object evolution across the run: c479f5b7 -> 95259e4f -> f455a7b1 ->
12308137 -> 64165869 (5 distinct objects — the accumulated edits are real).
FINAL OBJECT: 6416586925d772f6... — divergent from stock (61264dbe...),
compiled cleanly through the entire pipeline.

Observation: the productive boundaries cluster at the tensor level (2-6),
the outlining level (17) and the post-bufferize region (28-40); the late
lowered stages (49-71) yielded no candidates — the agent consistently found
nothing to justify there.  Performance measurement of the final object is
pending device authorization.

## Follow-up 16: comparative device run of the sequential object (2026-11-20)

The experiment's final object 6416586925d772f6... (9 accumulated verified
edits) evaluated against stock 61264dbec6abb385... via the sanctioned
evaluate flow (fresh triton cache per evaluation, inject by sha, validation
run + AOF_BENCH warmup 5 / 30 timed):

| N | stock ms | candidate ms | speedup |
|---|---|---|---|
| 4608 (recorded) | 0.0143 | 0.0118 | **x1.21** |
| 4608 (re-run) | 0.0143 | 0.0132 | x1.08 |
| 1000000 | 0.0135 | 0.0137 | x0.985 |
| 33554432 | 0.2336 | 0.2449 | x0.954 |

Verdict: PASS at every size.  Everything below ~1M is launch-bound
(~13-14 us) where the stripped dead code pays slightly; the bandwidth-bound
32M regime shows a -4.6% regression — half of what the earlier manual
sequence object showed (x0.83-0.88).  Best device result so far.

## Follow-up 17: bisection of the sequential object (2026-11-24)

The five distinct boundary objects (each recompiled via the verify runner,
sha-exact match to the recorded sequence) benched against stock across the
full size range (sanctioned inject flow, warmup 5 / 30 timed):

| N | s2 arith->hfusion | s4 cse hoist | s6 flatten-ops | s28 blockify | s33 clamp |
|---|---|---|---|---|---|
| 4 | 0.944x | 1.000x | **1.145x** | 0.944x | 1.098x |
| 4608 | 1.000x | **1.086x** | 1.086x | 1.069x | 1.078x |
| 1M | 0.984x | 0.977x | 0.962x | 0.947x | 1.025x |
| 8M | **0.847x** | 0.854x | **0.737x** | 0.774x | 0.779x |
| 32M | **0.964x** | 0.957x | 0.963x | 0.969x | 0.968x |

Verdicts:
- The 32M regression is introduced BY s2 (the tensor-level fill+elemwise
  mega-fusion) and never recovers: every later bisect point sits at the
  same ~0.96x.  s2 changed the layout/vectorization baseline that the
  whole downstream pipeline inherits.
- The 8M regime (cache-resident: 25 MB working set, stock only 1.64x the
  1M time despite 8x data) is hit hardest: -15% from s2 alone, deepening
  to -26% after s6 (flatten-ops); s28/s33 claw back to -22%.
- The tail win (+8.6% at 4608) starts at s4 (the cse hoist), not s2 —
  s2 buys nothing at the tail (1.000x).
- s6 (flatten-ops) costs a further 13 points at 8M.

Composition conclusion per the "no large-N regression" criterion: drop s2
and s6 from the lineage; stock + s4 (+ the object-neutral s10/s17 and the
neutral s28/s33) would keep the tail win while restoring ~parity at 8M/32M.

## Follow-up 18: constrained re-run without tensor-level fusion (2026-11-24)

`optchain-sequence --avoid` (new: hard constraint text injected into every
agent session; 45 tests green) forbidding tensor-level fusion, over
boundaries 2..40 on a fresh unpack of the genuine chain.

Sequence outcome: s2 REJECTED (the constraint held — no mega-fusion), 9
more rejections, 3 accepted edits: s6 (flatten-ops region rewrite -> the
object converged to c9e1736ee..., the same sha as the manual 7-boundary
run's final), s8 (vf-fusion) and s40 (bufferize, object-neutral).  Final
object 2006041c740acdc2...

Device comparison (sanctioned flow, full range):

| N | orig-final (s2 family) | constrained-final |
|---|---|---|
| 4 | ~1.0-1.1x | 1.163x |
| 4608 | 1.08-1.21x | **0.808x** |
| 1M | 0.985x | 0.964x |
| 8M | 0.737-0.854x | 0.793x |
| 32M | 0.954-0.968x | 0.955x |

Conclusions:
- The constraint mechanically works, but the agent's alternative edit mix
  is strictly worse: the tail win vanished (0.808x vs 1.08-1.21x) and 32M
  is unchanged (~0.955x, same as every other composition within noise).
- The s4 hoist's tail win was tied to the s2-fused intermediate state — it
  does not re-emerge on the genuine pre-s2 form.
- The ~0.96x at 32M appears across EVERY edited composition (s2 family and
  no-s2 alike).  Either any hand edit forfeits ~4% at 32M relative to the
  driver's exactly-tuned stock form, or measurement drift dominates; both
  finals sit at 0.955-0.968x while stock varies 0.2336-0.2378 ms across
  sessions.  Repeated interleaved measurement would separate the two.
- 8M (cache-resident) is hurt by every composition (0.73-0.85x): the stock
  form's layout is uniquely good there.

## Follow-up 19: interleaved measurement — the definitive device verdict (2026-11-24)

Six interleaved rounds of stock / orig-final (64165869) / constrained-final
(2006041c) per size, one session, medians with ranges (warmup 5 / 30 timed):

| N | stock median | orig-final | constr-final | ranges overlap? |
|---|---|---|---|---|
| 33554432 | 0.2354 ms | 0.963x (0.2445) | 0.960x (0.2454) | no — REAL ~4% |
| 8388608 | 0.0185 ms | 0.808x (0.0229) | 0.787x (0.0235) | no — REAL ~20% |
| 4608 | 0.0127 ms | 0.992x (0.0128) | 1.016x (0.0125) | yes — NOISE |

Reinterpretation of all prior single-shot device numbers:
- The 32M regression is REAL and identical (~4%) for both edit families —
  any hand edit costs it, not s2 specifically.  Stock range
  [0.2331,0.2373] vs edited [0.2412,0.2462]: disjoint.
- The 8M hole is REAL and large (~20%) for both compositions.
- The "tail win" (1.08-1.21x at 4608) was measurement noise: the
  launch-bound regime swings +-20% between runs; interleaved medians show
  both finals at 0.99-1.02x, i.e. neutral.

Bottom line for scale_shift: the stock object is unbeaten at every
size regime that matters.  The agent's edits are real, compile-verified
IR-level improvements (dead code removal, hoisting, chain simplification),
but the driver re-tunes its layout/tiling for whatever input it gets, and
its exact stock schedule is better at the memory- and cache-bound regimes
than anything the edits induce.  The methodology (verified per-edit
lineage, sha-exact bisection, interleaved benching) is the deliverable;
the optimization payoff on this kernel is negative and honestly recorded.

## Follow-up 20: design note — accounting for driver re-tuning perturbations (2026-11-24)

### Diagnosis

The interleaved measurement localized the cost precisely: it is not the
removed work, it is the driver re-tuning its heuristics (blockify sizes,
AVE layout, tiling) for the perturbed input form.  It hits EVERY edit —
dead-code removal, hoisting, even semantically-invisible arithmetic
rewrites (s33-class, measured 0.968x at 32M in the bisection).  Compile-only
acceptance is blind to it by construction: a candidate that "finishes the
whole compilation" says nothing about the re-tuning the driver performs
along the way.

### Proposal: performance-gated acceptance

Move the acceptance criterion from "compiles" to "compiles AND holds the
protected regimes":

1. **Bench mode in the remote runner.**  `optchain_verify task.json bench
   --candidate ... --regimes 33554432,8388608 --rounds 3` — warm the cache
   once, then interleave stock/candidate AOF_BENCH runs r times per regime
   (same-session interleaving cancels thermal drift; the Follow-up 19
   harness already proves the pattern).  Returns medians, ranges and the
   stock-relative ratio per regime.
2. **Gate in the sequence loop.**  `optchain-sequence --bench-regimes ...`
   makes the compile_check a compile+bench check: acceptance requires
   ratio >= 1 - tolerance at EVERY protected regime; a violation feeds back
   to the agent with the measured numbers ("your candidate regressed 32M
   by 4.1%; revise or withdraw") — the same feedback loop that already
   recovered s10's layout failure.  Device runs stay behind the explicit
   opt-in flag: no flag = compile-only policy, flag = operator-authorized
   benching.
3. **Regime selection by noise floor.**  Only regimes whose interleaved
   ranges are tight can gate: 32M (+-1%) and 8M (+-5%) qualify; the
   launch-bound tail (4608, +-20% swings) cannot and is excluded from
   acceptance decisions.  This codifies the Follow-up 19 lesson rather
   than re-learning it per experiment.
4. **Auditable verdicts.**  Each boundary stores its bench verdict
   (regimes, medians, ranges, ratio, accept/reject reason) next to the
   compile verdict and the claim — the claim-vs-diff audit gains a
   performance dimension.
5. **Retro-gating.**  The same bench mode validates any stored snapshot
   (the five bisect binaries, the two finals) without recompiling:
   `optchain-validate --bench` becomes the standing arbiter for older
   experiments.

### What the gate fixes and what it does not

It stops perturbed-worse kernels from entering the lineage and gives the
agent concrete regression numbers to revise against — the loop can then
converge toward edits the driver's tuner tolerates (or prove none exist).
It does not remove the perturbation: if every edit class costs more than
it saves, the honest output of a gated run is "stock unbeaten", recorded
per boundary with numbers instead of guessed after the fact.

### Cost

Benching adds ~30-60 s per candidate per regime on A5run (fixture startup
dominates); a 13-boundary sequence grows by roughly 15-20 minutes worst
case — small against the 3.5 h sequence itself.  The bench host must have
the NPU idle and the CANN env; the remote runner already targets exactly
that host.

## Follow-up 21: the performance-gated sequence run and the missing control (2026-11-25)

### The gated run

`optchain-sequence --bench-regimes 33554432,8388608 --bench-rounds 3
--regress-tol 0.02` implemented per Follow-up 20 (bench mode in
optchain_verify, gate in compile_check with measured-ratio feedback, the
performance ledger + protected regimes passed structurally into every
session's case facts).  48 tests green.  Operational findings: the API
latency required raising --session-budget-s (420s starved sessions to 2
turns); and the gate note alone changed agent behavior everywhere.

Result over the 13 boundaries: ONE candidate proposed at s2 (compile gate
caught the known AVE-layout breakage; the agent withdrew with a precise
explanation), then TWELVE honest no_proposals.  The rejections read like
our bisection: at s4 "the only removable work is the dead fill, but the
per-program tile logic computes the clamp from it"; at s6 the agent
identified the mega-fusion, reasoned about driver re-tuning from the gate
note, and declined.  The information alone moved the agent to the same
conclusion the device bisection needed hardware to reach.  No bench gate
fired because no candidate compiled through — the bench baseline bug below
was found afterwards.

### The missing control: the no-edit replay object

Checking the run's final state exposed something fundamental: the PURE
GENUINE lineage (zero edits) finished through our replay pipeline produces
c8f18236..., NOT the driver stock 61264dbe... — the pipeline's own
canonical-gap divergence (the 6 recorded score classes: driver globals
pre-vec-fusion, canonicalize, insert-load-store, bind-workspace-arg,
bufferize) means every object we ever compiled through the replay differs
from stock BEFORE any edit.  Bench of the no-edit replay object
(interleaved, 4 rounds):

| N | stock (driver) | no-edit replay | earlier edited objects |
|---|---|---|---|
| 33554432 | 0.2382 ms | 0.970x | 0.955-0.968x |
| 8388608 | 0.0175 ms | **0.659x** | 0.737-0.854x |

### Reframe

1. The "-4% at 32M for ANY edit" conclusion was WRONG.  The penalty belongs
   to the REPLAY PIPELINE's gap divergence, which every compiled object
   carried.  The bisect points all sat at the pipeline baseline (within
   noise) — s2 was never guilty.
2. At 8M the edited objects (0.737-0.854x) are all ABOVE the no-edit
   pipeline baseline (0.659x): the agent's edits RECOVERED 19-31% of the
   pipeline's own penalty.  The edits were never the problem; they were
   mitigating our pipeline's weakness.
3. Therefore: (a) the bench baseline is now the SAME-PIPELINE no-edit
   replay object (fixed in optchain_verify — the driver-stock sha is
   recorded as baseline_is_stock when it holds, no longer required);
   (b) the real blocker for stock-relative claims is closing the 6 gap
   classes until the genuine replay reproduces the stock object
   byte-identically (bind-workspace-arg 26 and bufferize 16 score gaps are
   the biggest); (c) the gate design stands, with its baseline corrected.

## Follow-up 22: unreplayable-pass root cause analysis (PD-1972, 2026-11-26)

PD-1972's capture hit 7 unreplayable steps (36, 77, 90, 93, 119, 121, 135
out of 153 checkpoints; 108 canonically faithful).  Diagnosed each at both
nesting levels on OUR replayed state AND on the GENUINE driver state
(extracted from the capture stderr dump sections immediately preceding each
banner).  Also ruled out and corrected two earlier hypotheses:

- NOT threading: --mlir-disable-threading changes nothing (all SIGABRTs
  persist).
- NOT a wholesale "opt is broken": three of the seven passes REPLAY
  CLEANLY on the genuine state.

### The evidence per step (correct nesting level, genuine state)

| step | pass | genuine state | class |
|---|---|---|---|
| 36 | hivm-split-mix-kernel | LLVM ERROR: unsupported op to get out operands (SIGABRT) | A: pass build mismatch |
| 77 | tensor-copy-insertion | verifier: "Yield operand #0 is not equivalent to the corresponding iter bbArg" | A: pass build mismatch |
| 90 | hivm-mark-stride-align | verifier: "'hivm.hir.fixpipe' op dst=UB is only supported on Ascend950/Ascend960!" | B: target context missing |
| 93 | hivm-flatten-ops | same fixpipe verifier error | B: target context missing |
| 119 | arith-vector-mask-analyze | **rc=0 — replays cleanly** | C: state fidelity |
| 121 | arith-vector-mask-analyze | **rc=0 — replays cleanly** | C: state fidelity |
| 135 | ave-normalize-ops | **rc=0 — replays cleanly** | C: state fidelity |

(mark-real-core-type, step 35, is NOT unreplayable: it crashes bare but
replays with its driver options from the reproducer table — the option
machinery already covers it, score 9.)

### Root causes

- **Class C (state fidelity)**: the pass is fine; OUR per-pass replayed
  state diverged from the driver's by that point, and the pass crashes on
  the divergence.  Root cause is the replay method itself, not the pass.
- **Class B (target context)**: the fixpipe op verifier queries the target
  device.  bishengir-compile sets it from --target=Ascend950; bishengir-opt
  ACCEPTS --target (the enum with Ascend950 is in its --help) but
  dispatches to a bishengir-opt-a5 sub-binary that the wheel does not
  ship.  A symlink stand-in dispatches but keeps the generic verifier,
  which still cannot see the target.  The IR itself carries the target
  spec (dlti attrs); the verifier just does not read it.
- **Class A (pass build mismatch)**: opt's implementations of split-mix
  and tensor-copy-insertion differ from compile's — the opt build either
  hits an unhandled A5-regbase op (SIGABRT) or checks a precondition
  instead of satisfying it (tensor-copy-insertion's whole job is inserting
  copies to MAKE yields equivalent, yet the opt build reports the
  inequivalence as an error).  The compile binary ("merged native A5
  regbase pipeline") runs these passes fine on the same IR.

### Proposed fixes

1. **Toolchain (the design fix)**: ship the target-native opt —
   bishengir-opt-a5 — matching bishengir-compile's pass registry and
   verifiers.  The dispatch hook already exists in bishengir-opt (it
   exec's bishengir-opt-a5 when --target is passed; only the binary is
   missing).  This closes classes A and B at the root.  Alternative
   toolchain fixes: make the fixpipe verifier read the target from the
   IR's dlti attrs (class B) and rebuild opt's passes from compile's
   sources (class A).
2. **Framework (next improvement)**: prefix replay — advance states by
   replaying the reproducer's exact pipeline STRING (one bishengir-opt
   invocation per prefix/suffix segment, the driver's own nesting and
   options) instead of per-pass reconstruction.  This fixes class C by
   construction (states are the driver's own) and shrinks class A/B
   exposure to the truly driver-bound passes.  The reproducer string
   covers the pipeline through convert-tensor-to-hivm; the late AVE region
   would need a late-crash reproducer (inducible by feeding a state that
   fails there).
3. **Framework (in place today)**: unreplayable marking + oracle-advance +
   finish refusal across unreplayable boundaries — honest and auditable;
   the capture, verification and gate flows stay correct.

### Follow-up 22 addendum: the "substitute the driver" path is fully exhausted (2026-11-26)

Directive: make the replay use compile's pass implementations instead of
opt's.  Every avenue tested:

1. **bishengir-compile (wheel + CANN builds)**: fixed internal pipeline;
   rejects `-pass-pipeline` outright; rejects mid-pipeline states
   (--only-run-hivm-pipeline on a mid-hivm state: "redefinition of symbol
   ... backup" — it re-runs the hivm segment from its start).
2. **hivmc / hivmc-a5 (CANN)**: fixed conversion-window pipeline; no
   pipeline interface ("--mlir-pass-pipeline" was a grep artifact of the
   crash-reproducer flags).
3. **Segment replay via opt** (the invisible no-change pass
   hivm-insert-infer-workspace-size-func sits between the last dump and
   split-mix; replaying that string segment verbatim): split-mix still
   SIGABRTs on the wheel build.
4. **CANN's bishengir-opt (different build, 2025-11-14) via the a5
   dispatch** (symlink bishengir-opt-a5): the "unsupported op" crashes
   DISAPPEAR — the CANN opt's pass implementations are compatible — but
   every invocation now dies at the fixpipe op VERIFIER before any pass
   runs.

### The final blocker, precisely

`'hivm.hir.fixpipe' op dst=UB is only supported on Ascend950!` fires at
INPUT VERIFICATION for any state containing fixpipe ops.  The module
alREADY carries the target (`hacc.target = #hacc.target<"Ascend950">` in
its attributes), yet the verifier does not read it.  The verifier reads a
target context that only bishengir-compile's driver initialization
establishes; neither the --target flag (dispatched away), invoking under
the a5 name, nor the CANN/wheel build difference establishes it.  No
verification bypass flag exists in either opt build.

### Conclusions for the toolchain report

The toolchain ships pass implementations its own opt tools cannot execute:

1. The fixpipe verifier should read the target from the module's
   hacc.target attribute (it is present in every post-cache-module-target
   state) — one-line semantic fix, unblocks ALL opt-based replay
   immediately.
2. bishengir-opt should initialize the same target context as
   bishengir-compile (or genuinely ship bishengir-opt-a5 — the dispatch
   hook exists in both the wheel and CANN builds; the binary does not).
3. The wheel's bishengir-opt carries stale split-mix/tensor-copy-insertion
   implementations relative to both the wheel compile and the CANN opt
   (SIGABRT vs clean run on identical IR).
4. No binary exposes (state, pipeline-segment) execution — the natural
   interface for any replay-based tooling.  --only-run-hivm-pipeline is
   the closest but re-runs the segment from its start.

Framework disposition: the honest unreplayable marking + oracle-advance +
finish refusal stays until the toolchain fix lands; the framework-side
prefix replay (Follow-up 22) remains the state-fidelity improvement.

### Follow-up 22 final: the toolchain fixes (branch fix/opt-replay-target-and-splitmix, 2026-11-26)

The source repo (~/AscendNPU-IR, remote excelsior = gitcode
excelsior-ai-compiler/AscendNPU-IR) contains the wheel's exact build commit
(259b7509b).  The fix branch is based on it; llvm submodule pinned to the
wheel's llvmorg-19.1.7-144.  Fixes (commit 30503e1a7 + 0d1ec92de):

1. **Target carry-forward** (bishengir-opt.cpp): with --target=Ascend950*/
   Ascend910_95*, when the A5-native bishengir-opt-a5 is not installed
   (dispatch hook exists, binary never shipped), bishengir-opt now runs the
   generic pipeline and REWRITES the module's hacc.target attr to the
   resolved concrete device ("Ascend950" -> "Ascend950PR_950z"; calibrated:
   every concrete Ascend950* target reproduces the driver's stock object
   sha 84f8405e byte-for-byte), inserting it into module attributes when
   present and WRAPPING bare function-fragment states in a synthetic module
   carrying the target.  This fixes the fixpipe-verifier class at its root:
   the verifier reads hacc.target, which previously held the unresolvable
   raw flag string.
2. **SplitMixKernel generic fallback**: getOutOperands' report_fatal_error
   replaced by per-result stub derivation (sentinel for unused results,
   createZeroOrEmptyStub for used ones), mirroring the distributed-op
   handling.
3. **Vendor-less build guard**: HIVMCMainA5.cpp's BISHENG_LLC_VF_STACK_OVERFLOW
   reference now guarded by BISHENGIR_HAVE_BISHENG_LLC (vendor-less builds
   previously failed to compile the A5 lib).

Build: LLVM_ENABLE_ASSERTIONS=OFF to match the wheel (the repo default ON
trips a latent tensor::EmptyOp assertion the wheel build never hits).

Replay matrix on genuine PD-1972 states with the fixed binary:

| step | pass | before | after |
|---|---|---|---|
| 36 | hivm-split-mix-kernel | SIGABRT | **rc=0** |
| 35 | hivm-mark-real-core-type{driver opts} | (worked in-capture) | **rc=0** |
| 90 | hivm-mark-stride-align | fixpipe verifier error | **rc=0** |
| 93 | hivm-flatten-ops | fixpipe verifier error | **rc=0** |
| 119/121 | arith-vector-mask-analyze | (worked on genuine) | **rc=0** |
| 135 | ave-normalize-ops | (worked on genuine) | **rc=0** |
| 77 | tensor-copy-insertion | yield-equivalence error | unresolved |
| 94 | hivm-plan-memory | func.call to missing outlined fn | unresolved |

The two unresolved steps are NOT bishengir-opt bugs: plan-memory's state is
missing the outlined-VF function definitions (the capture's nested-fragment
splicing does not re-attach them — framework state-assembly work), and
tensor-copy-insertion's copy-before-write path segfaults inside the hivm
ForOpInterfaceForOpReuseInPlanMemory (driver-internal invocation context).
The editable-region cap for PD-1972 therefore relaxes from step 136 to the
first unreplayable step (77->36 boundary constraints drop away once the
capture re-runs with the fixed binary; re-capture will mark only 77 and 94).

### Follow-up 22 correction: 77 and 94 resolved (2026-11-26)

Two entries in the replay matrix above were test artifacts, and both are
now fixed:

- **Step 94 (hivm-plan-memory) was never an opt bug**: my manual test used
  the RAW dump fragment (a func-scope MarkMultiBuffer print) instead of the
  capture's ASSEMBLED state (steps/094-in.mlir, which contains the outlined
  mix_aiv function definition — the fragment splicing works correctly), and
  ran bare options.  The capture itself replays plan-memory fine with its
  driver options from the options table.
- **Step 77 (tensor-copy-insertion) root cause found and fixed**: the
  default analysis mode's scf.for verifyAnalysis rejects the hivm
  anchor/backup IR form ("Yield operand #0 is not equivalent to the
  corresponding iter bbArg") because loop-yielded allocs are not accepted
  by the strict equivalence analysis.  The replay invocation needs
  `tensor-copy-insertion{allow-return-allocs-from-loops=true}` — with it
  the pass runs clean (rc=0) on the assembled state; the driver's late
  region must pass the same option (the late pipeline string was never in
  the reproducer).  A secondary finding: copy-before-write=true segfaults
  in ForOpInterfaceForOpReuseInPlanMemory::resolveConflicts (reads
  unpopulated alias sets); guarded in the toolchain branch (46382beb9).

With this, ALL SEVEN previously-unreplayable PD-1972 steps have working
replays: 36 via the split-mix stub fallback, 90/93 via the target
carry-forward, 119/121/135 via genuine-state fidelity, 94 via correct
options (was never broken), 77 via allow-return-allocs-from-loops.

Remaining framework work to unlock the full editable region (the
boundaries are now only capped by genuinely driver-internal passes if any
surface at re-capture): add allow-return-allocs-from-loops=true to the
tensor-copy-insertion repair candidates in optchain.py, teach run_opt to
pass --target=Ascend950, deploy the fixed bishengir-opt (branch
fix/opt-replay-target-and-splitmix, commits 30503e1a7/0d1ec92de/46382beb9)
as the replay toolchain, and re-capture PD-1972.

## Follow-up 23: BYTE-IDENTICAL full-pipeline replay via bishengir-opt (2026-11-26)

The question: can every pass run as bishengir-opt with correct flags and
produce a byte-identical object?  Answer: YES.

Setup: the fixed bishengir-opt (branch fix/opt-replay-target-and-splitmix)
+ `optchain-capture --opt-binary <fixed> --target Ascend950` (the framework
now threads --target through every replay invocation, honors --opt-binary,
and carries the allow-return-allocs-from-loops repair candidate for
tensor-copy-insertion).  Two framework fixes were needed en route: the
--opt-binary override actually reaching the capture path (24cad42), and
invocation_score normalizing the hacc.target spelling (the replay states
carry the resolved concrete device, the oracle dumps the raw aggregate —
without normalization every module-state comparison counted the attr as a
diff, 4b02c19).

Result on PD-1972 (159 checkpoints, 114 canonically faithful):
`optchain-validate --step 158` (the hivmc entry snapshot of the full
per-pass replay) => **identity: 84f8405ebdb268e7** — the object is
byte-identical to the driver's stock npubin.

The four oracle-advanced steps (90, 93, 120, 140 — func-restricted passes
that crash on our replayed states but run on the genuine ones) act as
re-anchoring points: the lineage re-joins the genuine pipeline state after
each, so the cosmetic canonical diffs between anchors never propagate to
the object.  The end-to-end replay is faithful.

Consequences:
1. The same-pipeline baseline IS stock now — the pipeline-penalty story
   (Follow-up 19's -4%/-20%) was an artifact of the old divergent replay;
   edited objects can be compared against stock directly and identity
   is achievable for object-neutral edits.
2. The per-edit acceptance gate can demand byte-identity for
   behavior-preserving edits and divergence-with-clean-compile otherwise.
3. The editable region for PD-1972 is no longer capped at 136: only the
   four oracle-anchored steps are non-replayable, and the boundary guard
   uses max(unreplayable) — with re-capture the boundaries span the whole
   chain minus those anchor points.

## Follow-up 24: the PD-1972 editing-agent experiment (compile-only, 2026-11-27)

The first full sequence run on the GEMM-class kernel, on the fixed replay
toolchain (byte-identical baseline).  10 boundaries in the post-anchor AVE/
lowering region (124..161); per-edit acceptance = finishing the whole
remaining compilation (38+ passes + hivmc); **no device runs** (compile
only — the fixture never launched, per the operator's standing directive).

Result: **8 of 10 boundaries ACCEPTED (verified)**, 2 honest rejections at
the final conversion passes (160 lower-affine, 161 reconcile).  Two
feedback recoveries inside the loop (s130: the gate caught a compile
error, the agent fixed it; s136: the gate caught a verifier failure, fixed
again).  The accepted edits (from the status ledger):

| step | pass | edit |
|---|---|---|
| 124 | convert-arith-to-hivmave | dead code in the mix_aiv inner scf.for |
| 130 | ave-process-vsstb | revised after compile failure |
| 136 | annotation-lowering | revised after verifier failure |
| 142 | analyze-vector-layout | hoisted loop-invariant computation |
| 148 | ave-normalize-ops | per-arg13-loop iteration cleanup |
| 152 | hivm-mark-disable-load | removed redundant loads |
| 156 | hoist-vstas | mix_aic scf.for cleanup |
| 158 | lower-affine | deleted three static constructs in mix_aic |

Object evolution: 65c8a8a5 (124) -> 38a04b76 (130) -> 4de22db7 (136) ->
2bdfa247 (142) -> 65c8a8a5 (148) -> 65c8a8a5 (152) -> 82bc13bd (156) ->
bbe19ddd (158).  FINAL OBJECT: bbe19dddcbcff28c — divergent from stock
(84f8405e), compiled cleanly through the remaining pipeline; performance
measurement intentionally NOT run (compile-only experiment).

Operational bugs found and fixed during the run:
- the sequence's remote verify passed target positionally into
  finish_chain's timeout_s slot (TypeError, 193ebc0);
- the advance's per-step oracle re-anchoring silently discarded accumulated
  edits (the first run's final lineage came out genuine/identity despite 8
  accepted edits); advance_chain now takes reanchor=, the sequence sets it
  false once edits exist (25e21fc), and the stored lineage was restored to
  the honest s158 candidate;
- --mlir-disable-threading for deterministic replay (an intermittent
  SIGSEGV in hfusion-remove-mask-from-unaligned-reduction-loop made runs
  non-reproducible, 01298d1);
- rsync -qz + generous timeouts (the task.json carries per-step oracle
  states, ~10 MB over a slow link, 43f67f5).

The claim-vs-diff audit for the 8 accepted edits is pending; transcripts
and changes.diff are stored per boundary in the work dir.

## Follow-up 25: the SEQUENTIAL re-run (accumulated edits) + the sync audit (2026-11-30)

The re-run with the reanchor fix (each edit accumulates into the lineage):
10 boundaries, compile-only.  The API latency budget-killed 4 sessions
(turns=1, wall>1800s: s130, s136, s148; s152 partial).  Accepted
sequentially: **s124, s142, s156, s158 — the accumulation is real** (the
final object e28f890d21231dc1 differs from every isolated-run object;
the isolated run's final was bbe19ddd from a single-edit lineage).

Sync audit of the accumulated lineage vs the genuine state at the same
pipeline point (step 161; the sync ops lower to hivm.intr.* there):
- genuine@161: 91 sync intrinsics
- lineage:      82 sync intrinsics
- REMOVED: 6x event-sync (event_id=0, set_pipe=3, wait_pipe=4) and
  3x BARRIER(pipe=4 = PIPE_FIX).  Nothing added.
The removals enter via s156 (hoist-vstas: barrier-intact in the isolated
run, barrier-removing on the accumulated base) and s158 (the "three static
constructs" were the PIPE_MTE2 barriers in the isolated run; in the
accumulated chain the deletions extend to the FIX-pipe syncs).

**Verdict per the operator's condition: the sequential lineage is NOT
cleared for device execution** (synchronization points removed).  The
ISOLATED single-edit candidates s124/s142/s148/s152/s156-isolated remain
sync-intact and eligible; s130/s136/s158-isolated carry barrier removals
and stay compile-only.

Standing state: the sequential lineage (4 edits, e28f890d) is recorded in
the pd1972-seq2 work dir; the budget-killed boundaries can be recovered in
a second pass with a larger session budget; a sync-safe combined lineage
would need the isolated sync-intact candidates' diffs (124+142+148+152)
applied sequentially and re-verified.

### Follow-up 25 addendum: stall analysis of the removed synchronization (2026-11-30)

Question: would the removed syncs stall the NPU?  Static event-semantics
analysis of the lowered sync intrinsics (per function, program order,
paired by mechanism):

Two sync mechanisms in the tail region:
1. **event syncs** (event_id + set_pipe/wait_pipe) — cross-pipe producer/
   consumer signaling;
2. **INTRA.BLOCKI syncs** (pipe + sync_id) — intra-block ordering.

Delta genuine@161 -> lineage(4 edits):
- REMOVED: 3x WAIT(event_id=0, set_pipe=3, wait_pipe=4) inside mix_aic;
  3x BARRIER(pipe=4 = PIPE_FIX) inside mix_aic.
- UNCHANGED: every other event key (globally balanced SET/WAIT pairs),
  all INTRA.BLOCKI syncs (SET=6/WAIT=10 in mix_aic, SET=5/WAIT=3 in
  mix_aiv — identical in both), the mix_aiv barrier.

Stall verdict: **no structural stall possible**.  A stall requires an
orphaned WAIT (a wait whose SET counterpart no longer executes — the wait
spins forever).  Here the removals are WAITs and BARRIERs only; every
remaining WAIT still has its SET (the event keys with WAITs are all
balanced; the ('0','4','3') SET=3/WAIT=0 asymmetry — pipe-3 sets nobody
waits for — exists in the GENUINE pipeline too and is benign).  Removing a
wait or a barrier lets operations proceed EARLIER, never blocks them.

The actual risk is data races, not hangs: the AIC's FIX-pipe operations
lost their MTE2-completion dependencies (3 event waits + 3 FIX barriers),
so the AIC may read GM/L1 data before the AIV's MTE2 transfers complete —
nondeterministic wrong results, not device lockup.  A correctness-only
device run would therefore fail validation without hanging — but per the
operator's standing condition (sync points removed => no device run) the
lineage stays compile-only until explicitly cleared.

### Follow-up 25 addendum 2: the synchronization gate in the pipeline (2026-11-30)

Per the operator's directive, the static stall analysis is now part of the
editing loop: `optchain.sync_gate(base, candidate)` compares the sync-op
multiset across both sync spellings (hivm.hir pre-lowering, hivm.intr.*
post-lowering) with delta-only semantics (keys the genuine pipeline keeps
unbalanced are judged by the delta, so genuine forms don't
false-positive).

The sequence runs the gate after the compile verdict, for boundaries at or
after the graph-sync-solver step (hivm-cross-core-gss — the pass that
introduces the sync structure):
- **stall** (orphaned-wait potential increased) rejects the edit and feeds
  "fix the edit so every wait keeps its set, or withdraw" back to the
  agent — the same loop as compile failures;
- **removed** (sync ops lost) rejects with the restore-or-withdraw
  message — making the device-clearance condition (no sync removals)
  enforceable at edit time instead of post-hoc;
- **hold** annotates the verify line.

The gate verdicts are recorded per boundary in the sequence entries.
58 tests green (SyncGateTest: hold/removed/stall on hir and intrinsic
pairings).

### Follow-up 25 addendum 3: the gate run retrospectively on the sequential experiment (2026-11-30)

The sync gate replayed over the sequential run's actual bases (each
boundary's chained pre-edit state reconstructed by advancing with the
same reanchor semantics the run used):

| boundary | gate verdict | detail |
|---|---|---|
| s124 | hold | sync-clean |
| s142 | hold | sync-clean |
| **s156** | **removed** | **the edit deleted the 3 PIPE_MTE2 pipe_barriers** |
| s158 | hold | nothing sync-related left to remove on its base |

Final lineage vs genuine@161: **removed**, orphans=0 — the losses are
3x BARRIER(pipe=4) and the matched 3x SET + 3x WAIT of event
(0, 3->4).  No orphaned waits anywhere.

Answers to the operator's questions:
1. **Can the latest edit (s158) cause a stall? No.** Its own gate verdict
   on the accumulated base is hold, and the final lineage carries no
   orphaned waits: the removals are matched SET+WAIT pairs and barriers,
   which let operations run earlier, never block them.  The residual risk
   is data races (device-clearance), not lockups.
2. **The gate, had it been active, would have caught the real offender**:
   s156's hoist-vstas edit deleted the three PIPE_MTE2 barriers — the gate
   would have rejected it with restore-or-withdraw feedback, keeping the
   sequential lineage sync-clean end-to-end.

Operational note: the dev->A5run file transfer corrupted bytes twice
(scp/sha mismatch on a 17 MB sqlite); gzip + sha-verified transfer is now
the required pattern for that link.

### Follow-up 25 addendum 4: the gate learns coupled removals (2026-12-01)

The s156 review showed the gate rejecting a legitimate edit: its rule was
"any sync-op removal => reject".  Two blind spots found and fixed on real
states:

1. **Op coupling**: the s156 edit eliminated the guarded ops themselves
   (the broadcast fills) together with their barriers/flag pairs — the
   "sync dies with its op" pattern.  The gate now maps each hir sync op
   to its guarded device op (nearest preceding for pipe_barrier and
   sync_block_set, nearest following for set_flag/wait_flag and
   sync_block_wait) and classifies a removal as *coupled* iff every
   removed occurrence's guard also lost instances.  Verdicts: stall /
   removed (naked, reject) / coupled (allow, annotate "validate the
   replacement dataflow on device") / hold; stall always wins.  The
   hivm.hir set_flag/wait_flag protocol ops are now parsed (with SSA
   event ids normalized so renames do not false-positive).
2. **Outlined device ops**: in base156 the pipeline had already outlined
   the broadcast fills into always_inline helpers (func.call
   @set_l1_2d_float), so the hir-only guard scan resolved the barriers'
   guard to None.  func.call @name sites now count as guarded device ops
   (declarations excluded).

Retro validation on the real sequential-run states: s124 hold, s142
hold, **s156 coupled** (guarded_ops [call:set_l1_2d_float]), s158 hold;
the object-level lineage-vs-stock audit still correctly reports removed
(intrinsic event syncs) — per-edit acceptance vs device clearance are
different questions and the gate now answers only the first.  67 tests
green.  Commits fc8bca0, 6392934.

### Follow-up 25 addendum 5: the first fully gated sequence run — the measurement kernel (2026-12-01)

seq3 (fresh capture copy, boundaries 124/142/148/152/156, the fixed gate
live in the compile check, 5400s session budgets):

- **s124 ACCEPTED** (gate hold) — object 82bc13bd91eafe6c
- **s142 ACCEPTED** (gate **coupled-removal allowed** — its pipe_barrier
  removal is coupled to the eliminated op; the anti-false-positive fix
  working in production) — object 2ca1dcb40f914b3a
- **s148 ACCEPTED** (gate hold) — object ffcc7409396ae2d1
- **s152 rejected / no candidate** — the agent's first candidate broke IR
  syntax; the second COMPILED but the gate's **stall path fired live**
  (orphaned wait, group [<CUBE>, <PIPE_MTE3>, <PIPE_MTE1>] flag=1) and
  the agent withdrew honestly after exhausting its turns.  The stall
  protection the operator asked for, demonstrated end-to-end.
- **s156 ACCEPTED** (gate hold) — object ffcc7409396ae2d1 (the edit is
  IR-visible but object-neutral; the compiler canonicalizes it away)

**Final lineage: 4 accumulated edits, object ffcc7409396ae2d1**
(divergent vs stock 84f8405ebdb268e7 — the edits' real effect;
finish.o on A5run: ~/aof-sequence/pd1972-seq3/finish.o, sha-verified).

Object-level sync audit of the final snapshot vs the genuine@161
snapshot: verdict "removed" — 3x BARRIER(pipe=4) + the matched 3x SET +
3x WAIT of event (0,3->4); **orphans empty** (no stall possible).  The
removals are the lowering's downstream response to s142's gate-allowed
coupled hir removal — matched pairs, traceable, annotated for device
validation.

Measurement readiness: faithful (per-edit finish-verified), non-stalling
(no orphaned waits anywhere), per-edit sync-gated.  Correctness on
device + performance = pending the operator's explicit authorization:
AOF_BENCH=0 fixture run (VALIDATION: PASS) first, then the interleaved
bench (AOF_M regimes, same-pipeline baseline = the no-edit replay).

### Follow-up 25 addendum 6: the first device measurement of the gated lineage (2026-12-11)

**Both kernels validate and run on the NPU.** The seq3 lineage (4 gated
edits, object ffcc7409396ae2d1) vs stock (84f8405ebdb268e7), M=32,
interleaved npubin swaps inside the Triton cache (5 rounds):

| round | stock ms/iter | candidate ms/iter |
|---|---|---|
| 0 | 0.0172 | 0.0151 |
| 1 | 0.0173 | 0.0186 |
| 2 | 0.0170 | 0.0165 |
| 3 | 0.0192 | 0.0169 |
| 4 | 0.0164 | 0.0149 |
| **median** | **0.0172** | **0.0165** |

Ratio 0.959 — **~4% faster**, no regression tail (worst cand round 0.0186
vs worst stock 0.0192).

The kernel is now fully measurement-ready: faithful (finish-verified),
correct (VALIDATION: PASS on device for BOTH stock and candidate),
non-stalling (the gate's orphan analysis), and faster.

Device debugging the measurement required (all recorded for the toolchain
file):
1. Both NPUs spent days in Alarm health (a 78 GB leak from another
   tenant's process) — recovered on its own; our earlier ERR99999s were
   environmental, not our pipeline (a minimal Triton vec_add failed
   identically while raw torch worked).
2. The Triton compile front-end (bishengir-compile) is broken in this
   environment: the wrapper execs the hybrid build (3f14f9228) which has
   NO Ascend950 target values (0 REGISTER_TARGET(Ascend950) entries at
   that commit; the wheel's 259b7509b has them) and the wrapper never set
   BISHENG_INSTALL_PATH, so the vendor bisheng/llc toolchain never
   resolved.
3. **The decisive find**: `~/.bashrc` exports TRITON_ALWAYS_COMPILE=1 —
   every Triton run recompiled unconditionally and never consulted the
   cache.  With TRITON_ALWAYS_COMPILE=0 the seeded cache entry (the
   donor's metadata_group + the stock/candidate npubin bytes swapped in
   place) loads directly and launches — no working compiler needed.
4. The candidate npubin = the seq3 finish.o (our hivmc path), the stock =
   the validate step-161 identity output — both produced by our own
   verified toolchain, independent of the broken front-end.

### Follow-up 25 addendum 7: the gap survives the latest upstream mcf-dev compiler (2026-12-12)

Task: rebuild bishengir-compile at the latest upstream `feature/mcf-dev`
(4ed3aeee2304, 2026-12-11, the wheel commit 259b7509b is its ancestor),
compile the SAME ttadapter input with the SAME captured flags, and check
whether the agent's optimizations are already performed upstream.

**Build/deploy**: bishengir-compile built from mcf-dev (mold, assertions
off) and sha-verified onto A5run after a chunked transfer (the dev->A5run
link corrupted every large file this week; 4 MB chunks with per-chunk sha
retries are now the standard).  Submodule pins updated for the branch.

**Compile**: the upstream bitcode plumbing still does not feed
--append-bisheng-options/-cce-link-aicore-ll-module into the device link
(the gap persists upstream); worked around with the dedicated
--link-aicore-bitcode plus the CANN 9.3.0 vendor bisheng at
cann-9.3.0/bin/bisheng and the CANN's OWN meta_op.c310.O2.bc files — the
wheel's hybrid/lib bitcodes are llvm-19 and the vendor bisheng (llvm 15)
rejects them ("Invalid llvm module path").  The compile then succeeds:
both lanes link, output 83,240 bytes.

**The comparison** (M=32, interleaved npubin swaps, 5 rounds, all three
binaries validated before benching):

| round | old stock 0.0187 | mcf-dev stock | candidate 0.0178 |
|---|---|---|---|
| 0–4 | 0.0187/0.0169/0.0193/0.0151/0.0210 | **hangs every run** | 0.0188/0.0169/0.0170/0.0178/0.0196 |

- The mcf-dev stock binary is 83,240 bytes — 78 % larger than the old
  stock (46,840) and the agent's candidate (46,632) — the leaner AIV
  shape, the broadcast-fill elimination and the reduced sync structure
  the agent produced are **not present** in the upstream output.
- The mcf-dev stock kernel passes a single-launch validation but **traps
  the AI core under repeated launches** (aicore timeout, EZ9999, 5/5
  bench runs) — an upstream codegen regression (or a dav-c310 flag-set
  interaction) that makes the latest stock unusable for this kernel.
- The candidate remains **~5 % faster than the old stock** in this run
  (0.952), consistent with the first measurement (0.959).

**Claim**: the optimization gap the agent found is still present in the
latest upstream mcf-dev compiler — and the upstream stock does not even
produce a working binary for this kernel from the same input and flags.
The candidate (correct, non-stalling, faster) stands as the better
artifact on every axis.

### Follow-up 25 addendum 8: methodology correction and the structural verdict (2026-12-14)

The operator correctly challenged the mcf-dev comparison: the mcf-dev
stock was produced by a ONE-SHOT bishengir-compile run, while both the
old stock and the candidate are SEQUENTIAL-path artifacts (the chain
replay + hivmc).  Correction applied:

1. **The sequential mcf-dev replay is impossible from the public tree.**
   The mcf-dev bishengir-opt hard-delegates every --target=Ascend950
   invocation to `bishengir-opt-a5` (no a5BinaryAvailable fallback, no
   CMake target in the tree) — the replay dies at chain step 1
   (hacc-append-device-spec) and again at step 3
   (adapt-triton-kernel).  Only the one-shot compile is reproducible
   upstream.

2. **The structural verdict (level-matched, device-independent).**  The
   mcf-dev one-shot handoff (module.hivm.opt.mlir, 86.7 KB) contains
   **24 sync_block + 6 pipe_barrier** — the same sync structure and size
   class as the stock chain handoff at the same IR level (steps 150-158:
   24 sync_block, ~86 KB).  The upstream compiler performs **none of the
   agent's optimizations**; they are pass-boundary edits, not compiler
   behavior.  The gap is confirmed at the IR level.

3. **The old-stock-vs-candidate speedup stands path-consistently**: the
   sequential replay of the UNEDITED chain is byte-identical to the
   capture's original one-shot compile (the identity verdict), so the
   old stock represents both paths simultaneously; the candidate differs
   from it only by the agent's edits.  ~5 % device speedup, both
   validated.

4. **The mcf-dev "hangs on device" claim is softened**: the 83 KB npubin
   was produced through our reconstructed back-end (the CANN llvm-15
   bisheng + the CANN meta bitcodes), not necessarily the upstream's own
   binary pipeline — the trap may be a back-end reconstruction artifact
   as much as an upstream regression.  The size difference (83 KB vs
   47 KB) is likewise back-end-path divergence, not front-end.  What
   stands regardless: the front-end structure is stock-equivalent, the
   agent's shape is absent, and the upstream's own end-to-end path is
   untestable on this box (their Triton front-end wrapper is broken and
   the a5 binary is unavailable).

### Follow-up 25 addendum 9: diff-based editing exercised on a real boundary (2026-12-14)

The seq-era framework commits (f836458..25e21fc) were discovered stranded
on the tla branch and cherry-picked onto main (with integration fixups:
the bench-gate stub signature, and the patch test's diff base now derived
via the same advance_chain call the framework uses).  Then diff-based
editing (the agent submits `candidate.patch`, the framework applies it
via optchain.patching and feeds apply-errors back as repair rounds) ran
on a real PD-1972 boundary:

- work dir aof-work/pd1972-diff1, boundary 124 (convert-arith-to-hivmave),
  the seq3 flags verbatim;
- the agent submitted a 4.3 KB unified diff (vs the ~60 KB full state the
  seq3-era runs re-typed), applied on the FIRST attempt (compile_attempts
  = [True]);
- **ACCEPTED in turns=4** (the same boundary took turns=9 with full-file
  editing in seq3);
- the edit: three provably-dead partial-tile zero-fill `scf.if` blocks
  removed from the AIC k-loop — compiles to the stock object (identity;
  codegen-neutral, unlike seq3's s124 which changed codegen — a different
  edit proposal by the agent, not a framework difference).

The patch flow (diff → apply → verify → gate → ledger with both the patch
and the materialized state) works end-to-end on the real kernel.

### Follow-up 26: the agent's findings integrated as a compiler pass (2026-12-15)

Per the operator's direction — integrate the agent's discoveries into the
compiler itself as optimizations it previously missed — the fix-branch
optimizations were ported to `feature/mcf-dev` (branch
`test/mcf-dev-fix-port`, commits f22dc5f67 and later) and a new pass was
implemented upstream:

**`ave-late-optimize`** (bishengir/lib/Dialect/HIVMAVE/Transforms/
AveLateOptimize.cpp) implements the three compiler-native classes the
agent demonstrated at pass boundaries during the pd1972 gated lineage:

1. **LICM-lite for the lowered hir/AVE region** (the s148 class).  The
   stock pipeline never runs LICM after AVE conversion (the last
   canonicalize is step 141 of 161), and the dialect's missing
   memory-effect modeling makes standard analyses blind.  The pass hoists
   pure ops (arith/affine/memref views) and global-memory loads out of scf
   loops.  GM-load soundness: loads are hoisted only when rooted at an
   input-tensor argument (tt.tensor_kind = 0), the loop's GM write roots
   (argument-level alias partitioning, wildcard for fabricated pointers)
   exclude the load's root, and the loop cannot write GM.  Verified
   against the stock step-148 state: the reinterpret_cast+load pair moves
   to function level exactly as the agent's manual edit did; op counts
   preserved.
2. **Dead outlined-fill-call elimination** (the s124/s156 class), with a
   position-independent soundness rule: a void call to a single-arg
   fill helper is dead iff no user of the written buffer's view closure
   observes it anywhere in the caller (writes-only or pure views pass;
   unknown-semantics users count as reads).  Callee guards: single-block,
   single-arg, no sync_block ops, no GM writes, writes contained to the
   argument and local scratch.  On the pd1972 stock state this rule
   correctly KEEPS the fills (the zero-padded tail rows are consumed by
   the outlined compute calls), which revealed the agent's s124/s142
   removals as M=32-spec-specific semantic judgments rather than sound
   compiler transformations.
3. **Uncalled private-function removal** (the s156 class), cascading the
   function's body.

**Controlled A/B result (compile-only)**: stock oracle state 148 advanced
148->161 through the mcf-dev-fix opt chained (reanchor=False) twice — once
raw, once after a single `-ave-late-optimize` invocation — and compiled by
the capture's hivmc.  Both objects compile: base
e6568163c57a95fa65a42ebec7b2d963... and pass
606342fff34e2681cf318cf05388724c6... — the pass's effect propagates
through the full downstream pipeline into the object.

**Device measurement deferred**: the A5 box is currently unusable for
device work (co-tenant saturation/wedge; even the byte-identical stock
canary hangs).  An auto-retry loop on A5run (oc-tmp/pass_ab_retry.sh)
runs the stock canary every 10 minutes and executes the interleaved
base-vs-pass bench (5 rounds, M=32, plus stock/candidate reference
rounds) as soon as the device recovers.

### Follow-up 26 correction + the compiler-legal path (2026-12-15, later)

Deeper IR analysis revised the s124/s142 verdicts:

- **s142 is sound in general, not spec-specific.**  The agent's edit widened
  the nd2nz transfers from the clamped dynamic extent (ins ?x?, outs
  ?x?x16x8) to the full static fragment (ins 32x16, the full-tile view;
  outs 2x2x16x8), keeping pad_mode = <PadValue> pad_value = 0.0.  The
  fixed-extent CBUF fragment the mmadL1 reads whole is therefore fully
  defined by the DMA for ANY runtime dims, making the three vbrc fills and
  their barriers redundant.  This is the compiler-legal pattern: *when a
  partial-extent DMA feeds a fixed-extent consumer, widen the transfer to
  the full fragment and drop the separate on-device fill*.  It rests on the
  ttadapter's padded-GM-layout contract.  The earlier "M=32-specific"
  judgment applied only to s124.
- **s124 remains unsound in general**: the UB-tile copy can only left-pad,
  and the consumer (outlined vf_1) reads the full static 8x16 unmasked —
  the right-side tail fill is live for partial shapes.  Confirmed by
  reading vf_1's body: scf.for over 8 rows, [1, 16] subviews, no extent
  masking.
- **The pass extension that would make the class automatic**: a paired
  rewrite in ave-late-optimize — detect fill(B) + a partial-extent DMA
  into B + a fixed-extent consumer of B; widen the DMA to the full
  fragment (pad_mode zero, pad_value = the fill's constant); then drop the
  fill (sound because the first touch after the fill is a full-extent
  overwrite).  The current closure-never-read rule correctly refuses the
  un-paired fill removal and would need this predecessor rewrite to fire.

### Follow-up 25 addendum 10: the attribution machinery works; the box is too contended for clean numbers (2026-12-14)

`optchain-attribute` (commits c96e70e, 01c944d, af87a9a, 0c48147, plus the
seq-era cherry-picks it rides on) ran on the seq3 lineage:

- **The prefix machinery is exact**: the five prefixes reconstructed
  stock/e1/e2/e3/e4, and every prefix object compiled to the *expected*
  sha — 84f8405e (stock), 82bc13bd (e1), 2ca1dcb4 (e2), ffcc7409 (e3 = e4,
  the object-neutral s156 edit) — byte-identical to the seq3 per-boundary
  objects.  The replay + finish + capture chain is correct end to end.
- **Two bench runs are noise-contaminated**:
  run 1 (device 0, NPU in Alarm with a 51 GB leak): medians inflated ~4x
  (0.065-0.087 ms) and the identical-bytes e3/e4 rows "differed" by +13.9%
  — physically impossible, pure contention noise;
  run 2 (--npu 1, device OK but the box at load 210 with 230 users): all
  variants flat (0.999-1.008x) at ~0.115 ms — the fixture's host-timed
  30-launch loop is dominated by host-side launch overhead under that
  load, so no variant can differentiate.
- **Follow-up**: re-run the attribution bench when the box is quiet
  (load < ~50); the prefix objects are stable and the command is one
  invocation.  Consider a device-timed fixture variant (npu synchronize
  per iteration or profiler-based timing) as a separate improvement —
  the host-timed methodology is load-sensitive by construction.

### Follow-up 27: the paired widen-and-drop rewrite implemented (2026-12-15, evening)

The compiler-legal s142 class is now automated in ave-late-optimize
(commit b76fb3e6c on test/mcf-dev-fix-port).  The phase
widenPartialDmaOverFill detects:

- a hivm.hir.vbrc zero-fill of a fixed-extent fragment,
- a hivm.hir.nd2nz transferring the clamped dynamic extent into the same
  fragment (typically nested in the tail-case
  scf.if{hivm.unlikely_condition} region),
- the nd2nz's source chain rooted at a reinterpret_cast whose static shape
  exactly covers the fragment's ND extent ([d0*d2, d1*d3]);

and rewrites the nd2nz to the full source view and the full fragment,
dropping the fill.  Because the widened source covers the fragment
exactly, the fill value is irrelevant and the removal is sound for any
runtime dims under the ttadapter padded-GM-layout ABI.

Verification against the stock step-142 state: the pass produces the
agent's exact widened nd2nz forms (ins 32x16 strided<[128,1]>, outs
2x2x16x8 cbuf) with all three vbrc fills removed — the same IR the agent
produced by hand at that boundary.  At the step-148 state the pass fires
both phases (this rewrite plus the LICM-lite hoist).

**Controlled A/B at the 142 boundary (compile-only)**: the oracle-142
chained 142->161 through the mcf-dev-fix opt with and without the pass at
the 142/148 boundaries.  Both handoffs compile: base
e6568163c57a95fa65a42ebec7b2d963 (byte-identical to the previous run's
baseline — the chain replay is deterministic) and pass
20e613c9f9ec92f690e6b23b24bd2981915562f55caf93f89461dffc755e18df (the
pass variant final IR is 14 KB smaller than the baseline's — the s142
shrink propagates through the whole downstream pipeline).

Device validation + 5-round interleaved bench (base vs pass, plus
stock/candidate references) is armed behind the canary auto-retry on A5run
(oc-tmp/retry2.sh -> pass-ab-retry2.log): as soon as the box frees up the
stock canary passes and the bench runs unattended.
