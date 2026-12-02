// Source-backed comparison block. All text, code and tables remain editable.
const C='https://arxiv.org/abs/2608.12629v1';
const T='https://github.com/tile-ai/TileFoundry/blob/178e470fea827d79dad741942d3bcef905adf25a/';
const H='https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/';
const R={
 cake:C,
 workflow:T+'docs/tutorial/index.md',
 runtime:T+'docs/spec/runtime.md',
 analysis:T+'docs/spec/analysis.md',
 campaign:T+'examples/qwen3_8_27b_prefill_short-tilelang/BENCH.md#L205-L218',
 loop:H+'docs/conceptual/optimization-loop.md',
 kernel:H+'docs/reference/kernel-execution-path.md',
 trace:H+'docs/components/tracelens.md',
 pr:'https://github.com/sgl-project/sglang/pull/45295'
};

export function addApproachComparisonSlides({slide,t,tbl,foot,bar,P}){
 {
  const notes=`Comparison of the reviewed approaches, not a ranking or a claim of Ascend compatibility. Repository claims describe the pinned snapshots reviewed on 2026-11-25. Paper claims describe CAKE version 1. None of these experiments has been reproduced by us.

CLAIM MAP
CAKE column: §2.2 and Figure 3 establish agent-authored typed schedules with resources, roles, pipelines and operations. §2.3 describes lowering to CUDA/PTX. §3.1/Table 1 establishes checks, localized diagnostics, a cost model and hints. §3.2/Figure 4 establishes a separate compiler-harness evolution workflow. §1 and §7 explicitly retain human merge gates and corpus validation. Compiler evolution here means changes to CAKE's own IR/compiler environment, not automatically changing NVIDIA's compiler or AscendNPU-IR.

TileFoundry column: the two-step tutorial explicitly separates authored HIR, analysis, scheduling/finalization, implementation, checking and measurement. Runtime specification §1 distinguishes compiled and handwritten twins. Thus the agent can develop an implementation through the supported tools and may author a separate runtime twin. The analysis specification supplies work/memory/roofline/performance families. The documented loop does not require compiler-source evolution; this is a boundary of this reviewed workflow, not a claim that the project never develops its compiler.

Hyperloom column: runtime-loop documentation describes configuration and patch actions, profiles, policy-controlled execution and full-stack revalidation. The kernel execution contract distinguishes the default GEAK whole-phase route from the explicit Forge route. Kernel representation and internal agent behavior depend on the backend. The result is an integrated workload configuration/code/kernel combination, not necessarily a compiler-IR finding.

Shared interpretation: successful implementation or serving optimization alone does not establish a reusable missing Ascend transformation. That requires follow-up attribution and applicability evidence.`;
  const s=slide('Optimization scope and agent responsibilities',notes,
   `CAKE §§1–3, Figures 1/3/4, §7: ${R.cake}\nTileFoundry workflow: ${R.workflow}\nTileFoundry runtime §1: ${R.runtime}\nTileFoundry analysis families: ${R.analysis}\nHyperloom runtime contract: ${R.loop}\nHyperloom kernel routes: ${R.kernel}`);
  tbl(s,[
   ['','CAKE','TileFoundry','Hyperloom'],
   ['Scope','Kernel schedules, plus a separate\ncompiler-evolution workflow','Kernel and model\nimplementations','Serving workload: configuration,\nframework code and kernels'],
   ['Agent edits','CAKE IR: roles, buffers,\npipelines and operations','HIR, schedules and\nimplementation code','Configurations and patches;\nkernel tasks via a backend'],
   ['System support','Schedule checks, diagnostics,\ncost model and lowering','Work/traffic/reuse analyses,\ninstruction constraints and tooling','Profiling, controlled actions,\nexperiments and integration'],
   ['Output','Evaluated schedules;\nvalidated tooling changes','Checked, measured\nworkload implementation','Measured configuration/code/kernel\ncombination in the workload']
  ],[240,413,414,413],174,[60,120,130,130,110],24);
  t(s,'Compiler evolution scope',"CAKE's compiler evolution updates its own IR, analyses and lowering, with corpus tests and human merge gates.",60,756,1480,70,{size:25,bg:P.pale,middle:true,pad:12});
  foot(s,'Sources: CAKE §§2–3, 7 · TileFoundry workflow/runtime/analysis · Hyperloom runtime and kernel contracts');
 }
 {
  const notes=`The three columns compare guidance and checks, not equal workloads or equal measured speedups. No performance ranking is implied.

CAKE GUIDANCE AND CHECKS: §2.2/Figure 3 makes roles, resources and stages explicit. §3.1/Table 1 distinguishes static blocking checks, performance reports, advisory hints and execution-based numerical validation. §4 describes screening before GPU evaluation. §7/Appendix C states that coverage is incomplete and device evaluation remains ground truth. The displayed three code lines are transcribed from Figure 3 lines 9–11. They are a schedule fragment, not a standalone runnable example or an observed agent trace. Barrier and memory declarations omitted from the excerpt remain necessary in the full example.

TILEFOUNDRY GUIDANCE AND CHECKS: the analysis specification defines work, memory, roofline and modeled performance outputs; estimates are not measurements. The two-step workflow and runtime comparison contract require checking agreement and measuring the implementation. BENCH.md §8's gated-RMSNorm/GDN row records a faster fused variant rejected because the two-CTA exchange could not be represented as race-free scheduled TIR. The record also reports 1-ULP differences from the stated formula. This is a campaign report, not a reproduced measurement or proof of a general automatic fusion classifier. No numerical speedup is plotted here.

HYPERLOOM GUIDANCE AND CHECKS: TraceLens documentation describes hierarchical trace breakdowns, roofline metrics and communication analysis. The runtime contract reconstructs context from recorded state, routes structured actions through admission/Critic rules, and revalidates the full integrated stack after KEEP. The displayed case is SGLang PR #45295. Its motivation identifies a single KV pool for mixed sliding-window/full-attention models; the patch changes detection and pool handling. The PR credits Hyperloom discovery and explicitly records human review, writing and testing. It contains workload-specific tests and backend exceptions. We have checked the report, not reproduced its benchmark. This is a framework/memory-handling example outside kernel IR.

Interpretation: all three retain empirical evaluation. The visible footer is not a claim of unrestricted semantic equivalence or automatic correctness proof.`;
  const s=slide('Search guidance and acceptance evidence',notes,
   `CAKE §2.2/Figure 3, §3.1/Table 1, §§4/7 and Appendix C: ${R.cake}\nTileFoundry analysis: ${R.analysis}\nTileFoundry workflow/checking: ${R.workflow}\nTileFoundry comparison contract: ${R.runtime}\nTileFoundry rejected GDN fusion, §8: ${R.campaign}\nHyperloom TraceLens: ${R.trace}\nHyperloom context and integration: ${R.loop}\nSGLang hybrid-SWA case, motivation/tests: ${R.pr}`);
  const columns=[
   {name:'CAKE',x:60,guide:'Resource/role/stage diagnostics,\nmodeled bottlenecks and hints.',check:'Static gates, then output tests\nand on-device evaluation.'},
   {name:'TileFoundry',x:565,guide:'Traffic, reuse and footprint facts,\nroofline bounds and instruction\nconstraints.',check:'Reference/twin output comparisons,\nthen measured performance.'},
   {name:'Hyperloom',x:1070,guide:'TraceLens profiles, recorded\noutcomes and failure reports.',check:'Controller admission and Critic review,\nthen integrated workload accuracy\nand performance checks.'}
  ];
  for(const c of columns){
   t(s,c.name+' heading',c.name,c.x,170,470,46,{size:33,bold:true,color:P.blue});
   t(s,c.name+' guidance label','GUIDANCE',c.x,248,470,30,{size:20,bold:true,color:P.muted});
   t(s,c.name+' guidance',c.guide,c.x,288,470,110,{size:25});
   t(s,c.name+' check label','CHECKS',c.x,420,470,30,{size:20,bold:true,color:P.muted});
   t(s,c.name+' checks',c.check,c.x,460,470,106,{size:25});
   t(s,c.name+' example label',c.name==='CAKE'?'SCHEDULE FRAGMENT · FIGURE 3':'REPORTED EXAMPLE',c.x,592,470,30,{size:20,bold:true,color:P.muted});
  }
  t(s,'CAKE Figure 3 excerpt','load = lm.role(warps=[0])\nmma = lm.role(warps=[1])\npipe = lm.pipeline(stages=3)',60,636,470,112,{size:23,mono:true});
  t(s,'TileFoundry rejected fusion','Fused GDN was faster, but rejected:\nno race-free scheduled TIR for the\ncross-CTA exchange, plus a\nnumerical mismatch.',565,636,470,142,{size:24});
  t(s,'Hyperloom reported case','Hybrid-attention KV pools:\nSGLang PR #45295 changes memory\nhandling outside kernel IR.\nDiscovery credited to Hyperloom.',1070,636,470,142,{size:24});
  bar(s,60,804,1480);
  foot(s,'Sources: CAKE Fig. 3 / Table 1 · TileFoundry analyses / GDN campaign §8 · Hyperloom runtime / SGLang #45295');
 }
 {
  const notes=`PROPOSED ASCEND STUDIES, NOT RESULTS. The references establish the existence of mechanisms. They do not demonstrate that adapting those mechanisms improves our framework or reduces NPU time or expert effort.

Localized-feedback comparison: CAKE §3.1/Table 1 ties diagnostic categories to declared program contracts. Our proposed adaptation compares existing direct IR editing and raw logs against diagnostics tied to relevant IR operations/resources. First determine what the deployed Ascend compiler already exposes. Do not imply a new IR is required.

Cheap-screening comparison: TileFoundry's analysis specification exposes traffic, footprint, reuse and roofline facts, while CAKE §§3.1/4 describes static gates and cost ranking before GPU evaluation. Our proposed study measures checked useful findings, false rejection, analysis/model overhead and actual device runs. A static metric or cost-model prediction is not a demonstrated runtime improvement. Ascend target calibration and stage compatibility remain open.

Recorded-state comparison: Hyperloom's runtime context is rebuilt from persisted mission/state and includes tools for outcomes/failures; integration remains controller-owned. Our proposed adaptation adds experiment history and engineer-reviewed rejection information to the next search task. Engineer rejection masking is our research direction, not a claim that Hyperloom implements our desired policy. Compare repeated dead ends, useful findings and review effort under matched cases and budgets.

Control the workload/shape distribution, model, budget, compiler build, baseline pipeline, correctness policy and measurement protocol. Record each component's collection and execution cost. Tests of yield or review savings require an explicit evaluation design; they are not consequences of adopting more agents.

Compiler-source evolution is separate future scope. CAKE §3.2/Figure 4 motivates studying it, but the current experiment keeps compiler source fixed. Related open work: questions/Q06, Q08, Q09, Q10 and directions/D06. These internal IDs are deliberately kept out of visible slide copy.`;
  const s=slide('Experiments to evaluate in AscendNPU-IR',notes,
   `Reference mechanisms, not evidence of Ascend benefit:\nCAKE §3.1/Table 1, §3.2/Figure 4 and §4: ${R.cake}\nTileFoundry analysis families and limits: ${R.analysis}\nHyperloom persisted context/outcomes and controller: ${R.loop}\nLocal research: research/approaches/{CAKE,TileFoundry,Hyperloom}.md\nEngineer-rejected candidate suppression: directions/D06 - Suppressing engineer-rejected optimization candidates.md`);
  t(s,'Study status','Proposed comparisons against our direct IR-editing baseline',60,174,1480,48,{size:30,color:P.blue});
  tbl(s,[
   ['Mechanism','Starting reference','Controlled comparison'],
   ['Localized feedback','CAKE diagnostics','Same kernel, model and budget. Raw compiler logs versus\ndiagnostics tied to IR operations and resources.'],
   ['Cheap screening','TileFoundry analyses\nand CAKE cost ranking','Direct search versus added traffic/lifetime facts. Track useful\nfindings, false rejection, overhead and device evaluations.'],
   ['Recorded search state','Hyperloom runtime\nand outcome history','Search with/without prior failures and review rejections.\nTrack repeated dead ends, useful findings and review effort.']
  ],[330,310,840],250,[58,132,148,148],25);
  t(s,'Future compiler evolution scope','Future scope: compiler-source evolution needs a separate experiment and validation plan.',60,770,1480,64,{size:25,bg:P.pale,middle:true,pad:12});
  foot(s,'Mechanism sources: CAKE §3 / Table 1 · TileFoundry analysis contract · Hyperloom persisted context and outcomes');
 }
}
