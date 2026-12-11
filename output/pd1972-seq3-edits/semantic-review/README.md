# PD-1972: semantic review of the accepted rewrites

Reviewed 2026-12-12 against the archived accepted lineage. **Verdict: several local transformations have convincing correctness arguments, but the complete candidate is not established as a generally equivalent replacement.** An unreported A-row bounds change and a speculative scalar load are safe only under additional launch/memory assumptions. No differing numerical output has been demonstrated within the recorded fixture's normal input contract.

This review performs finite integer-range and address checks, not an MLIR interpreter run, a formal equivalence check, a fresh compilation or an NPU experiment. [Run the checks](check_ranges.py) with `python3 check_ranges.py`; [saved results](range-check-results.json) record their scope.

| Edit | Assessment |
| --- | --- |
| s124: remove UB zero fill | Sound local dead-store elimination: all 512 destination bytes are overwritten before a read. |
| s142 AIC: full-tile specialization | Range folding and dead-branch deletion are justified by the fixed N/K loop bounds. Extra CTRL writes require the separately stated register/helper assumptions. |
| s142 AIV: simplify column bounds | The actual middle preload starts are 64 and 96; both have width 32. Intended column folding is justified. |
| Accepted s142 AIV: A-row limit 32 becomes 128 | Unreported and not generally equivalent. Harmless for the fixture's active pids 0 and 1; permits out-of-allocation reads on an additional masked row tile. |
| s148: scalar-load hoist | Sound under the fixture's valid, stable scalar allocation. Not justified for arbitrary raw-kernel arguments merely by an input annotation. |
| s156: unused helper/counter deletion | Intended local DCE is reasonable, subject to nonescape and closed-kernel reachability. Recorded object hash is unchanged from s148. |

## What counts as an input?

The archived [fixture](fixture.py) uses the specialization **M=32, N=128, K=128**, float32, tile sizes 16x16x32, `grid=(2,)` and `num_progs=2`. It supplies valid contiguous inputs and a fresh output allocation. In `main`, all four inputs are separately allocated and there is no concurrent mutation. Input-input aliasing would not itself invalidate a scalar hoist if none of that storage is written; fresh output storage is the relevant protection against kernel writes.

There are two distinct claims to assess:

1. **Fixture-contract equivalence:** same fixed dimensions and launch policy, valid input storage, stable scalar, fresh nonoverlapping output, but different element values. The recorded test uses only seed 7 and `atol=rtol=1e-3`; the reasoning below is not restricted to that random seed.
2. **Raw-kernel equivalence:** preserve all defined executions allowed by the original specialized kernel interface, including runtime launch/guard arguments. Those arguments are still runtime values; the IR has no explicit assertion that `num_progs=2`. This broader claim needs extra scrutiny.

Changing constexpr M/N/K is not merely supplying another element value to this captured object. It requires a new capture/compilation and a new bounds analysis. Conversely, the expanded-launch example below keeps M/N/K unchanged.

## Evidence available and missing

The archive stores full accepted modules and transcripts, but later session reads are truncated at 20,000 characters. We have the exact s124 before/after and the exact s142 AIC function before/after. We do **not** have the complete actual sequential-session pre-edit AIV body for s142/s148/s156. Therefore this review does not certify every line in those sessions or invent exact diffs for them.

The [genuine step-142 reference module](s142.genuine-reference.module.mlir) is an unedited pipeline checkpoint. Its [AIV comparison with accepted s142](s142.aiv.reference-comparison.diff) strips indentation and expands affine-map aliases for readability. **It is a reference comparison, not the exact sequential-session diff:** it also includes the earlier s124 fill-call deletion. Both the initial captured input and this genuine reference use the A-row limit 32; accepted s142 uses 128. The complete actual pre-edit AIV state is missing, so the exact moment that discrepancy arose cannot be independently established from that state alone. The discrepancy itself and its persistence are visible in full accepted artifacts.

[Provenance](provenance.json) identifies archive keys and exported hashes. Original modules and agent claims are preserved without correction.

## s124: why removing the zero fill is valid

The [exact edit](../s124.diff) removes one call that fills an `8x16xf32` UB buffer at byte offset 3744. Its callee contains zero broadcasts, masked stores covering those 128 elements and local view/mask construction, without GM accesses or synchronization/control operations.

Let `t = 16*i`, where the enclosing loop has `i = 0,...,7`. The following copy width is:

```text
w = min(t + 16, max(t, 128)) - t
  = 16                         for t in {0,16,...,112}
```

Thus the following UB copy overwrites all eight rows and all 16 columns. The fill and copy destination both cover bytes `[3744,4256)`. The source covers `[3232,3744)`, disjoint from the destination. Between fill and copy there are view operations and the retained FIX-to-VECTOR wait, but no read of the filled values. The first reduction consumer remains after the copy.

At the IR memory/sequencing level, every consumed value is therefore the value copied from the original source, independent of the removed zero. This argument does not depend on floating-point magnitudes or random values, and does not change arithmetic ordering. It assumes the original buffer allocation and HIVM copy ordering are valid; it is not an independent hardware synchronization proof.

The eight-iteration loop is the **N-tile loop**, not the K loop as the agent repeatedly calls it. N128/16 gives eight iterations; K128/32 gives four K tiles.

## s142 AIC: why full-tile folding is valid

The [actual AIC diff](../s142.aic.diff) removes three padding branches and replaces dynamic view chains with full static transfer operands.

For columns, `c=16*n`, `n=0,...,7`, so `c` ranges from 0 to 112. For B rows, the four K-tile starts are 0,32,64,96. In the middle AIC loop, the induction variable is 2 or 3 and the row start is `(iv-1)*32`, namely 32 or 64.

For every reachable pair:

```text
width  = max(0, min(16, min(c+16, max(c,128))-c)) = 16
height = max(0, min(32, min(r+32, max(r,128))-r)) = 32
```

All 32 N/K-tile combinations have full extents. The removed width/height padding guards are false. This proves their bodies unreachable, including their local SET/WAIT/barrier operations; the `hivm.unlikely_condition` annotation alone would not prove that.

The surviving GM views preserve the same offsets and strides `[128,1]`. The full destination view has shape 2x2x16x8 and strides `[256,128,8,1]`, covering exactly the same 512 f32 element offsets as the direct static operand. The removed counter store is overwritten by the next store to the same local alloca without an intervening read or escape.

The added `CTRL[60]=0; CTRL[48]=1` pair is a different change. The existing outer pair already establishes these values. Repeating them is register-value idempotent if called helpers preserve those fields. See the [CTRL investigation](../ctrl-study/README.md) for instruction semantics, the source-version limit and the missing exact vendor-helper audit. This does not establish zero timing effect or complete hardware equivalence.

## AIV bounds: a previously unreported discrepancy

The intended middle-column fold is valid: the actual AIV preload loop uses `iv*32` with `iv=2,3`, so starts are **64 and 96**, both of width 32. The agent's explanation says 32 and 64; that describes the AIC consumption schedule, not this AIV preload expression. The conclusion survives, but its supplied range argument was inaccurate.

More seriously, compare the A-row mask in the [genuine reference](s142.genuine-reference.module.mlir) with [accepted s142](../s142.after.mlir):

```mlir
// Genuine reference, and the earlier accepted s124:
%58 = arith.maxsi %21, %c32 : index
// Accepted s142:
%58 = arith.maxsi %21, %c128 : index
```

`%21` is the row start `pid*16`. This feeds the row count shared by the A-tile loads. It is not the N/K column bound that was being legitimately folded. The changed limit also survives in the archived final LLVM handoff: the A-row `smax` uses 128, whereas the bias/output-row path still uses 32.

For the fixture, pids are 0 and 1. Both limits yield 16 valid rows, eight per AIV subblock, so varying tensor element values cannot expose this discrepancy with that launch policy.

### Expanded-launch counterexample to general validity

Keep M=32, N=128, K=128 and the same allocations, but launch `grid=(3,)` with `num_progs=3`. Consider pid 2, whose row start is 32. At the original Triton level this is a masked-out row tile: A/bias loads and output stores have false row masks. The AIC B-tile addresses remain within the 128x128 B allocation.

| Quantity | Original row limit 32 | Candidate row limit 128 |
| --- | --- | --- |
| Valid A rows in this tile | 0 | 16 |
| Rows per AIV subblock | 0 | 8 |
| Unique A elements requested over four K tiles | 0 | 2,048 |
| A element indices requested | none | 4,096 through 6,143 |
| Allocated A element indices | 0 through 4,095 | 0 through 4,095 |
| Output row count from unchanged mask | 0 | 0 |

The candidate introduces reads beyond A's allocation. This is a concrete address-level counterexample to preserving the original masked-launch behavior, rather than a demonstrated numerical mismatch. **It has not been executed on an NPU.** The conclusion depends on the raw-kernel contract allowing overlaunch/masked rows and on the backend respecting the original zero-size transfers; if the intended accepted contract forbids such launches, that restriction must be explicit. The fixture launcher indeed does not produce this launch.

Therefore this bounds change cannot be accepted as unconditional equivalence merely because the normal two-tile test passes. It should be explained, reverted or covered by an explicitly enforced launch contract before general reuse. No source/candidate was modified by this review.

## s148: hoisting a load needs more than an input annotation

The earlier accepted AIV snapshot reads the scalar inside the active-work guard; [accepted s148](../s148.after.mlir) reads it before the outer loop:

```text
Earlier: for scheduled tile: if active: scalar = load scalar_ptr[0]; use scalar
s148:    scalar = load scalar_ptr[0]; for scheduled tile: if active: use scalar
```

This changes which paths dereference the pointer, and when they do so. The proof obligations are:

- The scalar allocation is valid at every newly executed read, including inactive workers/no-work paths.
- No write through an alias, concurrent writer or required synchronization can change the scalar between the hoisted read and original reads.
- The moved read preserves any target-specific memory ordering requirements.

The fixture's always-valid scalar, fresh output and absence of mutation satisfy the visible data/invariance requirements. Under that contract, reusing the same loaded f32 value does not alter arithmetic or reduction order. This remains a conditional argument, not a whole-target proof.

For a no-work raw launch (`num_progs=0`, nonzero grid), the original guard does not read the scalar, but the candidate does. If that calling contract permits an empty/non-dereferenceable scalar on a no-work path, the hoist introduces an invalid access. This illustrates the missing speculation precondition; it is not a recorded device failure or a fixture input produced by `main`.

The agent cites `tt.tensor_kind=0` as read-only evidence. The [Triton-Ascend issue introducing this attribute](https://gitee.com/ascend/triton-ascend/issues/ICONUC) describes input/output classification for Msprof based on loads/stores. That classification does not itself supply `noalias`, pointer validity on inactive paths or a proof of memory invariance. The inspected compiler's entry-argument cleanup removes this attribute; no stronger invariant contract was established here. [MLIR's load semantics](https://mlir.llvm.org/docs/Dialects/MemRef/#memrefload-memrefloadop) require valid accesses, and its [side-effects/speculation model](https://mlir.llvm.org/docs/Rationale/SideEffectsAndSpeculation/) distinguishes reading memory from being safe to execute speculatively.

Aliasing with output is another proof obligation, but merely proposing `scalar_ptr=out_ptr` is not a valid complete counterexample: this multiblock kernel could already race in the original. This review does not use an already-undefined execution to claim a mismatch.

## s156: dead state and object identity

Deleting a local nonescaping counter whose only reads feed its own increments is sound DCE. Deleting the unused fill routine is also sound for the closed compiled kernel if it has no external references/address-taking and is not an entry. Merely finding no calls in an arbitrary open module would not prove that a public function may be removed.

The accepted module lacks that helper and AIV counter; the AIC counter remains live. Because the complete original AIV body is missing, the claimed nonescape/use list cannot be independently rechecked in full here. The recorded s148 and s156 object hashes are identical (`ffcc7409396ae2d1d3ebaa52e22a66be820dfd3ed2f10403370663077bc550b3`). If those compile records accurately identify the same artifact, s156 changes no machine code in this recorded build. The candidate object bytes themselves are not archived, so this is a recorded identity check, not a new binary comparison.

## What the current acceptance does and does not establish

Compilation success and the synchronization-count gate establish neither memory equivalence nor floating-point equivalence. Passing one fixed-seed, tolerance-based reference check does not exercise overlaunch, inactive-pointer validity, aliasing or exceptional floating-point behavior. The final verdict `divergent` in this archive denotes object divergence from stock; it must not be read as a semantic-difference test.

For the ordinary fixture contract, no examined transformation changes arithmetic order or has yielded a concrete element-value counterexample in this review. Still, the incomplete intermediate evidence and target/library assumptions prevent an unconditional proof of the whole lineage.

Useful follow-up validation would compare stock and candidate on multiple seeds and controlled values at the same specialization: zero/±1 scalar, all-zero inputs, cancellation, large/small magnitudes and subnormals. NaN/infinity tests need an explicit comparison policy, because the current `torch.isclose` call does not treat NaNs as equal. Contract-permitted overlaunch and no-work cases should be checked separately with memory-error detection. Other shapes require their own compilation and bounds audit. These checks are proposed, not run.
