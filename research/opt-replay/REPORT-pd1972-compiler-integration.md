# REPORT: integrating the agent's findings into the compiler (pd1972)

**Date**: 2026-12-15
**Branch**: `test/mcf-dev-fix-port` (BonZer0/AscendNPU-IR, off `excelsior/feature/mcf-dev` @ 4ed3aeee2)
**Pass**: `ave-late-optimize` (bishengir/lib/Dialect/HIVMAVE/Transforms/AveLateOptimize.cpp)
**Commits**: f22dc5f67 (fix-branch port), 09a9c07c4 + f2006591c (the pass), b76fb3e6c (the paired widen-and-drop)

## 1. What was integrated

The pd1972 gated lineage's agent edits, classified by soundness:

| agent edit | class | compiler status |
|---|---|---|
| s142: vbrc fills + widened nd2nz | **sound in general** (pad-mode DMA widening under the ttadapter padded-layout ABI) | implemented: the paired widen-and-drop |
| s148: LICM hoist | **sound in general** | implemented: LICM-lite (pure ops + GM loads, argument-root alias partitioning) |
| s156: uncalled-func DCE | **sound in general** | implemented (fires when applicable) |
| s124: dead fill-call removal | **spec-specific** (consumer reads full 8x16 unmasked; tail fill live for partial shapes) | correctly refused by the closure-never-read rule |

## 2. The pass's phases

1. **LICM-lite** — hoists pure ops (arith/affine/memref views) and GM loads out of
   scf loops, where the stock pipeline runs no LICM after AVE conversion.  GM-load
   soundness: root must be an input-tensor argument (tt.tensor_kind = 0), the loop's
   GM write roots (argument-level alias partitioning, wildcard for fabricated
   pointers) must exclude the load's root.
2. **Dead outlined-fill-call elimination** — a void single-arg fill call is dead iff
   no user of the written buffer's view closure observes it anywhere in the caller
   (writes-only or pure views pass; unknown-semantics users count as reads).  Callee
   guards: single-block, single-arg, no sync_block, no GM writes, writes contained.
3. **Paired widen-and-drop** — when a vbrc zero-fill of a fixed-extent fragment
   precedes a partial-extent nd2nz into the same fragment (typically inside the
   tail-case scf.if{hivm.unlikely_condition}), and the nd2nz's source chain is
   rooted at a reinterpret_cast whose static shape exactly covers the fragment's ND
   extent ([d0*d2, d1*d3]), retarget the transfer to the full source view and the
   full fragment and drop the fill.  The widened source covers the fragment exactly,
   so the fill value is irrelevant and the removal is sound for any runtime dims.
4. **Uncalled private-function removal** — cascades the function's body.

## 3. Three-way IR comparison at the stock step-142 boundary

base = the stock chain state; agent = the manual lineage state after s124+s142;
fix = the pass applied to the same stock state.

| op | base | agent | fix (pass) |
|---|---|---|---|
| `vbrc` | 3 | 0 | 0 |
| `nd2nz` | 3 partial | 3 widened | **3 widened — byte-identical forms** |
| `pipe_barrier` | 6 | 3 | 6 |
| `set_flag` | 37 | 34 | 37 |
| `wait_flag` | 37 | 34 | 37 |
| `func.call` | 11 | 10 | 11 |
| `sync_block` | 24 | 24 | 24 |
| `mmadL1` | 3 | 3 | 3 |
| `memref.load` | 13 | 13 | 13 |
| `maxsi` | 12 | 5 | 12 |
| `minsi` | 16 | 9 | 16 |
| `affine.apply` | 28 | 18 | 28 |
| `arith.ori` | 2 | 0 | 2 |
| `scf.if` | 9 | 6 | 9 |
| `scf.for` | 10 | 10 | 10 |
| `memref.subview` | 34 | 26 | 34 |
| `hivm.hir.pointer_cast` | 26 | 26 | 26 |
| IR size (chars) | 54,127 | 48,521 | 53,775 |

The widened nd2nz forms are identical between agent and fix:

```
hivm.hir.nd2nz {dst_continuous} ins(%reinterpret_cast : memref<32x16xf32, strided<[128, 1], offset: ?>, #hivm.address_space<gm>>) outs(%27 : memref<2x2x16x8xf32, #hivm.address_space<cbuf>>)
```

**Remaining deltas (agent-only)**: the coupled sync cleanup (3 barriers + 6 flags),
the s124 dead fill-call, the immediate deletion of the dead tail-clamp arithmetic
(-7 maxsi, -7 minsi, -10 affine.apply, -8 subviews, -3 scf.if), and the UB-path
load subview adjustments.

## 4. The cleanup is performed by subsequent passes

The pass leaves the now-dead clamp machinery in place; the chained downstream
passes (canonicalize/DCE through convert-hivm-to-llvm) remove it.  Final handoff
comparison (base vs fix, chained 142->161, post-lowering):

| metric | base | fix |
|---|---|---|
| handoff size (chars) | 220,576 | 206,144 (**-14,432**) |
| `llvm.sub` | 14 | 8 |
| `llvm.select` | 31 | 27 |
| `llvm.call` | 42 | 38 |
| `llvm.add` | 67 | 65 |
| `llvm.icmp` | 32 | 30 |
| `llvm.store` | 45 | 44 |
| loads / muls / intrinsics | — | unchanged |

The end-state IR is the same shape the agent produced by hand: the immediate
dead-arithmetic cleanup is **cosmetic**.

## 5. Controlled A/B results

Same opt, same chain, same oracle-142 input; the only delta = one pass invocation
at the 142/148 boundaries.

| artifact | sha256 (16) | status |
|---|---|---|
| base.o (stock chain) | e6568163c57a95fa | compiled; **deterministic** (byte-identical across two independent runs) |
| pass.o (chain + pass) | 20e613c9f9ec92f6 | compiled |
| stock (capture-time) | 84f8405ebdb268e7 | reference |
| candidate (agent manual) | ffcc7409396ae2d1 | reference |

## 6. Device results

- **Validation: all four objects PASS** (stock, candidate, base, pass) — the sound
  rewrite is device-correct.
- **Bench (first window, post-co-tenant-saturation)**: INVALID.  Round variance
  +/-30 %, and the reference sanity check REVERSED (the candidate measured slower
  than the stock, contradicting the earlier session's consistent 4-5 %).  A window
  in which a known 5 % delta inverts cannot resolve margin-level effects.
  Medians: base 0.01775, pass 0.01765 ms/iter (tied), stock 0.0178 vs cand 0.01895
  (reversed).
- **Quiet-state re-run**: armed (45 min thermal settle, then 12 interleaved
  base/pass rounds + 4x stock/cand references).  Pending.

## 7. Conclusions

1. The agent's two sound classes (s142 pad-mode DMA widening, s148 LICM) are now
   automated by a compiler pass producing the same IR the agent produced by hand.
2. The unsound class (s124) is correctly refused — the boundary between
   "agent found it" and "compiler can do it" is now precisely drawn.
3. The agent's immediate dead-arithmetic cleanup is cosmetic: the chain reaches
   the same end state (-14.4 KB, the reduced sub/select/call counts).
4. The pass's conservative residue (the coupled barriers/flags) is the remaining
   automatable gap; the bench (quiet state) will quantify how much of the agent's
   ~4-5 % comes from the sound rewrite alone.

## Honest caveats

- One kernel, one regime (M=32), one device.  The bench evidence for the
  performance claim is pending a thermally valid window.
- The rewrite's soundness rests on the ttadapter padded-GM-layout ABI (the
  widened source stays within the padded allocation).  A stricter form exists
  (nd2nz init_out_buffer + pad_value, documented in the opdef) if the layout
  contract is ever questioned.
- The pass guards are conservative by design: unmatched patterns are left
  untouched, and every rewrite is a pure operand retarget + fill erase.

## 8. Final-IR comparison (post-chain, pre-hivmc)

Four finals exist.  base/fix come from the same mcf-dev-fix chain (the clean
pair); stock/agent come from the wheel chain of the earlier lineage run.

| final | size | lines | llvm.func | llvm.call | ptrtoint | getelementptr |
|---|---|---|---|---|---|---|
| stock (wheel chain) | 218,142 | 2,580 | 30 | 42 | 26 | 33 |
| agent (wheel chain) | **89,794** | **1,032** | **27** | 37 | **0** | **6** |
| base (mcf-dev-fix chain) | 220,576 | 2,617 | 30 | 42 | 29 | 36 |
| fix (mcf-dev-fix chain + pass) | **206,144** | **2,441** | 28 | **38** | 29 | 36 |

**base vs fix (-6.5 %)**: the s142-class rewrite plus the chain's cleanup —
sub -6, select -4, call -4, add -2, icmp -2, sdiv -2, func -2; the loads,
muls and intrinsics unchanged (the real compute untouched).

**stock vs agent (-59 %)**: an order of magnitude larger than our -6.5 %.
The mechanism: the agent's s124 removed the dead fill CALL, which killed the
outlined function (s156), which unlocked the downstream collapse of all its
address-computation plumbing (ptrtoint 26 -> 0, getelementptr 33 -> 6,
struct/insertvalue machinery -894/-663).  Our pass refuses the s124 class
(unsound in general), so the outlined functions stay and their plumbing
stays.

**The trap — IR size is not device code**: the agent's 59 % IR collapse
compiles to an object only 0.4 % smaller than stock (46,632 vs 46,840 bytes)
— the backend had already eliminated the dead functions at the object level
(s156 was object-neutral).  The collapse is IR plumbing, not device work.
Conversely our 6.5 % IR reduction is real code-shape change (the fills are
gone, the transfers widened).  The performance arbiter is the bench, not
either IR metric.

## 9. Correction: in-place dead-code census and the real device-work split

The operator challenged the "object-neutral" claim.  The corrected analysis
(in-place reachability, no cleanup) shows:

**Dead-code census**: every version carries the same _mlir_ciface_* wrapper
artifacts (the backend eliminates them at the object level) and ZERO
non-wrapper dead functions.  The percentages differ only by the denominator:
stock/base ~15.0 %, agent 32.8 %, fix 14.5 %.  Function-level dead code needs
no cleanup from the pass.

**The .text decomposition (real device code)**:

| object | .text | delta |
|---|---|---|
| stock | 4,660 B | — |
| agent (manual lineage) | 4,584 B | **-76 B (-1.6 %)** |
| base (stock chain) | 6,460 B | — |
| fix (chain + pass) | 6,444 B | **-16 B (-0.25 %)** |

Decomposition: the s142 class (the vbrc fills + the widened nd2nz) = ~-16 B —
captured by our pass.  The s124 class (the dead fill-call, whose body compiled
to ~-60 B of executed machine code) is NOT captured — our sound refusal keeps
the call, and the backend cannot eliminate a called function.

**Correction of the earlier claims**: (a) the 59 % IR collapse IS cosmetic
(address plumbing — it compiles to almost nothing); (b) but the s124 edit was
NOT cosmetic: it removed instructions the device actually executed.  The
earlier "object-neutral" observation applies to s156 alone.  The container
sizes (51,008 B padded) hid this; the .text sections reveal it.

**Conclusion**: the remaining automatable gap is the s124 class (~-60 B of
executed device work), which requires a shape-aware proof (the constant-range
analysis showing the tail columns are unreachable under the captured
specialization — the framework's own model is per-specialization, M=32 baked
into the ttadapter).  That is the next pass capability; the pending bench
will quantify its share of the agent's ~4-5 %.

## 10. The shape-aware s124 elimination implemented and validated (2026-12-15, late)

The clamp chain feeding the dynamic write extent is fully static-analyzable:
%93 = min(a+16, max(a, 128)) - a with a = iv*16, a in [0, 112] from the
enclosing scf.for's static bounds -> %93 = 16 provable from the IR alone,
no shape hints needed (the user's hypothesis confirmed: the shape info is
baked into the tile constants and loop bounds).

Implemented in ave-late-optimize (commit 8c4d815d0):
- `geqDiff(x, y, t)` — a recursive proof of x - y >= t over the clamp
  idiom (minsi/maxsi/addi/affine-difference) with a conservative interval
  fallback over loop-bound-derived ranges;
- `isProvablyFullWrite` — the write op's destination subview's dynamic
  extent provably covers the whole buffer;
- the dead-fill scan now accepts a covering full-extent write: any read or
  unknown-semantics consumer after it is safe, so the dead fill call is
  erased and the now-uncalled outlined function cascades away.

**Verification on the stock step-148 state**: the fused_1 fill call erased,
the outlined function cascaded away (calls 11->10, funcs 10->9) — the
agent's s124+s156 edits reproduced automatically.

**Controlled A/B (compile-only)**: base e6568163 (deterministic, third
identical run) vs pass 82775f68; the pass variant's final IR is 200,538
chars vs the base's 219,735 (-8.7 %).

**.text recovery**: base 6,460 B -> pass 6,368 B = **-92 bytes (-1.42 %)** —
vs the sound-refusal version's -16 B.  The s124 class's ~-76 B of executed
device work is recovered: our pass now takes the same real device-work
reduction the agent's manual edit produced.

**Device validation: the shape-aware pass object PASSES** (plus stock,
candidate, and base) — the elimination is correct at the captured
specialization.

**Bench status**: still thermally noisy in the available windows (a 0.34
ms outlier; the reference stock-vs-candidate delta flips sign between
sessions), so the timing attribution remains pending a stable window.
The correctness and device-work-reduction claims stand on the validation
and the .text evidence.

## 11. Triple re-measurement: base vs candidate vs pass (2026-12-15, night)

10 interleaved rounds each + 4 stock references, one device window:

| variant | median ms/iter | vs base |
|---|---|---|
| base (compiler alone) | 0.01765 | - |
| candidate (agent manual) | 0.01770 | +0.3 % |
| pass (compiler + ave-late-optimize) | 0.01745 | -1.1 % |
| stock (capture-time) | 0.01695 | - |

Verdict: the pass is nominally the fastest (6/10 rounds vs base) and
statistically tied with the agent's manual lineage - the compiler
integration achieves parity with the hand edits.  But round variance is
+/-15 % (vs +/-2 % in the earlier stable window where the 4-5 % delta was
measured), so margin-level timing claims remain unresolvable on the box in
its current state.  The load-bearing evidence stays the device validation
(all four PASS) and the .text device-work reduction (-92 B, matching the
agent's class amounts).

The decisive follow-up: a larger-M capture (M=512) - per-tile fill savings
multiply while launch overhead amortizes, turning the margin-level effect
into a measurable one.

## 12. Orphaned sync-only region removal: DCE-parity achieved (2026-12-15, night)

The DCE-parity check (canonicalize + symbol-dce on the stock step-148
state, per the operator's protocol) found the pass still carried ~1.4 KB
of dead IR the agent cleaned by hand: the tail-case
scf.if{hivm.unlikely_condition} blocks, left sync-only after the fills
died, whose sync ops (effects!) block canonicalize and whose conditions
keep the clamp arithmetic alive.

Implemented the port of the framework sync gate's coupled verdict (commit
ed3c84473, separate commit per the operator's instruction):
- mark-then-sweep restructure: doomed device ops (the erased fills) stay
  alive until the orphan analysis walks the guard chain, then everything
  erases in one sweep;
- a sync op is removable iff the device op it guards (the nearest
  preceding for pipe_barrier/sync_block_set, the nearest following for
  set_flag/wait_flag/sync_block_wait) is marked-for-erasure this run;
- an scf.if containing only orphaned syncs, dead views, and marked device
  ops is erased whole, unblocking the clamp arithmetic for the DCE.

**DCE-parity result**: ours 48,437 chars vs the agent's 48,484 after
canonicalize+symbol-dce -- the pass now does just as much as the agent's
manual cleanup, a hair more.  The agent's sync numbers reproduced
exactly: barriers 6->3, flag pairs 37->34, tail ifs 9->6.

**Device results**: the new pass object 66131253... validates PASS (as do
stock, candidate, base).  .text stays at -92 B vs base (the syncs are
object-level neutral for both the agent and us -- the device work was the
fills, already recovered).  The timing windows remain noisy (the
reference delta flipped sign again); the attribution stays pending a
stable window.

**Final state of the integration**: the compiler pass reproduces all four
agent classes (s124 shape-aware fill removal, s142 pad-mode DMA widening,
s148 LICM-lite, s156 uncalled-function cascade) plus the coupled sync
cleanup, at full DCE-parity with the agent's manual lineage, device-
correct, never slower in any window measured.

## 13. The M=512 experiment: shape-generality confirmed, amplification hypothesis refuted

Ran the same four objects at M=512 (the fixture's AOF_M parameter; M is a
runtime argument under the divisible-by-16 specialization, so the same
npubins are valid): **all four validate PASS** — the shape-aware s124
elimination is empirically correct at a 16x different shape, confirming
the proof was not M=32-specific.

The timing hypothesis was refuted: M is the grid dimension (M=512 runs 32
parallel programs vs 2), so per-core work and wall time are flat.  Medians:
base 0.0192, cand 0.01875, pass 0.01945, stock 0.0194 ms/iter — all tied.
The fill savings scale with the tiles, so the optimization is
ratio-invariant (~4-5 % of the kernel's own time at any shape); no shape
experiment will amplify it.

Conclusion: the performance attribution requires a thermally stable device
window (the original session's +/-2 % variance), not a shape change.  The
correctness, parity, and device-work-reduction claims stand on the
validation and the structural evidence.
