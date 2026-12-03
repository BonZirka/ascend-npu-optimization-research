const R={
 hetero:'https://arxiv.org/abs/2507.19635v1',
 flow:'https://arxiv.org/abs/2605.13647v1',
 jit:'https://arxiv.org/abs/2605.21470v2',
 pro:'https://arxiv.org/abs/2611.00628v1',
 cake:'https://arxiv.org/abs/2608.12629v1',
 hyper:'https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/docs/conceptual/optimization-loop.md',
 kernel:'https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/docs/reference/kernel-execution-path.md',
 forge:'https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/scoring.py',
 trt:'https://docs.nvidia.com/deeplearning/tensorrt/latest/performance/fusion-catalog.html',
 mtrt:'https://github.com/NVIDIA/TensorRT-Incubator/blob/e5b2b59572155f4259cf8bc8a9d220600f054949/mlir-tensorrt/README.md',
 inductor:'https://github.com/pytorch/pytorch/blob/caed88e4045a5c647c9e09505bfa7bbb08137f5b/torch/_inductor/scheduler.py',
 pytorch:'https://docs.pytorch.org/assets/pytorch2-2.pdf',
 cutlass:'https://docs.nvidia.com/cutlass/4.8.1/media/docs/operators/overview.html',
 tiles:'https://www.tilert.ai/blog/speed-as-the-next-scaling-law.html',
 tilert:'https://github.com/tile-ai/TileRT/blob/0ea19371f120977761bfa0cf6a2d08415d8fce0e/README.md',
 pd:'https://www.tilert.ai/blog/tilert-vllm-disaggregation.html',
 boundaries:'https://arxiv.org/abs/2610.35336v1'
};

export function addSlides({slide,text,rule,footer,node,arrow,point,table,sub,chart,P}){
  {
    const s=slide('AI performance across the stack',
      'AI performance can be optimized at several levels. We can change how an agent organizes its work, use agents to search for better implementations, and change how those implementations execute on hardware. This introduction follows that order. The categories describe different optimization objects, not a maturity ranking or one shared implementation.',[],true);
    text(s,'Cover title','AI performance\nacross the stack',64,136,1472,216,{size:76,bold:true,color:'#FFFFFF'});
    text(s,'Cover subtitle','Workflow compilation, agent-assisted optimization\nand cross-layer execution',64,412,1400,110,{size:35,color:'#DCE7F4'});
    text(s,'Cover context','Internal technical discussion',64,712,1200,46,{size:24,color:'#DCE7F4'});
  }
  {
    const s=slide('Three optimization objects',
      'The first question concerns the execution of an agent program. The second concerns a system using an agent to search implementations. The third concerns execution of those implementations on hardware. A workflow compiler can optimize the harness itself, while an agent inside a harness can optimize kernels. Keep these roles distinct throughout the talk.',[R.hetero,R.flow,R.cake,R.hyper,R.tiles]);
    table(s,[
      ['Object','Decisions exposed','Outcome to evaluate'],
      ['Agent workflow','Model calls, tool dependencies,\nconfiguration and placement','Task success, response time\nand model/tool cost'],
      ['Optimization process','Candidate edits, experiments,\nfeedback and retained evidence','Useful checked findings\nfor the investigation budget'],
      ['Device execution','Operator boundaries, tile schedules,\nresource use and communication','Compiled workload latency\nand aggregate throughput']
    ],[315,615,542],214,[62,144,144,144],26);
    text(s,'Reading order','Workflow optimization comes first. Agent-assisted search follows. Execution and fusion complete the picture.',64,732,1472,65,{size:27});
    footer(s,'Examples: Stanford/Gimlet, FlowCompile, CAKE, Hyperloom and TileRT');
  }
  {
    const s=slide('Agent workflows as programs',
      'An agent workflow includes model inference, tool calls, state and control flow. Stanford and Gimlet propose encoding tasks as MLIR operations/subgraphs, then exposing lower levels such as prefill/decode and expert/tensor parallelism for heterogeneous placement. The left excerpt follows Figure 7 and is illustrative MLIR-like syntax, not a runnable generic MLIR module. The figure is an architectural illustration. Section 5 combines empirical inputs and roofline modeling in a preliminary study; comprehensive validation was still underway.',[R.hetero+' (section 4.2, Figure 7, PDF p.16; section 5)']);
    text(s,'Graph premise','Explicit tasks and dependencies give a planner something to optimize',64,166,1472,60,{size:29,color:P.blue});
    text(s,'Source graph label','Agent-level representation',64,250,700,45,{size:29,bold:true});
    text(s,'Figure 7 excerpt','agent.graph {\n  %ctx = memory.load(%query)\n  %a = llm.call(%ctx)\n  %b = tool.invoke(search, %a)\n  %c = tool.invoke(calculator, %b)\n  memory.store(%c)\n}',64,314,730,332,{size:25,mono:true,fill:P.tint,pad:20});
    text(s,'Decomposition label','Expose model execution detail',884,250,652,45,{size:29,bold:true});
    const model=node(s,'LLM invocation',974,324,470,82);
    const pre=node(s,'Prefill',884,492,280,82);
    const dec=node(s,'Decode',1256,492,280,82);
    arrow(s,model,pre,{kind:'elbow',fromSide:'bottom',toSide:'top'});
    arrow(s,model,dec,{kind:'elbow',fromSide:'bottom',toSide:'top'});
    text(s,'Placement context','Placement can account for different\ncompute, memory and communication needs.',884,610,652,97,{size:27});
    text(s,'Representation evidence limit','Stanford/Gimlet proposal with preliminary, partly modeled evaluation',64,742,1472,50,{size:25,color:P.amber});
    footer(s,'Source: Asgar, Nguyen and Katti (2025), Figure 7 and §§4–5');
  }
  {
    const s=slide('FlowCompile: configuration before deployment',
      'FlowCompile is joint UMass Amherst, MIT and MIT-IBM Watson AI Lab work. It searches model assignments, reasoning budgets and optional stages of a structured workflow. Reference traces and judge-filtered examples support sub-agent profiles. A structure-aware proxy composes accuracy/latency estimates and the compiler retains a Pareto set. Deployment selects among configurations instead of rerunning the full search. Compilation produces a configuration artifact. Model/budget changes can change answers, so this is explicitly a quality-performance trade-off. Figure 1 and section 3 describe the method.',[R.flow+' (Figure 1, §§3–4)']);
    text(s,'FlowCompile inputs','Input: workflow graph, profiling data and model/budget choices',64,170,1472,60,{size:29,color:P.blue});
    const labels=['Profile\nsub-agents','Compose\nworkflow estimates','Search\nconfigurations','Select at\ndeployment'];
    const xs=[64,454,844,1234];
    const ns=labels.map((v,i)=>node(s,v,xs[i],292,302,120,{size:28}));
    for(let i=0;i<3;i++)arrow(s,ns[i],ns[i+1]);
    ['Measured component\naccuracy and latency','Approximate graph-aware\nperformance model','Reusable accuracy–latency\nconfiguration frontier','Choose an operating point\nfor a latency or quality target'].forEach((v,i)=>text(s,'FlowCompile detail '+i,v,xs[i],446,302,118,{size:25}));
    rule(s,64,610,1472);
    sub(s,'What compilation produces','A reusable set of workflow configurations',64,656,700,82);
    sub(s,'What must be evaluated','Answer quality together with latency',854,656,682,82);
    footer(s,'Source: Li et al. (2026), FlowCompile §§3–4');
  }
  {
    const s=slide('Agent JIT: plans for an incoming task',
      'Stanford Agent JIT compiles an incoming natural-language web task into executable code over reusable tools. It generates/checks/ranks candidate plans and chooses among serial, parallel and hedged strategies with learned latency distributions. The planner cache stores reusable action code; the scheduler cache stores schema-associated latency distributions. Tools declare input/output schemas and pre/postconditions with optional runtime predicates. These contracts constrain valid composition without proving arbitrary tool implementations. This native schematic summarizes Figure 2 rather than reproducing its full implementation.',[R.jit+' (Figure 2, §3)']);
    text(s,'Task-time compilation','Compile a task using known tools and measured interaction costs',64,170,1472,62,{size:29,color:P.blue});
    const labels=['Incoming\ntask','Generate and\ncheck plans','Rank\ncandidates','Choose\nexecution','Execute\nplan'];
    const xs=[64,373,682,991,1300];
    const ns=labels.map((v,i)=>node(s,v,xs[i],294,236,120,{size:26}));
    for(let i=0;i<4;i++)arrow(s,ns[i],ns[i+1]);
    const code=node(s,'Reusable\naction code',373,570,236,104,{fill:P.lightPurple,border:P.purple,size:25});
    const latency=node(s,'Latency\ndistributions',991,570,236,104,{fill:P.lightPurple,border:P.purple,size:25});
    arrow(s,code,ns[1],{fromSide:'top',toSide:'bottom',color:P.purple});
    arrow(s,latency,ns[3],{fromSide:'top',toSide:'bottom',color:P.purple});
    text(s,'Planner cache label','Planner cache',373,690,236,42,{size:23,color:P.purple,align:'center'});
    text(s,'Scheduler cache label','Scheduler cache',991,690,236,42,{size:23,color:P.purple,align:'center'});
    text(s,'Tool contracts','Tool contracts describe parameter types and required state before and after execution.',64,752,1472,42,{size:25});
    footer(s,'Source: Winston et al. (2026), Agent JIT Figure 2 and §3');
  }
  {
    const s=slide('Workflow optimization during execution',
      'AgentPRO distinguishes plans, generation regions and concrete operations. Its JIT uses initial plan information, adaptive checks use generated code and current observations, and PGO uses earlier traces. The examples retain state/interface guards and fallbacks. The prototype applies restricted AST and backend-contract checks; the general safe-point adaptive recompilation design remains proposed. Its single-task adaptive example removes reads but does not independently establish net token/latency savings. Table 3 distinguishes implementation from extensions.',[R.pro+' (Figures 2/4, §4.4 and Table 3)']);
    text(s,'AgentPRO context','Different information becomes available at different times',64,170,1472,62,{size:29,color:P.blue});
    table(s,[
      ['When','Available evidence','Example transformation','Validity condition'],
      ['Before execution','Plan and tool contracts','Group compatible duties\ninto fewer model requests','Preserve required\nobservations and work'],
      ['Before tool dispatch','Generated code and\ncurrent observations','Reuse an eligible read\nor current membership view','Check consumers,\nauthorization and scope'],
      ['Before a later run','Completed execution\ntraces','Reuse useful interface\nchoices for discovery','Recheck current contracts\nand retain fallback']
    ],[260,350,470,392],250,[62,138,138,138],25);
    text(s,'Adaptive implementation limit','AgentPRO implements bounded guarded transformations. General adaptive recompilation remains proposed.',64,744,1472,57,{size:25,color:P.amber});
    footer(s,'Source: Ren and Wang (2026), AgentPRO §4 and implementation-status Table 3');
  }
  {
    const s=slide('The optimization harness',
      'We now change optimization object: an agent searches for a better implementation. The harness supplies tools, context and the experiment contract. It compiles the candidate, checks behavior against declared references, measures eligible candidates and records evidence. Failed builds/checks feed the next proposal. A qualifying measured candidate can become the incumbent; otherwise the previous best remains. This is a generic organizing schematic grounded in CAKE and KernelForge, not an exact module map. Behavioral tests and supported static gates do not prove all-input equivalence.',[R.cake+' (§§3–4)',R.forge]);
    text(s,'Harness premise','The agent proposes changes. The harness controls the experiment and acceptance.',64,168,1472,70,{size:29,color:P.blue});
    const ag=node(s,'Agent proposes\na candidate',64,298,280,110,{fill:P.lightPurple,border:P.purple,size:27});
    const build=node(s,'Build',464,298,260,110,{size:28});
    const check=node(s,'Check\nbehavior',864,298,260,110,{size:28});
    const measure=node(s,'Measure\neligible candidate',1260,298,276,110,{size:26});
    arrow(s,ag,build);arrow(s,build,check);arrow(s,check,measure);
    const record=node(s,'Record outcome and artifacts\nAccept candidate or retain the best',864,588,672,106,{fill:P.lightGreen,border:P.green,size:26});
    const buildOutcome=point(s,594,520),checkOutcome=point(s,994,520);
    const measuredOutcome=point(s,1398,520),joinedOutcome=point(s,1200,520);
    arrow(s,build,buildOutcome,{fromSide:'bottom',toSide:'top',noHead:true});
    arrow(s,check,checkOutcome,{fromSide:'bottom',toSide:'top',noHead:true});
    arrow(s,measure,measuredOutcome,{fromSide:'bottom',toSide:'top',noHead:true});
    arrow(s,buildOutcome,joinedOutcome,{noHead:true});
    arrow(s,measuredOutcome,joinedOutcome,{fromSide:'left',toSide:'right',noHead:true});
    arrow(s,joinedOutcome,record,{fromSide:'bottom',toSide:'top'});
    text(s,'Failure paths','Failed builds or\nchecks skip timing',638,434,200,75,{size:24,color:P.muted});
    text(s,'Fixed experiment contract','Fixed contract\nReference and fixtures\nCompiler/environment identity\nMetric and tolerance policy',464,570,340,168,{size:25});
    const p1=point(s,1200,784),p2=point(s,204,784);
    arrow(s,record,p1,{fromSide:'bottom',toSide:'top',dashed:true,color:P.amber,noHead:true});
    arrow(s,p1,p2,{dashed:true,color:P.amber,noHead:true});
    arrow(s,p2,ag,{fromSide:'top',toSide:'bottom',dashed:true,color:P.amber});
    text(s,'Feedback meaning','Diagnostics and measurements guide the next attempt',254,746,850,35,{size:24,color:P.amber});
    footer(s,'Sources: CAKE §§3–4 and KernelForge acceptance policy; schematic, not a formal-equivalence claim');
  }
  {
    const s=slide('CAKE: a compiler interface for kernel search',
      'CAKE exposes scheduling choices in a typed hardware-explicit representation. Memory movement, execution roles, buffers and pipelines are agent-visible. Lowering supplies mechanical details such as barrier phases and descriptor encodings. Its feedback includes blocking checks for supported invariants, modeled performance/hints and empirical execution evidence. The code excerpt is the role/pipeline fragment from Figure 3, not a standalone runnable kernel. A separate reviewed process evolves CAKE\'s own compiler environment. It does not automatically rewrite NVIDIA\'s compiler or prove arbitrary GPU equivalence.',[R.cake+' (Figure 3, Table 1, §§2–4 and Appendix C)']);
    text(s,'CAKE representation premise','Expose the scheduling decisions an agent needs to revise',64,170,1472,62,{size:29,color:P.blue});
    text(s,'Schedule excerpt label','Schedule fragment from Figure 3',64,266,720,44,{size:29,bold:true});
    text(s,'CAKE source excerpt','load = lm.role(warps=[0])\nmma = lm.role(warps=[1])\npipe = lm.pipeline(stages=3)',64,340,735,175,{size:26,mono:true,fill:P.tint,pad:18});
    text(s,'Scheduling choices','Roles, memory resources, staged\nbuffers and synchronization',64,563,735,110,{size:29});
    sub(s,'Supported checks','Reject modeled hazards or invalid schedules\nwith localized diagnostics',900,266,636,90);
    sub(s,'Performance guidance','Attribute modeled costs and suggest\nchanges to the schedule',900,440,636,90);
    sub(s,'Execution evidence','Compare outputs and measure\ncompiled candidates',900,614,636,90);
    footer(s,'Source: CAKE Figure 3 and Table 1. Checks cover modeled constructs; runtime testing remains necessary.');
  }
  {
    const s=slide('Hyperloom: optimization across the serving stack',
      'Hyperloom organizes an inference investigation across configuration, framework source and kernels on AMD hardware. A coordinator manages phases, actions and recorded outcomes. The kernel route depends on configuration: GEAK and KernelForge are distinct routes, and the diagram does not imply every backend runs simultaneously. KernelForge provides protected kernel campaigns with measured acceptance. Selected kernel changes must return to integration/workload evaluation. Whole-stack success is different from an isolated kernel KEEP.',[R.hyper,R.kernel,R.forge]);
    text(s,'Controller scope','A controller coordinates actions, measurements and retained experience',64,170,1472,62,{size:29,color:P.blue});
    table(s,[
      ['Layer','Search can change','Evaluation context'],
      ['Serving configuration','Runtime and deployment settings','The configured inference workload'],
      ['Framework code','Source paths, dispatch\nand memory handling','Integration, behavior\nand workload performance'],
      ['Kernels','Implementation choices through\na selected backend','Kernel checks and timing,\nthen workload integration']
    ],[310,590,572],250,[62,130,142,142],26);
    text(s,'Kernel to workload boundary','A local kernel improvement becomes a deployment finding through integration and workload evaluation.',64,748,1472,57,{size:27,color:P.blue});
    footer(s,'Sources: pinned Hyperloom runtime/kernel contracts and KernelForge scoring policy');
  }

  addExecutionSlides({slide,text,rule,footer,node,arrow,point,table,sub,chart,P});
}

function addExecutionSlides({slide,text,rule,footer,node,arrow,point,table,sub,chart,P}){
  {
    const s=slide('Operator fusion and intermediate traffic',
      'We now ask what an optimization tool should change. A familiar supported pattern combines GEMM output processing with bias/activation. Separate kernels materialize and consume intermediate tensors; a supported fused epilogue can remove eligible traffic and launches. The memory arrows indicate global-address-space tensor writes/reads, not a claim that every transaction reaches HBM rather than cache. This is a conceptual implementation comparison based on documented fusion support, not an Ascend finding or a measured speedup. Dtype/layout and numerical restrictions still apply.',[R.cutlass,R.trt]);
    text(s,'Fusion premise','Eligible fusion removes work at the boundary between operations',64,170,1472,62,{size:29,color:P.blue});
    text(s,'Separate operators label','Separate kernels',64,260,1472,45,{size:29,bold:true});
    const a=node(s,'GEMM',64,346,330,98,{size:30});
    const b=node(s,'Bias',635,346,330,98,{size:30});
    const c=node(s,'Activation',1206,346,330,98,{size:30});
    arrow(s,a,b);arrow(s,b,c);
    text(s,'First intermediate','Intermediate tensor\nwrite and read',410,280,208,65,{size:23,align:'center'});
    text(s,'Second intermediate','Intermediate tensor\nwrite and read',981,280,208,65,{size:23,align:'center'});
    text(s,'Fused operators label','Supported fused epilogue',64,540,1472,45,{size:29,bold:true});
    const fused=node(s,'GEMM with bias and activation',64,622,901,110,{fill:P.lightGreen,border:P.green,size:30});
    const out=node(s,'Output tensor',1206,622,330,110,{size:29});
    arrow(s,fused,out);
    text(s,'Fusion conditions','Layout, precision, dependencies and implementation support determine which fusions apply.',64,762,1472,40,{size:25});
    footer(s,'Sources: CUTLASS operator/epilogue documentation and TensorRT fusion catalog; conceptual comparison');
  }
  {
    const s=slide('Compiler and library roles in fusion',
      'CUTLASS is a kernel implementation substrate. TensorRT builds optimized inference engines with supported fusions/tactics. Inductor lowers captured tensor computations and schedules generated kernels; its can_fuse and speedup_by_fusion paths separate admissibility and profitability, with benchmarking dependent on configuration/path. MLIR-TensorRT accepts tensor IR such as StableHLO, clusters across TensorRT/kernel/host backends, bufferizes and lowers executable host/runtime code. A compiler cluster or engine need not become a single GPU kernel. These systems expose complementary decisions; the table is not a feature ranking.',[R.cutlass,R.trt,R.inductor,R.pytorch,R.mtrt]);
    text(s,'Roles premise','Different tools expose decisions at different levels',64,170,1472,62,{size:29,color:P.blue});
    table(s,[
      ['Tool','Main decisions','Typical output'],
      ['CUTLASS / CuTe','Tile layouts, kernel pipelines\nand supported epilogues','A specialized kernel implementation'],
      ['TensorRT','Engine tactics and supported\nlayer fusion','An inference engine containing\nits selected kernels'],
      ['TorchInductor','Graph lowering and kernel\nscheduling/fusion','Generated code for captured\ntensor computations'],
      ['MLIR-TensorRT','Backend clusters, bufferization\nand host/runtime lowering','Executable code spanning selected\ncompiler backends']
    ],[300,555,617],242,[62,118,118,118,118],25);
    footer(s,'Sources: official documentation and pinned selected source; full references are in the notes');
  }
  {
    const s=slide('Tile dependencies expose scheduling freedom',
      'A tile is a block of tensor work. A whole-producer dependency can force every consumer to wait until the producer operation completes. Where the true dependencies are per tile, a ready consumer can execute without waiting for unrelated producer tiles. This diagram is a conceptual dependency illustration, not a timed trace or a universal legal rewrite. Memory visibility, synchronization and implementation contracts must permit the schedule. Persistent workers keep processing ready tasks across operation boundaries. TileRT describes tile scheduling/persistent execution; this slide does not reconstruct its private compiler.',[R.tiles,R.tilert]);
    text(s,'Tile definition','A tile is a block of tensor data and computation',64,170,1472,62,{size:29,color:P.blue});
    text(s,'Whole producer label','Whole-producer dependency',64,260,680,45,{size:30,bold:true});
    text(s,'Tile dependency label','Per-tile dependencies',856,260,680,45,{size:30,bold:true});
    const xl=[64,302,540],xr=[856,1094,1332];
    const lp=xl.map((x,i)=>node(s,'Produce '+String(i+1),x,360,204,78,{size:25}));
    const lc=xl.map((x,i)=>node(s,'Consume '+String(i+1),x,610,204,78,{size:25,fill:P.lightGreen,border:P.green}));
    const boundary=node(s,'Wait for producer completion',64,484,680,68,{size:26});
    lp.forEach(n=>arrow(s,n,boundary,{kind:'elbow',fromSide:'bottom',toSide:'top'}));
    lc.forEach(n=>arrow(s,boundary,n,{kind:'elbow',fromSide:'bottom',toSide:'top'}));
    const rp=xr.map((x,i)=>node(s,'Produce '+String(i+1),x,360,204,78,{size:25}));
    const rc=xr.map((x,i)=>node(s,'Consume '+String(i+1),x,610,204,78,{size:25,fill:P.lightGreen,border:P.green}));
    rp.forEach((n,i)=>arrow(s,n,rc[i],{fromSide:'bottom',toSide:'top'}));
    text(s,'Persistent worker meaning','Persistent workers can execute successive ready tasks across operation boundaries.',64,750,1472,46,{size:27});
    footer(s,'Sources: TileRT architecture and overview; dependency schematic, not measured timing');
  }
  {
    const s=slide('TileRT: decode execution and serving integration',
      'TileRT prioritizes per-request decode latency. The public architecture describes persistent execution and tile-level overlap of computation, data movement and communication. Its vLLM integration keeps prefill and serving facilities in vLLM and routes selected decode traffic to TileRT through connectors and state transfer. The public source inspected includes wrappers/loader; model-specific backend libraries are prebuilt and do not establish complete open compiler availability. This schematic abstracts that integration. Single-user generation speed must be distinguished from aggregate throughput, with model, precision, MTP, context, batch and hardware conditions retained for any numerical claim.',[R.tiles,R.tilert,R.pd]);
    text(s,'TileRT premise','Cross-layer cooperation includes serving, model state and device execution',64,170,1472,62,{size:29,color:P.blue});
    const pre=node(s,'vLLM\nprefill and serving',64,300,460,120,{size:29});
    const transfer=node(s,'KV/state\ntransfer',650,300,300,120,{size:29});
    const decode=node(s,'TileRT\ndecode pool',1076,300,460,120,{size:29,fill:P.lightGreen,border:P.green});
    arrow(s,pre,transfer);arrow(s,transfer,decode);
    sub(s,'Serving responsibilities','Request handling, prefill and\nexisting serving facilities',64,492,680,110);
    sub(s,'Persistent execution','Ready tile tasks overlap computation,\ndata movement and communication',856,492,680,110);
    rule(s,64,690,1472);
    text(s,'Latency objective','Per-request latency\nTime per output token',64,720,680,77,{size:28,color:P.blue});
    text(s,'Throughput objective','Aggregate throughput\nTokens per second at a stated load',856,720,680,77,{size:28,color:P.blue});
    footer(s,'Sources: TileRT architecture, pinned overview and vLLM integration article; no benchmark reproduced');
  }
  {
    const s=slide('Useful boundaries between megakernels',
      'The NVIDIA-authored paper One Megakernel is Not Enough studies which boundaries to preserve. The plotted values normalize its reported 21.4% lower mean batch-p95 TTFA for three overlapping megakernels versus one monolith to monolith=100: 100*(1-0.214)=78.6. This is NH-TTS, batch 32, one H100 NVL GPU, at engine first publication. The authors report 36 batches for the main NH-TTS campaign and qualified designs under matched workloads. This is not a 21.4% reduction for every model or runtime. The planner ranks supported compositions from conventional/standalone GPU measurements and contracts; it is not hardware-free. The chart is derived from a reported percentage, not a newly reproduced measurement.',[R.boundaries+' (Figures 1–3; §§III and VI)']);
    text(s,'Megakernel study context','NH-TTS, batch 32, H100 NVL GPU',64,170,1472,49,{size:29,color:P.blue});
    text(s,'Megakernel chart metric','Mean batch-p95 time to first audio\nNormalized to one megakernel = 100. Lower is better.',64,234,820,82,{size:25});
    chart(s,{position:{left:64,top:340,width:820,height:368},categories:['One megakernel','Three megakernels'],
      series:[{name:'Relative TTFA',values:[100,78.6],fill:P.blue,points:[{idx:0,fill:'#8BA3BF'},{idx:1,fill:P.blue}]}],
      barOptions:{direction:'column',grouping:'clustered',gapWidth:110},hasLegend:false,
      xAxis:{textStyle:{typeface:'Arial',fontSize:23,fill:P.ink},line:{style:'solid',fill:P.line,width:1}},
      yAxis:{min:0,max:120,majorUnit:30,numberFormatCode:'0',textStyle:{typeface:'Arial',fontSize:22,fill:P.muted},majorGridlines:{style:'solid',fill:'#DFE7EF',width:1}},
      dataLabels:{showValue:true,position:'outEnd',numberFormatCode:'0.0',textStyle:{typeface:'Arial',fontSize:26,bold:true,fill:P.ink}},
      chartFill:'none',plotAreaFill:'none'});
    sub(s,'Why preserve boundaries?','Different phases can use different\nlaunch geometry and resource budgets.',980,288,556,105);
    text(s,'Boundary costs','A monolith can increase resource\npressure or restrict useful overlap.',980,480,556,103,{size:27});
    text(s,'Reported reduction','21.4% lower TTFA',980,656,556,54,{size:37,bold:true,color:P.blue});
    text(s,'Megakernel result scope','Reported case study. Best boundaries depend on the model, batch size and supported implementations.',64,752,1472,44,{size:25});
    footer(s,'Source: Chatterjee et al. (2026), arXiv:2610.35336v1. Chart derives from the reported reduction.');
  }
  {
    const s=slide('An optimization finding needs a clear scope',
      'The three directions provide a precise way to describe an optimization opportunity. Identify what changed, which layer controls it, and what evidence demonstrates its value. A proposal can concern fewer model round trips, a different implementation, lower memory traffic or execution scheduling. For our AscendNPU-IR investigation, the report should preserve original/candidate artifacts, the conditions required to reproduce them, checks and the measured/proxy metric. An implementation improvement does not automatically identify a reusable compiler transformation. This closing slide states our project framing, not a result from the cited systems.',[R.cake,R.hyper,R.boundaries]);
    sub(s,'What changed?','A workflow decision, an implementation\nor an execution boundary',64,200,700,103);
    sub(s,'Which layer controls it?','The harness, compiler, kernel library,\nruntime or serving system',856,200,680,103);
    rule(s,64,406,1472);
    text(s,'Evidence heading','Evidence for an AscendNPU-IR opportunity',64,456,1472,48,{size:32,bold:true,color:P.blue});
    table(s,[
      ['Artifact','What the report preserves'],
      ['Original and candidate','The changed code, IR, configuration or schedule'],
      ['Reproduction context','Compiler/environment identity, inputs and commands'],
      ['Checked comparison','Correctness evidence and the stated metric/baseline']
    ],[370,1102],536,[56,67,67,67],25);
    footer(s,'Project framing. Related mechanisms: CAKE, Hyperloom/KernelForge and megakernel boundary studies.');
  }
  {
    const s=slide('References: workflow and optimization tools',
      'Primary sources supporting the workflow and agent-assisted optimization sections. Affiliations: the heterogeneous-agent paper is Stanford/Gimlet/Intel; FlowCompile is joint UMass Amherst, MIT and MIT-IBM Watson AI Lab work. Agent JIT is a distinct Stanford paper. AgentPRO is a separate preprint with bounded implementation and evaluation. CAKE evidence is version 1; Hyperloom/KernelForge source is pinned to the same snapshot used in the vault reviews.',[R.hetero,R.flow,R.jit,R.pro,R.cake,R.hyper,R.kernel]);
    const entries=[
      ['Asgar, Nguyen and Katti (2025)','Efficient and Scalable Agentic AI with Heterogeneous Systems   arXiv:2507.19635v1'],
      ['Li et al. (2026)','FlowCompile: An Optimizing Compiler for Structured LLM Workflows   arXiv:2605.13647v1'],
      ['Winston et al. (2026)','Agent JIT Compilation for Latency-Optimizing Web Agent Planning and Scheduling   arXiv:2605.21470v2'],
      ['Ren and Wang (2026)','AgentPRO: Coordinating Compiler Optimizations for LLM Agent Workflows   arXiv:2611.00628v1'],
      ['Ye et al. (2026)','CAKE: Compiler-Agent Co-Design for Frontier Kernel Evolution   arXiv:2608.12629v1'],
      ['AMD-AGI / Hyperloom','Runtime, kernel routes and KernelForge source   snapshot 40b68c4']
    ];
    entries.forEach(([title,detail],i)=>{const y=182+i*102;text(s,title,title,64,y,1472,37,{size:27,bold:true,color:P.blue});text(s,title+' reference',detail,64,y+40,1472,49,{size:23});});
  }
  {
    const s=slide('References: fusion and execution',
      'Primary documentation/source supporting the execution section. Documentation pages were reviewed on 2026-12-03. MLIR-TensorRT, Inductor and TileRT links are pinned to the selected source snapshots. The complete TileRT compiler/backend was not audited. The NVIDIA-authored boundary-selection paper is an identified public resource, not confirmation of the exact proprietary NV MegaKernel example.',[R.cutlass,R.trt,R.mtrt,R.inductor,R.pytorch,R.tiles,R.tilert,R.pd,R.boundaries]);
    const entries=[
      ['NVIDIA CUTLASS / CuTe','Operator API and epilogue fusion documentation   version 4.8.1'],
      ['NVIDIA TensorRT','Performance guide and Layer Fusion Catalog   documentation reviewed 2026-12-03'],
      ['NVIDIA MLIR-TensorRT','TensorRT-Incubator compiler/runtime overview   snapshot e5b2b59'],
      ['PyTorch TorchInductor','PyTorch 2 paper and selected fusion scheduler source   snapshot caed88e'],
      ['TileRT','Architecture, persistent execution and vLLM integration articles   source snapshot 0ea1937'],
      ['Chatterjee, Joseph and Chauhan (2026)','One Megakernel is Not Enough: Predicting Where to Cut for Streaming Inference   arXiv:2610.35336v1']
    ];
    entries.forEach(([title,detail],i)=>{const y=182+i*102;text(s,title,title,64,y,1472,37,{size:27,bold:true,color:P.blue});text(s,title+' reference',detail,64,y+40,1472,49,{size:23});});
  }
}
