# Evidence for the CAKE / TileFoundry / Hyperloom slides

**Added:** 2026-12-02. **Presentation:** separate three-slide comparison for internal discussion. This block compares documented mechanisms and identifies experiments we could run. It does not report new framework runs or select an implementation direction.

## Reference versions

| Source | Version and inspection boundary |
| --- | --- |
| [CAKE: Compiler-Agent Co-Design for Frontier Kernel Evolution](https://arxiv.org/abs/2608.12629v1) | User-supplied version 1 PDF, 12 August 2026. Relevant sections and the Figure 3 excerpt rechecked. Complete compiler/agent implementation not inspected or executed. |
| [TileFoundry](https://github.com/tile-ai/TileFoundry/tree/178e470fea827d79dad741942d3bcef905adf25a) | Commit `178e470fea827d79dad741942d3bcef905adf25a`. Pinned workflow, runtime contract, analysis specification and campaign report rechecked. Not executed. |
| [Hyperloom](https://github.com/AMD-AGI/Hyperloom/tree/40b68c4b6f5becd51919855d9e9b283fa07f4602) | Commit `40b68c4b6f5becd51919855d9e9b283fa07f4602`. Pinned runtime contract, kernel route contract and TraceLens documentation rechecked. Not executed. |
| [SGLang PR #45295](https://github.com/sgl-project/sglang/pull/45295) | Upstream description, attribution, modifications and testing evidence. Benchmark not reproduced. |

These are the versions underlying the 2026-11-25 approach reviews, not a claim about the latest state of each project. Full claim mappings and URLs are also embedded in the relevant PowerPoint speaker notes.

## Slide 1 — Optimization scope and agent responsibilities

| Visible claim | Primary support | Boundary |
| --- | --- | --- |
| CAKE exposes kernel schedules containing roles, buffers, pipelines and operations. | Paper §2.2 / Figure 3; Appendix B. | Typed CAKE schedule language, not arbitrary captured Ascend MLIR. |
| CAKE supplies checks, localized diagnostics, cost modeling and lowering. | §2.3, §3.1 / Table 1. | Analysis coverage and target calibration are limited. |
| CAKE has a distinct compiler-evolution workflow, validated through corpus tests and human merge gates. | §1, §3.2 / Figure 4, §7. | Changes to CAKE's own compiler environment. |
| TileFoundry supports workload description, analyses, scheduling, implementation, checking and measurement. | [Two-step workflow](https://github.com/tile-ai/TileFoundry/blob/178e470fea827d79dad741942d3bcef905adf25a/docs/tutorial/index.md). | A described workflow, not a measured success rate or universal optimizer. |
| TileFoundry implementations can be separately authored runtime twins. | [Runtime contract, §1](https://github.com/tile-ai/TileFoundry/blob/178e470fea827d79dad741942d3bcef905adf25a/docs/spec/runtime.md). | A handwritten twin's performance is not entirely attributable to TileFoundry lowering. |
| TileFoundry exposes work/traffic/reuse analyses and instruction constraints. | [Analysis specification](https://github.com/tile-ai/TileFoundry/blob/178e470fea827d79dad741942d3bcef905adf25a/docs/spec/analysis.md); workflow's candidate/fact step. | Estimates and feasibility information do not establish the fastest implementation. |
| Hyperloom works across configurations, framework patches and kernels, with controlled experiments and integration. | [Runtime contract](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/docs/conceptual/optimization-loop.md). | End-to-end serving optimization, not a dedicated MLIR rewrite framework. |
| Hyperloom's kernel task is delegated to a selected backend. | [Kernel execution paths](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/docs/reference/kernel-execution-path.md). | Default GEAK and explicit Forge have different behavior. |

The slide's table is our synthesis of these documented boundaries. It is not an original diagram from any one source or a quantitative ranking.

## Slide 2 — Search guidance and acceptance evidence

| Visible material | Primary support | Interpretation limit |
| --- | --- | --- |
| CAKE diagnostics, cost guidance, static gates and runtime checks. | §3.1 / Table 1; §4; §7 / Appendix C. | Incomplete checks and calibrated estimates, not unrestricted equivalence proofs. |
| Three editable CAKE code lines defining `load`, `mma` and `pipe`. | Figure 3, lines 9–11, PDF page 4. | Exact excerpt. It omits the rest of the declarations and is not standalone code or a recorded agent trace. |
| TileFoundry traffic/reuse/footprint/roofline information and output comparisons. | Analysis specification, two-step workflow and runtime contract above. | Static facts guide search; measured performance assesses execution. |
| Faster fused GDN rejected because the cross-CTA exchange lacked race-free scheduled TIR; numerical agreement also differed. | [Qwen campaign, §8 gated-RMSNorm row](https://github.com/tile-ai/TileFoundry/blob/178e470fea827d79dad741942d3bcef905adf25a/examples/qwen3_8_27b_prefill_short-tilelang/BENCH.md#L205-L218). | Campaign report, not our reproduction or a demonstrated general fusion classifier. No speedup number is transferred to Ascend. |
| TraceLens supplies profile breakdowns and related performance analysis. | [TraceLens component documentation](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/docs/components/tracelens.md). | Described AMD workload profiling route. |
| Hyperloom uses controlled admission/review, recorded outcomes and integrated workload checks. | Runtime contract, especially full-stack revalidation and LLM context sections. | Policies are configured and phase-dependent, not unrestricted model authority. |
| Hybrid-attention KV-pool handling is a Hyperloom-credited example outside kernel IR. | SGLang PR #45295 motivation, modifications, tests and attribution. | Human review/writing/testing are explicitly credited. No claim that the agent independently implemented or validated every change. |

There is no cross-tool speedup chart: the examples do not use matched workloads, baselines, hardware or budgets.

## Slide 3 — Experiments to evaluate in AscendNPU-IR

All three comparisons are **our research proposals**, not published Ascend results:

- **Localized feedback:** CAKE supplies the mechanism reference. Compare existing raw-log context with diagnostics tied to the selected IR's operations/resources.
- **Cheap screening:** CAKE cost ranking and TileFoundry analyses supply references. Measure useful findings, false rejection, overhead and device evaluations before claiming resource savings.
- **Recorded search state:** Hyperloom supplies the controller/history reference. Engineer-rejection suppression is our proposed extension, documented in [D06](../../../directions/D06%20-%20Suppressing%20engineer-rejected%20optimization%20candidates.md).

Control cases, shapes, model, budget, compiler, pipeline, checking policy and measurement protocol. A decision to adopt a mechanism requires additional design and experiments. Compiler-source evolution remains separate future scope.

## Related research notes

- [CAKE](../../../research/approaches/CAKE.md)
- [TileFoundry](../../../research/approaches/TileFoundry.md)
- [Hyperloom](../../../research/approaches/Hyperloom.md)

The AscendC/PTO and AscendNPU-IR TileLang backend resources remain linked from the TileFoundry review. They are possible execution/integration routes, not evidence of an existing TileFoundry/Ascend port.
