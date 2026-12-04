import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {createRequire} from 'node:module';

const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const modules=process.env.RUNTIME_NODE_MODULES;
if(!modules)throw new Error('Set RUNTIME_NODE_MODULES to the bundled Node package directory.');
const requireRuntime=createRequire(path.join(modules,'package.json'));
const {marked}=await import(pathToFileURL(requireRuntime.resolve('marked')).href);
const catalog=JSON.parse(await fs.readFile(path.join(root,'authoring/chapters.json'),'utf8'));
const escape=value=>String(value).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const seenAssets=new Set(),sections=[];
for(const [i,entry] of catalog.entries()){
  const markdown=await fs.readFile(path.join(root,'chapters',entry.file),'utf8');
  let html=await marked.parse(markdown,{gfm:true});
  html=html.replace(/(href|src)="([^"#][^"]*)"/g,(match,attr,url)=>{
    if(/^(https?:|data:|mailto:)/.test(url))return match;
    return `${attr}="${path.posix.normalize(path.posix.join('chapters',url))}"`;
  });
  for(const name of new Set([...html.matchAll(/src="assets\/([^"]+)"/g)].map(m=>m[1]))){
    const bytes=await fs.readFile(path.join(root,'assets',name));
    html=html.replaceAll(`src="assets/${name}"`,`src="data:image/png;base64,${bytes.toString('base64')}" data-asset="${escape(name)}"`);
    seenAssets.add(name);
  }
  html=html.replace(/<p>(<img[^>]+>)<\/p>\s*<p><em>([\s\S]*?)<\/em><\/p>/g,'<figure>$1<figcaption>$2</figcaption></figure>');
  html=html.replaceAll('<table>','<div class="table-wrap" role="region" aria-label="Comparison table" tabindex="0"><table>').replaceAll('</table>','</table></div>');
  const steps=[];
  html=html.replace(/<h2>(.*?)<\/h2>/g,(_,label)=>{
    const id=`${entry.id}--step-${steps.length+1}`;steps.push({id,label:label.replace(/<[^>]*>/g,'')});
    return `<h2 id="${id}">${label}</h2>`;
  });
  entry.steps=steps;
  const previous=catalog[i-1],next=catalog[i+1];
  const nav=`<nav class="chapter-turn" aria-label="Chapter navigation">${previous?`<a href="#${previous.id}"><span>Previous</span>${escape(previous.title)}</a>`:'<span></span>'}${next?`<a href="#${next.id}" class="next"><span>Next</span>${escape(next.title)} →</a>`:'<a href="#start" class="next"><span>Back to</span>The beginning</a>'}</nav>`;
  sections.push(`<article id="${entry.id}" class="chapter" ${i?'hidden':''} data-title="${escape(entry.title)}"><p class="chapter-label">${String(i+1).padStart(2,'0')} / ${catalog.length} · ${escape(entry.group)}</p>${html}${nav}<p class="source-file"><a href="chapters/${escape(entry.file)}">Read the Markdown version</a></p></article>`);
}
const groups=[...new Set(catalog.map(e=>e.group))];
const sidebar=groups.map(group=>`<div class="nav-group"><p>${escape(group)}</p>${catalog.filter(e=>e.group===group).map(e=>`<a href="#${e.id}" data-chapter="${e.id}">${String(catalog.indexOf(e)+1).padStart(2,'0')} <span>${escape(e.title)}</span></a>`).join('')}</div>`).join('');
const styles=await fs.readFile(path.join(root,'authoring/style.css'),'utf8');
const behavior=await fs.readFile(path.join(root,'authoring/behavior.js'),'utf8');
const html=`<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="Worked examples of FlowCompile, Agent JIT, CAKE, Hyperloom, KernelForge and related workflow and device-execution systems."><title>AI systems · Worked walkthroughs</title><style>${styles}</style></head>
<body><header><a href="#start" class="brand">AI systems <span>Worked walkthroughs</span></a><div class="header-actions"><button id="read-all" type="button" aria-pressed="false">Read all chapters</button><button id="print" type="button">Print</button></div></header>
<div class="mobile-nav"><label for="chapter-select">Chapter</label><select id="chapter-select">${catalog.map((e,i)=>`<option value="${e.id}">${i+1}. ${escape(e.title)}</option>`).join('')}</select></div>
<div class="layout"><aside><nav aria-label="Chapters">${sidebar}</nav><nav id="steps" aria-label="Current chapter steps"></nav><a class="original-guide" href="../ai-performance-reference-companion/index.html">Original reference companion ↗</a></aside><main id="content">${sections.join('\n')}</main></div>
<dialog id="figure-dialog" aria-labelledby="figure-title"><div class="figure-tools"><p id="figure-title"></p><button id="figure-fit" type="button">Fit</button><button id="figure-full" type="button">Original size</button><button id="figure-close" type="button">Close</button></div><div class="figure-viewport"><img id="figure-large" alt=""></div></dialog>
<script>const chapterCatalog=${JSON.stringify(catalog)};\n${behavior}</script></body></html>`;
await fs.writeFile(path.join(root,'index.html'),html);
const reading='# AI systems: worked walkthroughs\n\n'+(await Promise.all(catalog.map(e=>fs.readFile(path.join(root,'chapters',e.file),'utf8')))).join('\n\n---\n\n');
await fs.writeFile(path.join(root,'walkthrough.md'),reading.replaceAll('](../assets/','](assets/').replaceAll('](../../../','](../../').replaceAll('](../../ai-performance-reference-companion/','](../ai-performance-reference-companion/').trimEnd()+'\n');
console.log(`Built ${catalog.length} chapters, ${catalog.reduce((n,e)=>n+e.steps.length,0)} walkthrough steps, ${seenAssets.size} embedded images.`);
