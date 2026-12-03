import fs from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
import {createRequire} from 'node:module';
import {pathToFileURL,fileURLToPath} from 'node:url';
import {addSlides} from './content.mjs';

const moduleRoot=process.env.RUNTIME_NODE_MODULES,skill=process.env.PRESENTATIONS_SKILL_DIR,python=process.env.RUNTIME_PYTHON;
if(!moduleRoot||!skill||!python)throw new Error('Set bundled Node modules, Presentations skill and Python runtime paths.');
const requireRuntime=createRequire(path.join(moduleRoot,'package.json'));
const {Presentation,PresentationFile,FileBlob}=await import(pathToFileURL(requireRuntime.resolve('@oai/artifact-tool')).href);
const {finalizePresentation}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')).href);
const root=process.env.PITCH_BUILD_ROOT?path.resolve(process.env.PITCH_BUILD_ROOT):await fs.mkdtemp(path.join(os.tmpdir(),'workflow-explained-'));
const defaultSource=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..','workflow-optimization-explained.pptx');
const source=process.env.PRESENTATION_SOURCE||defaultSource;
const imported=await fs.stat(source).then(()=>true).catch(()=>false);
const deck=imported?await PresentationFile.importPptx(await FileBlob.load(source)):Presentation.create({slideSize:{width:1600,height:900}});
if(imported){
  if(deck.slides.items.length!==13)throw new Error('The source deck must have 13 slides.');
  const records=(await deck.inspect({kind:'table',maxChars:100000})).ndjson.split('\n').filter(Boolean).map(v=>JSON.parse(v)).filter(v=>v.kind==='table');
  deck.delete(records);
}
const P={bg:'#FCFDFF',ink:'#203248',blue:'#245994',muted:'#4B6178',line:'#B8C8D9',tint:'#EDF3F9',amber:'#85530B',pale:'#FFF0CF',green:'#246553',lightGreen:'#EDF7F2',purple:'#645184',lightPurple:'#F2EFF8'};
const FONT='Arial',MONO='Courier New',none={width:0,fill:'none',style:'solid'},N=13;
const outline=[],tableOwners=[];
function text(s,name,value,x,y,w,h,o={}){
  const sh=s.shapes.add({name,geometry:o.geometry||'textbox',position:{left:x,top:y,width:w,height:h},fill:o.fill||'none',line:o.border?{style:'solid',fill:o.border,width:1.5}:none,...(o.url?{hyperlink:{uri:o.url,isExternal:true}}:{})});
  sh.text=value;sh.text.style={typeface:o.mono?MONO:FONT,fontSize:o.size||28,color:o.color||P.ink,bold:!!o.bold,alignment:o.align||'left',verticalAlignment:o.middle?'middle':'top',wrap:'square',autoFit:'none',insets:o.pad??0};return sh;
}
function rule(s,x,y,w,color=P.line){return s.shapes.add({name:'Rule',geometry:'rect',position:{left:x,top:y,width:w,height:1.5},fill:color,line:none});}
function slide(title,notes,sources=[],cover=false){
  const s=imported?deck.slides.items[outline.length]:deck.slides.add();
  if(imported)s.shapes.deleteAll();
  s.background.fill=cover?P.ink:P.bg;
  if(!cover){text(s,'Title',title,64,38,1472,72,{size:44,bold:true});rule(s,64,130,1472,P.blue);}
  s.speakerNotes.text=notes+'\n\nSources\n'+sources.join('\n');outline.push({number:outline.length+1,title,notes,sources,cover});return s;
}
function footer(s,value,url){text(s,'Source and scope',value,64,824,1350,30,{size:17,color:P.muted,url});}
function node(s,label,x,y,w,h,kind='tool',o={}){
  const kinds={model:[P.lightPurple,P.purple],tool:[P.tint,P.line],code:[P.lightGreen,P.green],attention:[P.pale,'#C59E59']};
  const [fill,border]=kinds[kind];return text(s,label,label,x,y,w,h,{geometry:'rect',fill,border,size:26,bold:true,align:'center',middle:true,pad:10,...o});
}
function arrow(s,from,to,o={}){return s.shapes.connect(from,to,{kind:o.kind||'straight',fromSide:o.fromSide||'right',toSide:o.toSide||'left',line:{style:o.dashed?'dashed':'solid',fill:o.color||P.blue,width:2.4},tail:{type:o.noHead?'none':'triangle',width:'med',length:'med'}});}
function table(s,values,widths,y,heights,size=26,x=64){
  tableOwners.push(outline.length);
  const tab=s.tables.add({rows:values.length,columns:widths.length,left:x,top:y,width:widths.reduce((a,b)=>a+b,0),height:heights.reduce((a,b)=>a+b,0),columnWidths:widths,values});
  tab.styleOptions={headerRow:false,bandedRows:false};tab.borders.assign({style:'solid',fill:P.line,width:.65});
  values.forEach((row,r)=>{tab.rows[r].height=heights[r];row.forEach((v,c)=>{const cell=tab.getCell(r,c);cell.fill=r===0?P.blue:(r%2===0?P.tint:P.bg);cell.text.style={typeface:FONT,fontSize:r===0?24:size,color:r===0?'#FFFFFF':P.ink,bold:r===0||c===0,verticalAlignment:'middle'};});});return tab;
}
function sub(s,title,body,x,y,w,h=90){text(s,title,title,x,y,w,43,{size:30,bold:true,color:P.blue});text(s,title+' explanation',body,x,y+54,w,h,{size:28});}
function row(s,labels,y,kinds=[],width=300,gap=90,x=64,height=108){const nodes=labels.map((v,i)=>node(s,v,x+i*(width+gap),y,width,height,kinds[i]||'tool'));nodes.slice(0,-1).forEach((n,i)=>arrow(s,n,nodes[i+1]));return nodes;}

addSlides({slide,text,rule,footer,node,arrow,table,sub,row,P});
if(deck.slides.items.length!==N)throw new Error(`Expected ${N} slides; got ${deck.slides.items.length}.`);
deck.slides.items.forEach((s,i)=>{if(!outline[i].cover)text(s,'Slide number',`${i+1} / ${N}`,1410,860,126,28,{size:18,color:P.muted,align:'right'});});
await fs.mkdir(path.join(root,'.codex-finalizer'),{recursive:true});await fs.mkdir(path.join(root,'final'),{recursive:true});
const candidate=path.join(root,'.codex-finalizer/candidate.pptx'),output=path.join(root,'final/workflow-optimization-explained.pptx');
await(await PresentationFile.exportPptx(deck)).save(candidate);
await finalizePresentation({workspaceDir:root,candidatePath:candidate,finalPath:output,explicitTotalSlideCount:N,
  requiredNativeTableOwnerSlides:tableOwners,requiredNativeChartOwnerSlides:[],pythonExecutable:python,
  integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),
  layoutArgs:['--expected-slide-size-emu','15240000,8572500','--validate-heading-fit',...tableOwners.flatMap(n=>['--require-native-table-slide',String(n)])],fontPolicy:{basis:'design',families:[FONT,MONO]},verifyArtifactToolImport:true,receiptPath:path.join(root,'.codex-finalizer/validation.json')});
await fs.writeFile(path.join(root,'outline.json'),JSON.stringify(outline,null,2)+'\n');
const readingNotes='# Workflow optimization explained\n\nReading notes corresponding to the presentation.\n\n'+outline.map(s=>`## ${s.number}. ${s.title}\n\n${s.notes}\n\n`+(s.sources.length?'Sources:\n\n'+s.sources.map(u=>`- ${u}`).join('\n')+'\n\n':'')).join('');
await fs.writeFile(path.join(root,'final/explanation.md'),readingNotes.trimEnd()+'\n');
console.log(output);
