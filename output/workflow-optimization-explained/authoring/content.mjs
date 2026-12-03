import fs from 'node:fs/promises';
const D=JSON.parse(await fs.readFile(new URL('./examples.json',import.meta.url),'utf8'));
const counts=D.stores.map(s=>s.review_count),matches=counts.filter(n=>n<20),count=matches.length;
const alternate=D.alternate_review_counts.filter(n=>n<20).length;
const ids=D.playlist.song_ids.join(', '),inv=D.invoice;
const subtotal=inv.quantity*inv.unit_price_eur,vat=subtotal*inv.vat_fraction,total=subtotal+vat;
if(count!==3||alternate!==4||total!==inv.stated_total_eur)throw new Error('Worked-example data is inconsistent.');
const R={jit:'https://arxiv.org/abs/2605.21470v2',jitFull:'https://arxiv.org/html/2605.21470v2',pro:'https://arxiv.org/abs/2611.00628v1',proFull:'https://arxiv.org/html/2611.00628v1',flow:'https://arxiv.org/abs/2605.13647v1',hetero:'https://arxiv.org/abs/2507.19635v1',cake:'https://arxiv.org/abs/2608.12629v1',anthropic:'https://www.anthropic.com/research/multi-agent-research-system'};

export function addSlides({slide,text,rule,footer,node,arrow,table,sub,P}){
  {
    const s=slide('Workflow optimization explained',
      'This revision explains workflow optimization through concrete requests, returned records and code changes. The restaurant task and plan examples come from Agent JIT Appendix F; store names and review counts are illustrative input fixtures. The music-library rewrite is adapted from AgentPRO section 4.4, with illustrative song IDs. The invoice is a constructed business example. FlowCompile assignments are transcribed from the authors\' Figure 1. The parallel research example uses real paper facts but is an authored assignment, not a captured multi-agent run. No runtime or cost result was measured for this deck.',[],true);
    text(s,'Cover title','Workflow optimization\nexplained',64,140,1472,220,{size:76,bold:true,color:'#FFFFFF'});
    text(s,'Cover description','Worked requests, returned data and code changes',64,424,1400,100,{size:35,color:'#DCE7F4'});
    text(s,'Cover context','Concrete examples with full explanations in the speaker notes',64,714,1400,46,{size:24,color:'#DCE7F4'});
  }
  {
    const s=slide('One request, five records, one answer',
      `Agent JIT Appendix F uses a task asking how many of the first five restaurants have fewer than twenty reviews. Here we provide a complete illustrative input: ${counts.join(', ')}. The names and numbers are invented fixtures, not captured benchmark output. A list tool returns records; ordinary code filters the counts below twenty and obtains ${count}. The three matching values are ${matches.join(', ')}. This is the concrete computation whose orchestration can be optimized. A model may help generate the procedure, but seeing each number is not required to write the filter. The table shows projected fields from a tool response, not the full API schema.`,[R.jitFull+'#A6']);
    text(s,'Request','Request: count restaurants with fewer than 20 reviews in the first five results.',64,170,1472,72,{size:30,color:P.blue});
    text(s,'Tool result label','Tool response: projected fields',64,278,700,43,{size:29,bold:true});
    table(s,[['Restaurant','review_count','Below 20?'],...D.stores.map(s=>[s.name,String(s.review_count),s.review_count<20?'Yes':'No'])],[300,220,180],340,[56,64,64,64,64,64],27);
    text(s,'Counting label','Ordinary code',884,278,652,43,{size:29,bold:true});
    text(s,'Filter code','counts = [8, 27, 12, 40, 19]\nmatches = [n for n in counts\n           if n < 20]\nlen(matches)   # 3',884,340,652,204,{size:25,mono:true,fill:P.tint,pad:18});
    node(s,'Answer: 3 of the first 5 qualify.',884,590,652,100,'code',{size:30});
    text(s,'Matching values','Matching counts: 8, 12, 19',884,716,652,43,{size:28,color:P.green});
    footer(s,'Task adapted from Agent JIT Appendix F. Names and counts are illustrative fixtures, not paper results.',R.jitFull+'#A6');
  }
  {
    const s=slide('One unnecessary model call, removed',
      'Agent JIT Appendix F presents a valid but suboptimal plan that computes a count, then invokes ai_eval merely to express the known number. Its selected code-plan example formats the answer using ordinary code. This slide isolates that final difference and holds the five input records fixed; it does not equate the full paper plans, which also differ in their selection/navigation code. The count is already three. On the left an extra model request is asked to turn that number into text. On the right a formatted string does that directly. Plan generation may still use a model. The saving being illustrated is the removal of this execution-time formatting request, not the elimination of all LLM use or a measured speedup.',[R.jitFull+'#A6']);
    text(s,'Known value','The computation has already produced count = 3.',64,170,1472,60,{size:31,color:P.blue});
    text(s,'Before label','Before: ask the model to report 3',64,276,700,43,{size:30,bold:true,color:P.purple});
    text(s,'After label','After: format the known value',856,276,680,43,{size:30,bold:true,color:P.green});
    text(s,'Before code','result = await ai_eval(\n    "Report how many qualify",\n    count=count\n)',64,344,700,222,{size:27,mono:true,fill:P.lightPurple,pad:22});
    text(s,'After code','result = f"{count} of 5 qualify."',856,344,680,222,{size:27,mono:true,fill:P.lightGreen,pad:22});
    text(s,'Before event','An additional model request\nis made during execution.',64,606,700,95,{size:28});
    text(s,'After value','Output: "3 of 5 qualify."\nOrdinary string formatting.',856,606,680,95,{size:28});
    text(s,'What changed','The number is already known. Only the way it becomes text changes.',64,744,1472,50,{size:29,color:P.blue});
    footer(s,'Adapted from Agent JIT Appendix F, Plans B/C. Plan-generation model calls are outside this excerpt.',R.jitFull+'#A6');
  }
  {
    const s=slide('Generated code, executed with new data',
      `This code adapts Agent JIT Appendix F Plan C. Tool names and the counting logic follow the paper, while the output wording is shortened. The model writes the procedure before these illustrative records arrive. At execution, goto_home establishes the home-page state and list_all_stores supplies structured records. The same loop counts ${count} qualifying entries in the first fixture and ${alternate} in the second fixture, without regenerating the plan. This is why a data dependency need not imply another model decision. Failures, absent fields and additional interface conditions still require handling; this excerpt explains the successful path rather than providing a complete application.`,[R.jitFull+'#A6']);
    text(s,'Code premise','The model writes this procedure before the review counts arrive.',64,170,1472,72,{size:30,color:P.blue});
    text(s,'Generated program label','Generated program, adapted from Plan C',64,270,850,43,{size:29,bold:true});
    text(s,'Generated program','await goto_home()\nstores = await list_all_stores(detailed=True)\ncount = 0\nfor store in stores.items[:5]:\n    if store.review_count is not None:\n        if store.review_count < 20:\n            count += 1\nresult = f"{count} of 5 qualify."',64,336,850,366,{size:25,mono:true,fill:P.tint,pad:20});
    text(s,'Data arriving label','Data arriving during execution',994,270,542,72,{size:29,bold:true});
    text(s,'First input','First input:\n[8, 27, 12, 40, 19]\ncount = 3',994,368,542,138,{size:27,mono:true,color:P.green});
    text(s,'Second input','Another input:\n[1, 2, 3, 4, 25]\ncount = 4',994,562,542,138,{size:27,mono:true,color:P.green});
    text(s,'Input distinction','A new input changes the result. It does not necessarily require a new model decision.',64,748,1472,52,{size:28,color:P.blue});
    footer(s,'Agent JIT Appendix F supplies the plan. Both input arrays are illustrative, not measured traces.',R.jitFull+'#A6');
  }
  {
    const s=slide('Parallel research with concrete assignments',
      'This is a worked research request using real paper facts: compare the object edited by CAKE with the object compiled by Agent JIT. One research task reads CAKE sections 2–4 and returns GPU schedules with its source. Another reads Agent JIT section 3 and returns executable tool plans with its source. The lead can combine those two sourced records into the displayed distinction. The assignments can proceed independently because neither paper fact requires the other task to finish. This is an authored assignment illustrating the orchestrator/worker pattern described in Anthropic\'s production Research account, not a captured Claude execution or a new performance result. The short comparison concerns one aspect of each system, not their full architectures.',[R.anthropic,R.cake,R.jit]);
    text(s,'Research request','Request: explain how CAKE and Agent JIT differ.',64,170,1472,60,{size:31,color:P.blue});
    const req=node(s,'Compare\nCAKE and Agent JIT',64,422,320,122,'model',{size:29});
    const a=node(s,'Read: CAKE v1, §§2–4\nReturn: edits = GPU schedules',548,300,510,136,'tool',{size:26});
    const b=node(s,'Read: Agent JIT v2, §3\nReturn: compiles = tool plans',548,578,510,136,'tool',{size:26});
    const out=node(s,'Sourced comparison\nCAKE: kernel schedules\nAgent JIT: agent plans',1220,405,316,156,'code',{size:25});
    arrow(s,req,a,{kind:'elbow'});arrow(s,req,b,{kind:'elbow'});arrow(s,a,out,{kind:'elbow'});arrow(s,b,out,{kind:'elbow'});
    text(s,'Research effect','The independent readings can overlap. Their source references travel with the findings.',64,754,1472,50,{size:28,color:P.blue});
    footer(s,'Worked assignment using real papers. Pattern: Anthropic Research. This is not a captured agent run.',R.anthropic);
  }
  {
    const s=slide('Reuse playlist IDs instead of fetching them again',
      `AgentPRO section 4.4 replaces a restricted playlist read with a current membership-ID view. This slide gives that operation a concrete illustrative value: p.song_ids contains ${ids}. The before and after excerpts keep the ID consumer unchanged. Both populate the candidate set with the same three IDs under the stated assumptions; the after view does not claim to reproduce every field of a playlist response. The replacement is permitted only for the supported ID-only consumer and valid current membership/authorization/data scope. The original API remains a fallback. The paper's Figure 2 reports four playlist reads removed with 79 song-detail reads retained; the song IDs displayed here are invented fixtures rather than those task IDs.`,[R.proFull+'#S4.SS4']);
    text(s,'Known membership',`Current library record: p.song_ids = [${ids}]`,64,170,1472,60,{size:30,color:P.blue});
    text(s,'Read before label','Before: fetch the playlist response',64,278,700,43,{size:29,bold:true});
    text(s,'Read after label','After: construct the required ID view',856,278,680,43,{size:29,bold:true});
    text(s,'Read before code','response = read_playlist(p)\nids.update(\n    song["id"]\n    for song in response["songs"]\n)',64,346,700,248,{size:25,mono:true,fill:P.pale,pad:20});
    text(s,'Read after code','response = membership_id_view(p)\nids.update(\n    song["id"]\n    for song in response["songs"]\n)',856,346,680,248,{size:25,mono:true,fill:P.lightGreen,pad:20});
    text(s,'Read before output',`Candidate IDs: {${ids}}`,64,628,700,50,{size:29,color:P.green});
    text(s,'Read after output',`Candidate IDs: {${ids}}`,856,628,680,50,{size:29,color:P.green});
    text(s,'Read guard','Valid for ID-only consumers and still-valid membership.\nIf another field or a fresh read is required, retain the original API call.',64,724,1472,78,{size:27});
    footer(s,'Adapted from AgentPRO §4.4. IDs are illustrative; this is a restricted view, not full-response equivalence.',R.proFull+'#S4.SS4');
  }
  {
    const s=slide('An invoice becomes fields, arithmetic and a check',
      `This constructed invoice has ${inv.quantity} units at €${inv.unit_price_eur}, a twenty-percent VAT rate, order ${inv.order} and a stated total of €${inv.stated_total_eur}. A model can extract fields from an unfamiliar document. Ordinary software can then compare the extracted quantity/unit price with the purchase order and compute subtotal €${subtotal}, VAT €${vat} and total €${total}. Those checks expose specific reasons an extracted record may be wrong, instead of asking a model to repeat exact arithmetic. The example is illustrative, not a FlowCompile deployment or tax/accounting guidance. The connection to workflow optimization is allocating interpretation to a suitable model and deterministic checks to ordinary software.`,[R.flow]);
    text(s,'Invoice task','Sample task: extract this invoice and check it against purchase order PO-17.',64,170,1472,72,{size:30,color:P.blue});
    text(s,'Invoice record label','Extracted invoice record',64,278,700,43,{size:29,bold:true,color:P.purple});
    text(s,'Invoice record',`invoice: ${inv.id}\norder: ${inv.order}\nquantity: ${inv.quantity}\nunit_price: €${inv.unit_price_eur}.00\nVAT: 20%\nstated_total: €${total}.00`,64,344,700,330,{size:29,mono:true,fill:P.lightPurple,pad:22});
    text(s,'Purchase order label','Database result and exact checks',856,278,680,43,{size:29,bold:true});
    table(s,[['Field','Invoice','PO-17'],['Quantity','10','10'],['Unit price','€12','€12']],[250,215,215],344,[54,66,66],26,856);
    text(s,'Invoice arithmetic',`10 × €12 = €${subtotal}\n€${subtotal} × 20% = €${vat}\n€${subtotal} + €${vat} = €${total}`,856,558,680,127,{size:29,mono:true});
    node(s,`Stated total €${total}: matches`,856,714,680,72,'code',{size:29});
    text(s,'Invoice allocation','A model extracts the fields. Code performs the comparisons and arithmetic.',64,732,700,70,{size:26,color:P.blue});
    footer(s,'Constructed invoice and purchase-order values. This is not a reported FlowCompile deployment.',R.flow);
  }
  {
    const s=slide('FlowCompile returns concrete model assignments',
      'The assignments in this table are transcribed from the two example configurations drawn in FlowCompile Figure 1. The five roles remain recognizable, but the selected model size and reasoning-budget label differ. Configuration A uses Qwen3-1.7B/Low for the detailed generator, generator and refiner; its programmer uses 4B/Low and its ensembler 8B/Low. The other illustrated configuration uses 4B/High, 8B/High, 14B/Low, 4B/Low and 8B/High respectively. These are authors\' illustration values, not measured speed/accuracy results extracted from a specific evaluation run. FlowCompile profiles/searches choices and retains configurations for different operating preferences. Low and High here are the budget labels shown in that figure.',[R.flow+' (Figure 1, PDF p.4)']);
    text(s,'Configuration input','Same five roles. Each role receives a model and a reasoning-budget choice.',64,170,1472,72,{size:30,color:P.blue});
    table(s,[['Sub-agent role','Configuration A: model / budget','Configuration B: model / budget'],...D.flowcompile_figure1.rows],[430,521,521],270,[62,92,92,92,92,92],26);
    footer(s,'Exact assignments from the authors\' Figure 1. These illustrate configurations, not measured timings.',R.flow);
  }
  {
    const s=slide('A concrete tool call rejected before execution',
      'Agent JIT Appendix F Plan A lists stores and then calls get_store_details without navigating to a store. The list tool leaves page_type at home, while get_store_details requires store. The first excerpt therefore illustrates the paper\'s rejected state-flow pattern. The right excerpt adds goto_store using an ID already obtained from the list response; it is an illustrative correction satisfying this particular state requirement, not the complete selected paper plan or a proof of every condition. A legal call can still be unnecessary: when the list result already contains the needed review_count, the counting plan can avoid fetching details altogether. This separates correctness of composition from whether the extra work is useful.',[R.jitFull+'#A6']);
    text(s,'State requirement','get_store_details() requires page_type = "store".',64,170,1472,60,{size:30,color:P.blue});
    text(s,'Rejected plan label','Rejected pattern from Plan A',64,278,700,43,{size:29,bold:true,color:P.amber});
    text(s,'Corrected plan label','Add the missing navigation',856,278,680,43,{size:29,bold:true,color:P.green});
    text(s,'Rejected excerpt','stores = await list_all_stores(\n    detailed=True)\n# page_type = "home"\ndetails = await get_store_details()',64,346,700,230,{size:25,mono:true,fill:P.pale,pad:20});
    text(s,'Corrected excerpt','await goto_store(store.id)\n# page_type = "store"\ndetails = await get_store_details()',856,346,680,230,{size:25,mono:true,fill:P.lightGreen,pad:20});
    text(s,'Rejected outcome','Reject: the current page is home.\nThe call requires a store page.',64,610,700,93,{size:28});
    text(s,'Corrected outcome','Given an ID from the list result,\nthis state requirement is satisfied.',856,610,680,93,{size:28});
    text(s,'Another possible improvement','If the list already contains review_count, the extra details call can be avoided.',64,750,1472,50,{size:28,color:P.blue});
    footer(s,'Agent JIT Appendix F supplies the rejected pattern. The navigation correction is an adapted excerpt.',R.jitFull+'#A6');
  }
  {
    const s=slide('What the research artifacts look like',
      'The table anchors each approach in an artifact rather than a generic optimizer box. Stanford/Gimlet Figure 7 illustrates decomposing llm.call into lower-level prefill/decode and communication operations. FlowCompile Figure 1 shows a concrete model/budget assignment for the programmer role. Agent JIT Appendix F shows returning a known count through ordinary string formatting. AgentPRO section 4.4 describes replacing a restricted playlist read with a membership-ID view. The excerpts are representative and abbreviated; they are not complete runnable inputs to one shared compiler. The Stanford/Gimlet representation remains an architecture illustration with preliminary evaluation.',[R.hetero,R.flow,R.jitFull+'#A6',R.proFull+'#S4.SS4']);
    table(s,[['Work','Representative artifact / change','What the example is'],['Stanford / Gimlet','llm.call becomes expert.tp.prefill,\nexpert.tp.decode and communication','Figure 7\narchitecture illustration'],['FlowCompile','Programmer = Qwen3-4B\nReasoning budget = Low','Configuration A\nin Figure 1'],['Agent JIT','result = f"{count} of 5 qualify."\nreplaces an execution-time ai_eval call','Adapted counting\nexample, Appendix F'],['AgentPRO','read_playlist(p)\nbecomes membership_id_view(p)','Restricted rewrite\nin §4.4']],[300,800,372],220,[62,126,126,126,126],25);
    footer(s,'Abbreviated artifacts from the versioned papers. Full explanations and links are in the notes.');
  }
  {
    const s=slide('Checks on the worked examples',
      'These constructed counterexamples show why a workflow rewrite needs more than a shorter-looking execution. If review_count is twenty, the under-twenty condition must be false; changing the comparison to less-than-or-equal would count the wrong record. A playlist ID-only view cannot satisfy a later request for the playlist name, so the original read must remain or be used as fallback. get_store_details cannot run in the home state under the paper\'s contract. If an invoice extractor returns quantity one for the constructed purchase order requiring ten, the exact comparison should flag the mismatch. These are illustrative checks based on the worked records and source contracts, not a newly executed evaluation suite or a general proof of workflow equivalence.',[R.jitFull+'#A6',R.proFull+'#S4.SS4']);
    table(s,[['Concrete input','Shortcut or mistake','Required outcome'],['review_count = 20','Use n <= 20\nfor the “under 20” task','Reject the change:\n20 does not qualify'],['Consumer needs playlist.name','Supply only the ID view\n{17, 23, 41}','Retain/fall back to the read\nthat provides the needed field'],['Current page_type = "home"','Call get_store_details()','Reject until the required\nstore-page state holds'],['PO quantity = 10\nExtracted quantity = 1','Trust the extraction\nwithout comparison','Flag 10 != 1\nand correct or review it']],[430,500,542],220,[62,126,126,126,126],26);
    footer(s,'Constructed failure cases, not measurements. State/read contracts follow Agent JIT and AgentPRO.');
  }
  {
    const s=slide('One candidate, explicit execution and feedback',
      'This is a concrete illustrative connection to our compiler-investigation framework, not an implemented API or captured report. The pseudocode states the already-determined procedure for a candidate: compile, check if compilation succeeded, validate under the configured fixture policy and measure only an eligible artifact. The sample branch has build.exit_code equal to one and an illustrative undefined-SSA diagnostic. The procedure returns that diagnostic instead of starting validation or an NPU measurement. An agent may then reason about another edit. This demonstrates what can run deterministically between model decisions; it does not settle the project\'s validation modes, metric, report schema or hardware integration.',[]);
    text(s,'Candidate identity','Illustrative input: candidate-007.mlir',64,170,1472,60,{size:30,color:P.blue});
    text(s,'Procedure label','A known experiment procedure',64,278,850,43,{size:29,bold:true});
    text(s,'Procedure','build = compile(candidate)\nif build.exit_code != 0:\n    return feedback(build.stderr)\ncheck = validate(build.artifact)\nif not check.ok:\n    return feedback(check.details)\nreturn record(measure(build.artifact))',64,346,850,346,{size:25,mono:true,fill:P.tint,pad:20});
    text(s,'Sample branch label','One concrete branch',994,278,542,43,{size:29,bold:true});
    text(s,'Sample branch','build.exit_code = 1\n\nerror: undefined\nSSA value %17',994,346,542,205,{size:26,mono:true,color:P.amber});
    text(s,'Sample outcome','Return the diagnostic.\nValidation and NPU\nmeasurement do not start.',994,610,542,115,{size:28,color:P.blue});
    text(s,'Decision boundary','The next model decision can use the actual failure, rather than choosing each known step.',64,754,1472,48,{size:27});
    footer(s,'Illustrative procedure and diagnostic. This is neither a captured run nor an implementation claim.');
  }
  {
    const s=slide('Sources and deeper reading',
      'The main code examples are adapted from Agent JIT Appendix F and AgentPRO section 4.4. FlowCompile Figure 1 supplies exact example model assignments. The parallel assignment uses sourced facts from CAKE and Agent JIT to illustrate the pattern in Anthropic\'s Research account. Stanford/Gimlet Figure 7 supplies the lower-level agent representation example. Review counts, store names, song IDs, invoice values and the candidate failure are explicitly constructed fixtures. They are not experimental measurements or captured model/tool outputs. All tables, code and diagrams remain editable.',[R.jitFull+'#A6',R.proFull+'#S4.SS4',R.flow,R.anthropic,R.cake,R.hetero]);
    const entries=[
      ['Agent JIT: actual code-plan examples','Appendix F: rejected call, unnecessary ai_eval and selected code plan',R.jitFull+'#A6'],
      ['AgentPRO: the supported playlist-read rewrite','§4.4 and Figure 2: ID-only consumers, guards and fallback',R.proFull+'#S4.SS4'],
      ['FlowCompile: example model/budget assignments','Figure 1, PDF p.4',R.flow],
      ['Anthropic Research: parallel investigation pattern','Production engineering account, 13 June 2025',R.anthropic],
      ['CAKE: agent-authored GPU schedules','§§2–4, arXiv:2608.12629v1',R.cake],
      ['Stanford / Gimlet: decomposed agent representation','Figure 7, arXiv:2507.19635v1',R.hetero]
    ];
    entries.forEach(([title,detail,url],i)=>{const y=180+i*101;text(s,title,title,64,y,1472,40,{size:29,bold:true,color:P.blue,url});text(s,title+' source',detail,64,y+45,1472,44,{size:24,url});});
    text(s,'Source interaction','Click a source title to open it. Input fixtures and fuller explanations accompany the deck.',64,802,1472,38,{size:22,color:P.muted});
  }
}
