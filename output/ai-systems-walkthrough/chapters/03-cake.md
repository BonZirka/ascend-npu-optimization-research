# CAKE

CAKE places an agent on the other side of the optimization problem: the agent changes a GPU kernel schedule. Its compiler exposes hardware decisions and feedback that help the agent search. The paper's implementation is distinct from the independent GitHub project named `cake-ir`.

## 1. Fix the mathematical job before changing its schedule

Consider an attention-forward kernel with declared shapes, dtypes, reference outputs and numerical tolerances. The function to compute stays part of the task contract. The search changes how loads, matrix work, storage and synchronization carry it out.

A schedule can answer concrete questions: which warps load data, which perform matrix operations, how many storage stages are available, and when a consumer may use a produced tile. A single high-level attention operation hides those decisions; raw device code also exposes bookkeeping that need not be authored repeatedly.

## 2. Read the paper's schedule fragment as a resource plan

![Original CAKE Figure 3 schedule fragment](../assets/cake-figure3.png)

*Original Figure 3, PDF p.4. This is a schedule-language illustration, not a complete runnable FlashAttention benchmark.*

Follow the named objects rather than trying to read every token at once:

| Lines / object | What this fragment declares | What the agent can reason about |
| --- | --- | --- |
| 4: shared-memory pool | 98,304 bytes of named storage | The storage footprint of this schedule |
| 5: `smem_q` | A 128×128 BF16 view with three stages | Where successive tiles can reside |
| 6: `tmem_acc` | Named FP32 accumulation storage | Where matrix results accumulate |
| 9–10: `load` and `mma` roles | Separate warp roles | Which execution group does which job |
| 11–13: pipeline/barrier | Three-stage synchronization relationship | The producer–consumer handoff |
| 15–23: load and consume blocks | Loads, waits, a fence and matrix operations | The ordering required to consume a ready tile |

These are values from this fragment. They are not recommended settings for every attention kernel. Lowering handles details such as descriptor encodings and barrier phases rather than asking the agent to reproduce them in every candidate. [Paper §2 and Appendix B](https://arxiv.org/abs/2608.12629v1)

## 3. Follow one proposed change

Suppose an agent hypothesizes that a different pipeline depth could overlap memory movement with matrix work more effectively. This is a **constructed search hypothesis**, not a reported winning edit.

```text
Current schedule:
    Three storage stages; declared producer/consumer roles.

Proposed schedule:
    Change pipeline/storage staging coherently.
    Keep the mathematical and numerical task contract.

Questions before running:
    Does the storage fit?
    Are accesses and synchronization supported and consistent?
    Does the schedule compile for this target?

Questions after running:
    Does the result satisfy the fixed checks?
    Does the measured case improve?
```

Increasing depth may consume more memory or reduce occupancy. Reducing depth may expose load latency. The agent needs feedback about the changed schedule, rather than a blanket rule that “more stages are faster.”

## 4. Separate the kernel loop from the compiler loop

![Original CAKE Figure 1 kernel and compiler evolution loops](../assets/cake-figure1.png)

*Original Figure 1, PDF p.2. The two loops change different artifacts.*

In the inner loop, the agent authors schedules using supported constructs. Construction/static feedback rejects supported classes of invalid schedules; estimates and diagnostics guide search; runtime checks and measurements assess survivors.

In the outer loop, recurring missing capabilities or inadequate feedback can motivate a change to **CAKE's own** primitives, lowering, verifier rules or models. That maintenance path includes tests and human merge review. “Compiler evolution” does not mean that each kernel attempt freely rewrites NVIDIA's compiler. [Paper §§3–4 and Appendix A](https://arxiv.org/abs/2608.12629v1)

## 5. Inspect what a successful result establishes

A candidate result includes the schedule and evaluation evidence for a declared target. Winning on one shape is different from building a dispatch family with safe fallbacks across many shapes.

In the paper's matched Flash-KMeans `assign` experiment, three clean-start runs per representation use B200 and an 80-million-token budget. Median best speedup versus tuned FlashML is 1.144× for CAKE IR and 0.928× for direct CUDA/PTX; median active evolution time is 1.89 versus 3.73 hours. These conditions belong with the comparison. They do not establish an Ascend transfer or isolate the effect of every compiler analysis. [Table 2](https://arxiv.org/abs/2608.12629v1)

CAKE's distinctive interface is therefore a schedule the agent can edit plus feedback tied to its decisions. An existing Ascend IR might expose selected facts without requiring the same language; that remains a design question for our work.

Further reading: [detailed local review](../../../research/approaches/CAKE.md), [original paper](https://arxiv.org/abs/2608.12629v1).
