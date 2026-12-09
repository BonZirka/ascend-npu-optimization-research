#!/usr/bin/env node
/* Run: node output/groq-tsp-overview/check-scheduling.cjs
   Checks the actual model embedded in index.html; no package installation. */
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const assert=require('node:assert/strict');
const html=fs.readFileSync(path.join(__dirname,'index.html'),'utf8');
const model=html.match(/globalThis\.TauSchedulingModel = \(\(\) => \{[\s\S]*?\n\}\)\(\);/);
assert(model,'Embedded teaching model was not found.');
const ctx=vm.createContext({});vm.runInContext(model[0],ctx);
const M=ctx.TauSchedulingModel;

assert(M.arrival().valid);
assert(!M.arrival({b:0}).valid);
let arrivals=0,repeated=0,candidates=0;
for(let da=0;da<=5;da++)for(let db=0;db<=5;db++){
 const top=Math.max(da,db);
 const q=M.arrival({da,db,a:top-da,b:top-db,add:top+2});
 assert(q.valid);assert.equal(q.completion,top+8);arrivals++;
}
assert(M.cluster('good').valid);
assert(!M.cluster('bad').valid);
for(const pin of ['none','good','bad']){
 const q=M.cluster(pin),t=q.times;
 assert.equal(t[2]-t[0],5);assert.equal(t[2]-t[1],4);
 assert.equal(t[3]-t[2],5);assert.equal(t[5]-t[4],3);
 assert.equal(q.valid,t[4]>=t[3]+1);
}
for(let ii=1;ii<=6;ii++)for(let n=2;n<=5;n++)for(let b=0;b<=24;b++){
 const q=M.repeats({ii,n,b});
 const reservations=new Map();let collision=false;
 for(let i=0;i<n;i++)for(const t of [i*ii,b+i*ii]){
  if(reservations.has(t))collision=true;
  reservations.set(t,true);
 }
 assert.equal(q.valid,!collision);
 assert.equal(q.valid,!q.forbidden.includes(-b));repeated++;
}
for(const mode of ['fixed','joint'])for(const pin of [null,2,3,4,5]){
 const q=M.solve({mode,pin});
 assert.equal(Object.values(q.counts).reduce((a,b)=>a+b,0),q.candidates.length);
 for(const p of q.placements){
  const lowerBound=Math.max(5-p.a,5-p.b);
  const feasible=p.a!==p.b&&(pin===null||pin>=lowerBound);
  const expected=feasible?(pin??lowerBound)+6:null;
  assert.equal(p.best?.completion??null,expected);
 }
 for(const c of q.candidates){
  const expected=(pin===null||pin===c.add)&&c.ra>=0&&c.rb>=0&&c.a!==c.b;
  assert.equal(c.valid,expected);
  if(c.valid){
   assert.equal(c.ra+1+1+(3-c.a),c.add);
   assert.equal(c.rb+1+1+(3-c.b),c.add);
   assert.equal(c.add+2+1+2,c.store);
   assert.equal(c.completion,c.store+1);
  }
  candidates++;
 }
}
assert.equal(M.solve().best.completion,9);
assert.equal(M.solve({mode:'fixed'}).best.completion,11);
assert.equal(M.solve({pin:2}).best,null);
console.log(`Passed: ${arrivals} aligned-arrival cases, 3 cluster modes, ${repeated} repeated-operation cases and ${candidates} candidate assignments.`);
