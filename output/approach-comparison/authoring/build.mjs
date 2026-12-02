import fs from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
import {createRequire} from 'node:module';
import {pathToFileURL} from 'node:url';
import {addApproachComparisonSlides} from './approach-comparison.mjs';

const moduleRoot=process.env.RUNTIME_NODE_MODULES;
const skill=process.env.PRESENTATIONS_SKILL_DIR;
const python=process.env.RUNTIME_PYTHON;
if(!moduleRoot||!skill||!python) throw new Error('Set RUNTIME_NODE_MODULES, PRESENTATIONS_SKILL_DIR and RUNTIME_PYTHON from the Codex workspace dependencies.');
const runtimeRequire=createRequire(path.join(moduleRoot,'package.json'));
const {Presentation,PresentationFile}=await import(pathToFileURL(runtimeRequire.resolve('@oai/artifact-tool')).href);
const {finalizePresentation,makeNativeBulletParagraphs}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')).href);
const root=process.env.PITCH_BUILD_ROOT?path.resolve(process.env.PITCH_BUILD_ROOT):await fs.mkdtemp(path.join(os.tmpdir(),'approach-comparison-'));
const out=process.env.PITCH_OUTPUT||path.join(root,'final','approach-comparison.pptx');
const P={bg:'#FCFDFF',ink:'#203248',blue:'#245994',muted:'#4B6178',line:'#B8C8D9',tint:'#EDF3F9',amber:'#85530B',pale:'#FFF0CF',green:'#246553',lightGreen:'#EDF7F2',purple:'#645184',lightPurple:'#F2EFF8',red:'#9C3F36',lightRed:'#FBEFEC'};
const deck=Presentation.create({slideSize:{width:1600,height:900}});
const FONT='Arial',MONO='Courier New',noLine={width:0,fill:'none',style:'solid'};
const source=[];
const nativeTableSlides=[];
function t(s,name,value,x,y,w,h,o={}){
 const sh=s.shapes.add({name,geometry:o.geometry||'textbox',position:{left:x,top:y,width:w,height:h},fill:o.bg||'none',line:o.border?{style:o.dash?'dashed':'solid',fill:o.border,width:o.stroke||1.3}:noLine});
 sh.text=value;sh.text.style={typeface:o.mono?MONO:FONT,fontSize:o.size||27,color:o.color||P.ink,bold:!!o.bold,alignment:o.center?'center':'left',verticalAlignment:o.middle?'middle':'top',wrap:o.nowrap?'none':'square',autoFit:'none',insets:o.pad??0};return sh;
}
function bar(s,x,y,w,color=P.line,h=1.4){return s.shapes.add({name:'Rule',geometry:'rect',position:{left:x,top:y,width:w,height:h},fill:color,line:noLine});}
function slide(title,notes,refs=''){
 const s=deck.slides.add();s.background.fill=P.bg;t(s,'Title',title,60,36,1480,82,{size:45,bold:true});bar(s,60,130,1480,P.blue);
 s.speakerNotes.text=notes+(refs?'\n\nSources\n'+refs:'');source.push({slide:deck.slides.items.length,title,notes,refs});return s;
}
function foot(s,value){t(s,'Source or applicability condition',value,60,846,1360,40,{size:18,color:P.muted});}
function box(s,name,value,x,y,w,h,o={}){return t(s,name,value,x,y,w,h,{geometry:'rect',bg:o.bg||P.tint,border:o.color||P.line,size:o.size||24,bold:o.bold??true,center:true,middle:true,pad:9,...o});}
function frame(s,label,x,y,w,h,color=P.blue){const r=t(s,label+' boundary','',x,y,w,h,{geometry:'rect',border:color,dash:true});t(s,label+' label',label,x+12,y-30,w-24,30,{size:21,color,bold:true});return r;}
function a(s,from,to,{fromSide='right',toSide='left',kind='straight',color=P.blue,dash=false,arrow=true}={}){
 return s.shapes.connect(from,to,{kind,fromSide,toSide,line:{style:dash?'dashed':'solid',fill:color,width:2},tail:{type:arrow?'triangle':'none',width:'med',length:'med'}});
}
function point(s,name,x,y){return s.shapes.add({name,geometry:'rect',position:{left:x,top:y,width:1,height:1},fill:'none',line:noLine});}
function label(s,str,x,y,w,color=P.muted,size=20){t(s,str,str,x,y,w,44,{color,size});}
function section(s,title,body,x,y,w,h=120){t(s,title,title,x,y,w,42,{size:28,bold:true,color:P.blue});t(s,title+' body',body,x,y+48,w,h,{size:26});}
function tbl(s,values,widths,y,heights,size=24){
 nativeTableSlides.push(deck.slides.items.length);
 const table=s.tables.add({rows:values.length,columns:widths.length,left:60,top:y,width:1480,height:heights.reduce((a,b)=>a+b,0),columnWidths:widths,values});
 table.styleOptions={headerRow:false,bandedRows:false};table.borders.assign({style:'solid',fill:P.line,width:.65});
 values.forEach((row,r)=>{table.rows[r].height=heights[r];row.forEach((v,c)=>{const cell=table.getCell(r,c);cell.fill=r===0?P.blue:(r%2===0?P.tint:P.bg);cell.text.style={verticalAlignment:'middle',typeface:FONT,fontSize:r===0?22:size,color:r===0?'#FFFFFF':P.ink,bold:r===0||c===0};});});return table;
}

addApproachComparisonSlides({slide,t,tbl,foot,bar,P});
for(const [index,s] of deck.slides.items.entries()){
 const n=t(s,'Slide number',String(index+1)+' / '+deck.slides.items.length,1450,860,90,28,{size:18,color:P.muted,nowrap:true});
 n.text.style={alignment:'right'};
}
await fs.mkdir(path.join(root,'.codex-finalizer'),{recursive:true});
await fs.mkdir(path.dirname(out),{recursive:true});
const candidate=path.join(root,'.codex-finalizer','comparison-candidate.pptx');
await(await PresentationFile.exportPptx(deck)).save(candidate);
await finalizePresentation({workspaceDir:root,candidatePath:candidate,finalPath:out,explicitTotalSlideCount:3,requiredNativeTableOwnerSlides:nativeTableSlides,requiredNativeChartOwnerSlides:[],pythonExecutable:python,integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','15240000,8572500','--validate-heading-fit',...nativeTableSlides.flatMap(n=>['--require-native-table-slide',String(n)])],fontPolicy:{basis:'design',families:[FONT,MONO]},verifyArtifactToolImport:true,receiptPath:path.join(root,'.codex-finalizer','comparison.validation.json')});
await fs.writeFile(path.join(root,'comparison-outline.json'),JSON.stringify(source,null,2)+'\n');
console.log('Created standalone three-slide comparison.');
