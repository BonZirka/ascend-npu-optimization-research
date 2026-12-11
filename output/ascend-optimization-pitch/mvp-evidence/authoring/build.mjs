import fs from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
import crypto from 'node:crypto';
import {createRequire} from 'node:module';
import {fileURLToPath,pathToFileURL} from 'node:url';

const here=path.dirname(fileURLToPath(import.meta.url));
const moduleRoot=process.env.RUNTIME_NODE_MODULES;
const skill=process.env.PRESENTATIONS_SKILL_DIR;
const python=process.env.RUNTIME_PYTHON;
if(!moduleRoot||!skill||!python) throw new Error('Set RUNTIME_NODE_MODULES, PRESENTATIONS_SKILL_DIR and RUNTIME_PYTHON from the bundled workspace dependencies.');
const runtimeRequire=createRequire(path.join(moduleRoot,'package.json'));
const {Presentation,PresentationFile}=await import(pathToFileURL(runtimeRequire.resolve('@oai/artifact-tool')).href);
const {finalizePresentation,applyPresentationChartFont}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')).href);
const root=process.env.MVP_BUILD_ROOT?path.resolve(process.env.MVP_BUILD_ROOT):await fs.mkdtemp(path.join(os.tmpdir(),'aof-mvp-evidence-'));
const out=process.env.MVP_OUTPUT_DIR?path.resolve(process.env.MVP_OUTPUT_DIR):path.join(root,'final');
const reference=process.env.MVP_SOURCE_DECK||path.resolve(here,'../../ascend-optimization-technical.pptx');
const evidence=JSON.parse(await fs.readFile(path.join(here,'evidence.json'),'utf8'));
const refHash=crypto.createHash('sha256').update(await fs.readFile(reference)).digest('hex');
if(refHash!==evidence.source_deck_sha256) throw new Error('Reference deck changed; inspect it before updating the recorded style reference.');
const P={bg:'#FCFDFF',ink:'#203248',blue:'#245994',muted:'#4B6178',line:'#B8C8D9',tint:'#EDF3F9',amber:'#85530B',pale:'#FFF0CF',green:'#246553',lightGreen:'#EDF7F2',red:'#9C3F36',lightRed:'#FBEFEC'};
const FONT='Arial',MONO='Courier New',none={width:0,fill:'none',style:'solid'};
const deck=Presentation.create({slideSize:{width:1600,height:900}});
function text(s,name,value,x,y,w,h,o={}){
 const sh=s.shapes.add({name,geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:o.bg||'none',line:none});
 sh.text=value;
 sh.text.style={typeface:o.mono?MONO:FONT,fontSize:o.size||27,color:o.color||P.ink,bold:!!o.bold,alignment:o.align||'left',verticalAlignment:o.middle?'middle':'top',wrap:'square',autoFit:'none',insets:o.pad??0};
 return sh;
}
function rule(s,x,y,w,color=P.line){return s.shapes.add({name:'Rule',geometry:'rect',position:{left:x,top:y,width:w,height:1.4},fill:color,line:none});}
function slide(title,notes){
 const s=deck.slides.add();s.background.fill=P.bg;
 text(s,'Title',title,60,36,1480,82,{size:45,bold:true});rule(s,60,130,1480,P.blue);
 s.speakerNotes.text=notes;
 text(s,'Slide number',`${deck.slides.items.length} / 2`,1450,860,90,28,{size:18,color:P.muted,align:'right'});
 return s;
}
function row(s,label,body,y){
 text(s,label,label,60,y,295,58,{size:27,bold:true,color:P.blue,middle:true});
 text(s,label+' explanation',body,390,y,1150,58,{size:27,middle:true});
}

{
 const s=slide('An agent found redundant work in Ascend IR',
`A concrete local optimization, not an illustrative proposed case. PD-1972 is a mixed AIC/AIV float32 GEMM-reduction kernel with scalar multiplication, bias and stride-3 output. The captured specialization has M=32, N=128, K=128, block sizes 16x16x32. The agent's s124 accepted edit deletes exactly one zero-fill call (plus the final newline); it does not restructure an arithmetic loop.\n\nThe displayed code is a shortened MLIR excerpt, not a standalone parseable program: callee and buffer aliases are renamed, signatures/types and other surrounding operations are omitted. @zero_fill is @n6_pd1972_combination_kernel_mix_aiv_fused_1_outlined_vf_0, @row_sum is @n6_pd1972_combination_kernel_mix_aiv_outlined_vf_1. %src/%dst represent the source/destination subviews for the copy, and %dst also names their underlying filled/reduced allocation for readability. These views cover identical full extents in this case. All original synchronization remains.\n\nFor N-loop i=0..7, t=16*i, width=min(t+16,max(t,128))-t=16. The fill and copy destination cover UB bytes [3744,4256); the copy source covers [3232,3744), disjoint. No read of the filled values intervenes. The zero-fill callee performs only local views/masks/stores and has no GM, CTRL or synchronization effects. Thus all 512 bytes are overwritten before the first consumer, justifying this local dead-store elimination at the stated IR memory/sequencing semantics. The full combined candidate still has other unresolved correctness obligations.\n\nSources (repository-relative): output/pd1972-seq3-edits/s124.diff; s124.before.mlir; s124.after.mlir; semantic-review/README.md and check_ranges.py. Archive: experiments/pd1972-gated-lineage-final.aof, keys optchain/step-124.mlir and optchain/sequence/s124.mlir. Semantic review commit fe5ac71.`);
 text(s,'Case','PD-1972: float32 GEMM + row reduction + bias   |   M = 32, N = K = 128',60,165,1480,45,{size:28,color:P.muted});
 text(s,'Before heading','Original optimized IR',60,238,710,44,{size:31,bold:true,color:P.blue});
 text(s,'After heading',"Agent's rewrite",830,238,710,44,{size:31,bold:true,color:P.green});
 text(s,'Deleted zero fill','call @zero_fill(%dst)',60,300,710,45,{size:26,mono:true,color:P.red,bg:P.lightRed,pad:{left:12,right:8,top:7,bottom:0}});
 text(s,'Removed operation label','Zero-fill call removed',830,300,710,45,{size:25,bold:true,color:P.green,bg:P.lightGreen,pad:{left:12,right:8,top:7,bottom:0}});
 const retained='hivm.hir.sync_block_wait\n  [<VECTOR>, <PIPE_FIX>, <PIPE_V>] flag = 0\nhivm.hir.copy ins(%src) outs(%dst)\ncall @row_sum(%dst, %sum)';
 text(s,'Original retained operations',retained,60,345,710,170,{size:25,mono:true,bg:P.tint,pad:12});
 text(s,'Candidate retained operations',retained,830,345,710,170,{size:25,mono:true,bg:P.tint,pad:12});
 text(s,'Proof heading','Why removing the fill preserves values',60,568,1480,48,{size:31,bold:true,color:P.blue});
 row(s,'Full overwrite','All 8 × 16 f32 values are copied before the first read: 512 bytes replaced.',635);
 rule(s,60,704,1480);
 row(s,'Bounds and ordering','Copy width is 16 in all eight N-tile iterations; existing waits and sets remain.',715);
 text(s,'Scope','Local correctness argument for s124; this does not certify every edit in the combined candidate.',60,795,1480,48,{size:24,color:P.amber,middle:true});
 text(s,'Excerpt disclosure','Source: archived s124 before/after. MLIR excerpt: aliases shortened; signatures and other operations omitted.',60,844,1360,30,{size:18,color:P.muted});
}
{
 const s=slide('IR edits compiled and executed on an Ascend NPU',
`This supports technical feasibility of the framework's IR-edit / compile-continuation / device-comparison path for one captured case, not a universal correctness, performance or labor-saving claim. The edited IR was already within the Ascend pipeline, not the earliest HIVMC input suggested in the original prototype. The original captured compiler build is 259b7509be87 (2026-11-12). Baseline object prefix 84f8405ebdb268e7; combined seq3 candidate ffcc7409396ae2d1. Five selected boundaries were attempted: s124/s142/s148/s156 were accepted by compilation plus structural synchronization checks; s152 was not accepted after failed attempts including a synchronization-gate rejection. Acceptance is not an equivalence proof; the gate checks structural patterns, not all stall behaviors. No claim is made that it proves absence of stalls.\n\nDevice record: RESULTS.md Follow-up 25 addendum 6, 2026-12-11. Ascend950PR device 0, CANN 9.3.0, M32 N128 K128 float32. Both stock and combined candidate passed the same torch-reference check, random seed 7, atol=rtol=1e-3. Five alternating stock/candidate rounds, 5 warmup and 30 timed iterations per run. Timed fixture includes allocating/zeroing output and host launch work, followed by device synchronization; therefore the metric is launch-path time per iteration, not isolated NPU kernel latency. Values are recorded experiment results, not fresh measurements for these slides. Round labels 1..5 correspond to recorded 0..4. Stock µs [17.2,17.3,17.0,19.2,16.4]; candidate [15.1,18.6,16.5,16.9,14.9]. Medians 17.2 and 16.5 µs; ratio 0.9593, about 4.1% lower. Candidate is slower in one paired round; no significance estimate or isolated per-edit timing is available. The chart retains all five rounds to expose variability. This performance belongs to the whole edited lineage, not specifically the s124 deletion shown on slide 1.\n\nManual semantic review (fe5ac71) found an unreported A-row limit discrepancy (32 to 128) that allows extra reads on an expanded masked launch, plus scalar-load-hoisting assumptions about pointer validity and stable memory. The usual fixture launch does not expose either concern. Thus report a tested performance candidate and a defensible local optimization; do not call the whole lineage generally verified. Effort savings, broad kernel coverage and proof across input contracts remain unmeasured. Next MVP scope: supplied kernels, persisted comparisons, explicit contracts and engineer-reviewed findings.\n\nSources: research/opt-replay/RESULTS.md Follow-up 25 addendum 6; experiments/pd1972-gated-lineage-final.aof; output/pd1972-seq3-edits/sequence-records.json; output/pd1972-seq3-edits/semantic-review/README.md; output/pd1972-seq3-edits/semantic-review/fixture.py. The older REPORT-pd1972-gated-lineage.md contains inaccurate edit descriptions/safety claims; this slide uses audited edit evidence and recorded measurements instead.`);
 text(s,'Experiment scope','One captured kernel; existing compiler and passes reused without modifying the compiler.',60,165,1480,47,{size:28,color:P.muted});
 text(s,'Completed path heading','Completed path',60,238,650,44,{size:31,bold:true,color:P.blue});
 const stages=[
 ['IR search','5 pass boundaries; 4 accepted edits,\n1 rejected by the synchronization gate.'],
 ['Compilation','Remaining pass chain replayed;\nbinary emitted by hivmc.'],
 ['Device check','Stock and candidate passed one fixture\n(seed 7; atol = rtol = 10⁻³).']
 ];
 stages.forEach(([a,b],i)=>{const y=310+i*122;text(s,a,a,60,y,205,90,{size:27,bold:true,color:P.blue,middle:true});text(s,a+' evidence',b,285,y,475,90,{size:25,middle:true});if(i<2)rule(s,60,y+103,700);});
 text(s,'Chart heading','Recorded launch-path time (µs/iteration)',820,238,720,44,{size:29,bold:true,color:P.blue});
 const chart=s.charts.add('line',{
  name:'Five interleaved comparison rounds',position:{left:820,top:290,width:720,height:255},
  categories:evidence.rounds_ms.map(v=>'Round '+v.round),
  series:[
   {name:'Stock',values:evidence.rounds_ms.map(v=>Number((v.stock*1000).toFixed(1))),line:{style:'solid',fill:P.blue,width:2.5},marker:{symbol:'circle',size:7,fill:P.blue}},
   {name:'Candidate',values:evidence.rounds_ms.map(v=>Number((v.candidate*1000).toFixed(1))),line:{style:'solid',fill:P.green,width:2.5},marker:{symbol:'circle',size:7,fill:P.green}}
  ],
  hasLegend:true,legend:{position:'bottom',overlay:false,textStyle:{typeface:FONT,fontSize:19,fill:P.ink}},
  lineOptions:{smooth:false},
  xAxis:{textStyle:{typeface:FONT,fontSize:18,fill:P.muted},line:{style:'solid',fill:P.line,width:1},majorGridlines:null},
  yAxis:{min:14,max:20,majorUnit:2,numberFormatCode:'0',textStyle:{typeface:FONT,fontSize:19,fill:P.muted},line:{style:'solid',fill:P.line,width:1},majorGridlines:{style:'solid',fill:'#DDE5EE',width:1}},
  chartFill:P.bg,plotAreaFill:P.bg,chartLine:none,plotAreaLine:none
 });
 applyPresentationChartFont(chart,{fontFamily:FONT});
 text(s,'Median result','17.2 → 16.5 µs',820,562,720,65,{size:46,bold:true,color:P.green});
 text(s,'Metric qualifier','Medians: ~4% reduction for the combined lineage.\nIncludes allocation and launch; not isolated kernel time.',820,632,720,66,{size:23,color:P.muted});
 text(s,'Validation limits','Validation limit: one fixture, no general equivalence proof. Review found a bounds discrepancy\nand a conditional scalar hoist. Expert-effort savings remain unmeasured.',60,728,1480,76,{size:24,color:P.amber,bg:P.pale,middle:true,pad:{left:16,right:16,top:0,bottom:0}});
 text(s,'MVP rationale','Proceed with a bounded MVP: supplied kernels, reproducible comparisons, and engineer review.',60,818,1480,40,{size:26,bold:true,color:P.blue});
}

await fs.mkdir(path.join(root,'.codex-finalizer'),{recursive:true});
await fs.mkdir(out,{recursive:true});
const candidate=path.join(root,'.codex-finalizer','candidate.pptx');
await(await PresentationFile.exportPptx(deck)).save(candidate);
await finalizePresentation({workspaceDir:root,candidatePath:candidate,finalPath:path.join(out,'mvp-evidence.pptx'),explicitTotalSlideCount:2,requiredNativeTableOwnerSlides:[],requiredNativeChartOwnerSlides:[2],materializeLiteralChartWorkbooks:true,pythonExecutable:python,integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','15240000,8572500','--validate-heading-fit'],fontPolicy:{basis:'reference',families:[FONT,MONO],referencePath:reference,referenceSha256:refHash},verifyArtifactToolImport:true,receiptPath:path.join(root,'.codex-finalizer','validation.json')});
for(const [i,s] of deck.slides.items.entries()){
 await fs.writeFile(path.join(root,`slide-${i+1}.png`),new Uint8Array(await(await deck.export({slide:s,format:'png',scale:1})).arrayBuffer()));
 await fs.writeFile(path.join(root,`slide-${i+1}.layout.json`),await(await s.export({format:'layout'})).text());
}
console.log('Created two editable evidence slides: '+out);
