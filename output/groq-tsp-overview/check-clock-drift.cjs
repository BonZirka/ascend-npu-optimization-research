#!/usr/bin/env node
/* Tests the actual oscillator/deskew model embedded in the archived clock reference. */
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(path.join(__dirname,'clock-synchronization-archive.html'),'utf8');
const src=html.match(/globalThis\.GroqDriftSimulation=\(\(\)=>\{[\s\S]*?\n\}\)\(\);/);assert(src,'Embedded clock-drift model missing.');
const ctx=vm.createContext({});vm.runInContext(src[0],ctx);const M=ctx.GroqDriftSimulation;
let traces=0,snapshots=0;
for(const periodB of [9,10,11])for(const workCycles of [16,24,40])for(const baseWait of [10,16])for(const correct of [true,false]){
 const q=M.buildTrace({periodB,workCycles,baseWait,correct});assert(q.complete&&!q.summary.failed);
 for(let i=0;i<q.frames.length;i++){
  const f=q.frames[i];assert.equal(f.reference,Math.floor(f.time/10));if(i)assert(f.time>q.frames[i-1].time);
  for(const c of f.chips){
   assert.equal(c.localCycles,Math.floor(f.time/c.period));assert.equal(c.sac,c.localCycles%64);assert.equal(c.hac,f.reference%64);
   if(c.sampleTime!==null){
    const expectedEntry=workCycles*c.period,rawDifference=workCycles-Math.floor(expectedEntry/10);
    assert.equal(c.sampleTime,expectedEntry);assert.equal(c.measured,correct?rawDifference:null);
    assert.equal(c.requested,baseWait+(correct?rawDifference:0));
    const elapsed=Math.min(c.requested,Math.floor((f.time-c.sampleTime)/c.period));
    assert.equal(c.remaining,c.requested-elapsed);
    if(c.notifyTime!==null){assert.equal(c.notifyTime,expectedEntry+c.requested*c.period);assert.equal(c.notifyLocalCycle,workCycles+c.requested);}
   }
   if(i){
    const prev=q.frames[i-1].chips.find(p=>p.name===c.name);
    if(!f.edges.includes(c.name)){assert.equal(c.localCycles,prev.localCycles);assert.equal(c.remaining,prev.remaining);}
    if(prev.sampleTime!==null)assert.equal(c.measured,prev.measured,'Correction must remain latched in this model.');
    if(prev.phase==='wait'&&c.phase==='wait')assert.equal(c.workDone,prev.workDone,'Workers must not advance through SYNC.');
   }
  }
  snapshots++;
 }
 assert.equal(q.summary.spread,Math.abs(q.summary.release[0]-q.summary.release[1]));
 if(!correct)assert.equal(q.summary.spread,q.summary.baselineSpread);
 traces++;
}
const fast=M.buildTrace(),slow=M.buildTrace({periodB:11}),same=M.buildTrace({periodB:10});
assert.equal(fast.summary.release[0],340);assert.equal(fast.summary.release[1],333);assert.equal(fast.summary.spread,7);assert.equal(fast.summary.baselineSpread,34);
assert.equal(slow.summary.release[1],352);assert.equal(same.summary.spread,0);
const entryIndex=M.nextMilestone(fast,0),entry=fast.frames[entryIndex];
assert.equal(entry.time,216);assert.equal(entry.chips[1].measured,3);assert.equal(entry.chips[1].requested,13);
assert(M.nextMilestone(fast,entryIndex)>entryIndex);
assert(M.buildTrace({periodB:12,workCycles:40,baseWait:4}).summary.failed,'Unsupported negative waits must remain explicit.');
assert.throws(()=>M.buildTrace({periodB:0}));
console.log(`Passed: ${traces} oscillator traces and ${snapshots} snapshots; live counters, latched correction, own-edge countdown, worker stalls and release times.`);
