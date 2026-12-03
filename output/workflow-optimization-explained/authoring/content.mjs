const R={jit:'https://arxiv.org/abs/2605.21470v2',jitFull:'https://arxiv.org/html/2605.21470v2',pro:'https://arxiv.org/abs/2611.00628v1',proFull:'https://arxiv.org/html/2611.00628v1',flow:'https://arxiv.org/abs/2605.13647v1',hetero:'https://arxiv.org/abs/2507.19635v1',anthropic:'https://www.anthropic.com/research/multi-agent-research-system'};

export function addSlides({slide,text,rule,footer,node,arrow,table,sub,row,P}){
  {
    const s=slide('Workflow optimization explained',
      'A workflow is the sequence of actions used to complete a task. In an AI application it can contain model calls, tool/API calls and ordinary software. Workflow optimization changes the organization of those activities or the resources assigned to them while evaluating whether the task still succeeds. This explanation uses food-price comparison, company research, a music-library task and an illustrative invoice service. The examples distinguish research benchmarks, a production engineering account and our own illustrations. No reported benchmark was reproduced.',[],true);
    text(s,'Cover title','Workflow optimization\nexplained',64,140,1472,220,{size:76,bold:true,color:'#FFFFFF'});
    text(s,'Cover description','Practical examples of changing how an AI task gets done',64,424,1400,100,{size:35,color:'#DCE7F4'});
    text(s,'Cover context','Reading deck with explanations in the speaker notes',64,714,1400,46,{size:24,color:'#DCE7F4'});
  }
  {
    const s=slide('A workflow is the route from request to result',
      'Consider a request to compare food prices. The application must interpret the request, retrieve data, compare the offers and return an answer. Only some of that work needs a language model. A tool call runs an existing capability such as reading a menu or querying a database. Ordinary code can calculate a minimum or validate a field. All of those operations, together with their dependencies, form the workflow. A model decision is one step in that process. Changing where model decisions happen can improve the overall process even when the underlying model stays the same. This diagram is an explanatory example, not a trace from a measured run.',[R.jit,R.pro]);
    text(s,'Definition','The workflow includes model decisions, external actions and ordinary computation.',64,170,1472,72,{size:30,color:P.blue});
    row(s,['Model:\ninterpret request','Tool:\nretrieve offers','Code:\ncompare prices','Return\nthe answer'],310,['model','tool','code','tool']);
    table(s,[['Kind of step','What happens'],['Model call','Ask the model to generate or interpret something.'],['Tool / API call','Read a page, query a service, build code or fetch a record.'],['Ordinary code','Calculate, sort, validate or pass data to the next step.']],[360,1112],500,[56,72,72,72],26);
    footer(s,'Explanatory workflow. Research context: Agent JIT and AgentPRO.',R.jit);
  }
  {
    const s=slide('Food comparison: fewer model round trips',
      'The request is to find the cheapest fries among five restaurants. A stepwise browser agent can ask the model what to do after each observation. That produces repeated model/tool transitions. If known tools return comparable structured offers, the model can instead generate a program that retrieves the offers and computes the minimum. A model call is not inherently required between every retrieval and comparison. The upper row sketches a repeated decision loop and shows only part of it; it is not an exact count of calls in the paper. The lower row shows the program-based alternative. The task occurs in the Agent JIT benchmark, using a simulated food-delivery website. Our diagram is a teaching schematic, not a reproduced trace.',[R.jitFull+'#S1',R.jitFull+'#A4']);
    text(s,'Food task','Task: find the cheapest fries among five restaurants.',64,170,1472,53,{size:31,color:P.blue});
    text(s,'Stepwise label','Stepwise agent',64,258,1472,43,{size:30,bold:true});
    row(s,['Model:\nchoose next action','Tool:\nread menu A','Model:\ninterpret and decide','Tool:\nread menu B','More model/tool\nround trips'],324,['model','tool','model','tool','model'],240,68);
    text(s,'Program label','Program-based execution',64,502,1472,43,{size:30,bold:true});
    row(s,['Model:\nwrite a plan','Tools:\nretrieve offers','Code:\nselect the minimum','Return\nthe answer'],568,['model','tool','code','tool']);
    text(s,'Food saving','Saving: avoid model decisions where the next operation is already determined.',64,742,1472,53,{size:28,color:P.blue});
    footer(s,'Agent JIT: food-delivery benchmark task. Both rows are explanatory schematics.',R.jitFull);
  }
  {
    const s=slide('A program can use data the model has not seen',
      'A model can write a loop without knowing the values that the loop will later receive. In this illustrative program it knows that read_offer takes a restaurant and returns an offer with a comparable price. The executor retrieves the actual data, stores it and computes the minimum. That removes the need to show every intermediate value to the model merely so it can request the next predictable step. This requires suitable tool interfaces and handling for missing offers or errors. If menu interpretation or an exceptional decision genuinely needs the model, that call can remain in the generated program. The pseudocode is a teaching example and does not claim to be the paper\'s exact API.',[R.jit]);
    text(s,'Program premise','The model writes the procedure. The executor supplies values when it runs.',64,170,1472,72,{size:30,color:P.blue});
    text(s,'Illustrative program','offers = []\nfor restaurant in restaurants:\n    offer = read_offer(restaurant)\n    offers.append(offer)\ncheapest = min(offers, key=price)\nreturn cheapest',64,298,800,322,{size:27,mono:true,fill:P.tint,pad:22});
    sub(s,'Before execution','The model needs the task\nand the tool interfaces.',964,304,572,105);
    sub(s,'During execution','The program receives prices\nand performs the comparison.',964,490,572,105);
    text(s,'Program conditions','Assumption: the tools return usable, comparable prices. Exceptional cases still need handling.',64,722,1472,73,{size:27});
    footer(s,'Illustrative pseudocode explaining Agent JIT\'s code-plan idea. No runnable API or timing claim.',R.jit);
  }
  {
    const s=slide('Research: overlap independent investigations',
      'Anthropic describes a deployed Research system with a lead agent and parallel research agents. A concrete task is identifying board members across companies. One agent could visit all companies sequentially; separate agents can instead research assigned sets concurrently and return findings for synthesis. The sets A, B and C in this diagram are our explanatory grouping, not the authors\' exact partition. The benefit comes from overlapping independent work and passing condensed findings back to the lead. Coordination and additional agents cost tokens and resources. Parallel execution can reduce elapsed time while increasing total cost, and tightly dependent tasks offer less opportunity. This is an engineering account of a production system, not an automatic workflow-compiler benchmark.',[R.anthropic]);
    text(s,'Research task','Task: identify the board members of a set of companies.',64,170,1472,53,{size:31,color:P.blue});
    text(s,'Sequential alternative','A sequential agent researches each company in turn.',64,236,1472,46,{size:27});
    const lead=node(s,'Lead agent:\ndivide the work',64,414,320,122,'model',{size:29});
    const workers=[['Company set A',300],['Company set B',464],['Company set C',628]].map(([label,y])=>node(s,'Research agent:\n'+label,638,y,370,100,'model',{size:27}));
    const combine=node(s,'Combine findings\nand sources',1216,414,320,122,'model',{size:28});
    for(const w of workers){arrow(s,lead,w,{kind:'elbow'});arrow(s,w,combine,{kind:'elbow'});}
    text(s,'Parallel benefit','Independent searches overlap. More agents can also increase total token use.',64,762,1472,42,{size:27,color:P.blue});
    footer(s,'Production example: Anthropic Research engineering account, 13 June 2025. Assignment schematic.',R.anthropic);
  }
  {
    const s=slide('Music library: reuse information already obtained',
      'The AgentPRO example asks for four most-played R&B songs across saved songs, albums and playlists. During the task, current playlist membership information is already available. Freshly generated code would fetch playlist data again just to recover song IDs. Under the stated completeness, authorization, snapshot and consumer conditions, the optimizer can use the available IDs instead. The song-detail requests and ranking still execute. Figure 2 reports four planned playlist reads becoming zero dispatches with 79 song-detail reads unchanged. That operation-level rewrite does not itself remove the fresh model call. The diagram simplifies the data-reuse mechanism; it is not the whole application. If assumptions fail, the original operation remains available as fallback.',[R.proFull+'#S2',R.proFull+'#S4.SS4']);
    text(s,'Music task','Task: find four most-played R&B songs across the user\'s libraries.',64,170,1472,72,{size:30,color:P.blue});
    text(s,'Music before label','Before the read-reuse transformation',64,270,1472,43,{size:30,bold:true});
    row(s,['Read the\nlibraries','Fetch playlist\nIDs again','Fetch required\nsong details','Rank the\ncandidates'],330,['tool','attention','tool','code']);
    text(s,'Music after label','With an eligible reuse',64,504,1472,43,{size:30,bold:true});
    row(s,['Read the\nlibraries','Reuse current\nplaylist IDs','Fetch required\nsong details','Rank the\ncandidates'],564,['tool','code','tool','code']);
    text(s,'Reuse condition','Reuse requires complete, still-valid data and matching access/snapshot conditions.\nThe remaining song-detail reads and ranking still execute.',64,726,1472,78,{size:26});
    footer(s,'AgentPRO Figure 2, AppWorld task. Read-reuse schematic; a model call need not disappear.',R.proFull);
  }
  {
    const s=slide('Invoices: choose an appropriate executor',
      'This invoice-processing service is an illustrative business example, not a reported deployment of FlowCompile. An expensive design might ask a large model to do every step. A more deliberate design uses a model where unstructured interpretation helps, ordinary arithmetic for exact calculations, a database and comparison code for exact fields, and stronger reasoning or human review for unresolved ambiguity. Some extraction work may also have deterministic implementations; the table is one possible allocation, not a universal recipe. Changing the allocation must preserve required task quality. FlowCompile supplies a narrower research analogy: it searches choices of model, reasoning budget and supported workflow structure. It does not demonstrate automatically replacing arbitrary invoice operations with ordinary software.',[R.flow]);
    text(s,'Invoice scope','Illustrative business example: the same invoice task can use different executors.',64,170,1472,72,{size:30,color:P.blue});
    table(s,[['Step','An expensive allocation','An alternative to evaluate'],['Extract invoice fields','Large model','A smaller model, if extraction stays accurate'],['Calculate totals and tax','Large model','Ordinary arithmetic code'],['Match an order number','Large model','Database lookup and exact comparison'],['Resolve an ambiguous item','Large model','Specialist model or human review']],[430,430,612],266,[62,116,116,116,116],26);
    footer(s,'Illustration, not a measured deployment. Model/budget selection is the connection to FlowCompile.',R.flow);
  }
  {
    const s=slide('FlowCompile: choose configurations before deployment',
      'A structured workflow exposes several sub-agents or model calls. FlowCompile profiles different model and reasoning-budget choices for those components, then composes estimates to search combinations without executing every full workflow. It retains configurations representing useful accuracy/latency trade-offs. Deployment can choose among those prepared configurations. The artifact is therefore a reusable set of choices, rather than one fixed fastest answer to every request. A smaller model or reduced reasoning budget may affect correctness of the answer, so held-out task quality belongs in evaluation. The paper evaluates math, question-answering and coding workflows. The invoice example on the previous slide only makes the allocation idea familiar.',[R.flow]);
    text(s,'Configuration task','Choose which model and reasoning budget each workflow step receives.',64,170,1472,72,{size:30,color:P.blue});
    row(s,['Profile\ncomponent choices','Estimate\ncombinations','Retain useful\nconfigurations','Select at\ndeployment'],308,['tool','code','code','tool']);
    rule(s,64,502,1472);
    sub(s,'Input','A known workflow, candidate models,\nbudgets and evaluation examples.',64,554,700,120);
    sub(s,'Output','Reusable configurations with different\naccuracy and latency trade-offs.',856,554,680,120);
    text(s,'Configuration quality','Changing the configuration can change answers. Measure quality together with cost and time.',64,746,1472,54,{size:27,color:P.blue});
    footer(s,'FlowCompile, Figure 1 and §§3–4. Configuration search, not a reproduced experiment.',R.flow);
  }
  {
    const s=slide('How a workflow optimizer works',
      'A developer can redesign a workflow manually. Workflow-optimization systems attempt to select or apply changes systematically. They need an explicit account of steps, dependencies and tool behavior, plus observations about cost and task quality. The output may be executable code, an execution plan, placement decisions or a selected configuration. Rules, cost models and agents are different possible implementation mechanisms. MLIR is one way to represent operations and dependencies in the Stanford/Gimlet proposal; it does not by itself supply accurate effects or cost contracts. The diagram is an organizing explanation spanning several approaches, not one unified implementation already released by these papers. The Stanford/Gimlet system is a proposal with preliminary evaluation.',[R.hetero,R.jit,R.flow,R.pro]);
    text(s,'Optimizer premise','Explicit steps and dependencies make execution choices available for analysis.',64,170,1472,72,{size:30,color:P.blue});
    const input=node(s,'Workflow description\nand available tools',64,292,330,120,'tool',{size:28});
    const opt=node(s,'Optimizer:\nselect or rewrite',635,292,330,120,'code',{size:28});
    const output=node(s,'Execution plan\nor configuration',1206,292,330,120,'tool',{size:28});
    arrow(s,input,opt);arrow(s,opt,output);
    text(s,'Required information','Information the optimizer needs',64,466,1472,43,{size:30,bold:true});
    sub(s,'Dependencies','Which steps need earlier results?',64,540,700,63);
    sub(s,'Tool contracts','What must hold before and after a call?',856,540,680,63);
    sub(s,'Measurements','Where do time and resources go?',64,668,700,63);
    sub(s,'Task requirements','What outcome must still be achieved?',856,668,680,63);
    footer(s,'Organizing schematic. Stanford/Gimlet, Agent JIT, FlowCompile and AgentPRO expose different choices.',R.hetero);
  }
  {
    const s=slide('Four research approaches, different decisions',
      'The shared word optimization hides different outputs. Stanford/Gimlet exposes agent tasks and lower-level work for heterogeneous placement. FlowCompile prepares a reusable set of model/budget/workflow configurations. Agent JIT turns an incoming task into checked executable tool plans and an execution strategy. AgentPRO transforms generation regions and eligible operations as plan, current-state or historical information is available. These approaches can be complementary, but they are not one interchangeable compiler or a maturity ranking. The table preserves important evidence limits: a preliminary architecture, a quality/performance trade-off, a tool-contract-based planner and a bounded guarded prototype.',[R.hetero,R.flow,R.jit,R.pro]);
    table(s,[['Work','What it changes','When','Scope and limits'],['Stanford / Gimlet','Where exposed tasks\nand model work run','Planning and\nruntime design','Proposed architecture,\nearly evaluation'],['FlowCompile','Models, reasoning budgets\nand supported structure','Before\ndeployment','Answer quality\nmust be checked'],['Agent JIT','Executable tool plan\nand execution strategy','When a\ntask arrives','Known tools\nwith usable contracts'],['AgentPRO','Group model requests\nand reuse available data','Before, during\nand across runs','Selected rewrites\nwith checks/fallback']],[300,500,300,372],220,[62,126,126,126,126],25);
    footer(s,'Sources: the four versioned papers in the notes and reference slide. This is a scope comparison.');
  }
  {
    const s=slide('The improvement must survive the whole task',
      'A workflow change should be judged against the complete task. Parallel search can reduce elapsed time while increasing total requests or model tokens. Combining model-generation duties can reduce repeated context but make a larger request harder, increasing repair cost. Reusing a record saves a read only while its validity assumptions hold. Selecting a cheaper model can change answer quality. For each candidate workflow, measure task success or quality together with end-to-end time and total resource cost, including failed attempts, recovery and any preparation cost that must be amortized. The table lists potential effects to evaluate, not universal wins or measured results of this deck.',[R.jit,R.pro,R.flow,R.anthropic]);
    table(s,[['Change','Potential saving','What must be checked'],['Run independent work together','Shorter elapsed time','Task quality, dependencies\nand total resource use'],['Generate several duties\nin one model request','Fewer model round trips\nand repeated context','Completion and repair costs\nfor the larger request'],['Reuse an earlier observation','Fewer external reads','Completeness, freshness\nand access conditions'],['Use a smaller model / budget','Lower model cost\nor latency','End-to-end answer quality']],[430,470,572],220,[62,126,126,126,126],26);
    footer(s,'Trade-offs grounded in the cited workflow systems. No new speedup or cost measurements.');
  }
  {
    const s=slide('The connection to our compiler investigation',
      'There are two separate optimization objects in our project context. Improving a candidate IR/kernel concerns the performance of generated code. Improving the investigation workflow concerns the resources needed to search and evaluate candidates. For example, once the next build/check/measurement sequence is determined, the framework could run eligible deterministic stages without a fresh model decision between each one. Failures return diagnostics; measurements run only when the configured checks make them eligible. An agent can still decide what IR edit to try next. This slide is an illustrative design connection, not a claim that a new feature is implemented or that a particular validation/metric policy has been settled. Any saving must be tested with the quality of findings and total investigation cost.',[]);
    sub(s,'Improve the generated code','Search for a better IR rewrite\nor compilation choice.',64,194,700,110);
    sub(s,'Improve the investigation process','Reduce repeated orchestration\nand unnecessary work.',856,194,680,110);
    rule(s,64,398,1472);
    text(s,'Known sequence label','An already determined experiment sequence',64,450,1472,43,{size:30,bold:true});
    row(s,['Build\nthe candidate','Run required\nchecks','Measure when\neligible','Record outcome\nand diagnostics'],530,['tool','tool','tool','code']);
    text(s,'Model role','The framework can execute known steps. The agent makes the next choice when new reasoning is needed.',64,718,1472,78,{size:28,color:P.blue});
    footer(s,'Illustrative connection to AscendNPU-IR research. This slide does not declare implementation status.');
  }
  {
    const s=slide('Sources and deeper reading',
      'The deck simplifies the examples for learning. Agent JIT and AgentPRO supply benchmark tasks in simulated application environments. Anthropic supplies a production engineering account. FlowCompile supplies model/budget configuration search over evaluated benchmark workflows. The Stanford/Gimlet paper supplies the heterogeneous graph/MLIR proposal with preliminary evaluation. Invoice allocation and the Ascend investigation sequence are explicitly our illustrations. Open the reference companion in the repository for original figures, pinned implementation reviews and additional questions. No cited benchmark was reproduced.',[R.jit,R.pro,R.anthropic,R.flow,R.hetero]);
    const entries=[
      ['Agent JIT: food comparison and executable plans','Winston et al. (2026). arXiv:2605.21470v2',R.jit],
      ['AgentPRO: guarded reuse and generation boundaries','Ren and Wang (2026). arXiv:2611.00628v1',R.pro],
      ['Claude Research: parallel investigations','Anthropic engineering account, 13 June 2025',R.anthropic],
      ['FlowCompile: configuration before deployment','Li et al. (2026). arXiv:2605.13647v1',R.flow],
      ['Agent graphs and heterogeneous placement','Asgar, Nguyen and Katti (2025). arXiv:2507.19635v1',R.hetero]
    ];
    entries.forEach(([title,detail,url],i)=>{const y=186+i*116;text(s,title,title,64,y,1472,43,{size:30,bold:true,color:P.blue,url});text(s,title+' source',detail,64,y+49,1472,43,{size:25,url});});
    text(s,'Source interaction','Click a source title to open it. Full explanations and URLs are also in the speaker notes.',64,782,1472,38,{size:23,color:P.muted});
  }
}
