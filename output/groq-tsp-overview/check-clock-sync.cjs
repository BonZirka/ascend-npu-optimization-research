#!/usr/bin/env node
/* Run: node output/groq-tsp-overview/check-clock-sync.cjs */
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(path.join(__dirname,'clock-synchronization-archive.html'),'utf8');
const source=html.match(/globalThis\.GroqClockTeaching=\(\(\)=>\{[\s\S]*?\n\}\)\(\);/);
assert(source,'Embedded synchronization teaching model is missing.');
const ctx=vm.createContext({});vm.runInContext(source[0],ctx);const M=ctx.GroqClockTeaching;
let reference=0,startup=0,deskew=0;
for(const period of [8,12,16])for(let delay=1;delay<period/2;delay++)for(let offset=-(period/2-1);offset<period/2;offset++){
 const q=M.calibration({period,delay,offset});
 assert.equal(q.roundTrip,2*delay);assert.equal(q.L,delay);
 assert.equal(q.error,offset);assert.equal(q.corrected,q.expected);reference++;
}
assert.throws(()=>M.calibration({period:8,delay:4}));
for(const period of [8,12,16])for(let delay=0;delay<period*3;delay++)for(let launch=1;launch<period*2;launch++){
 const q=M.startup({period,delay,launch});
 assert(q.send>=launch);assert.equal(q.send%period,0);assert.equal(q.arrive,q.send+delay);
 assert(q.release>q.arrive);assert.equal(q.release%period,0);assert(q.release-q.arrive<=period);startup++;
}
for(let a=-3;a<=3;a++)for(let b=-3;b<=3;b++)for(let wait=3;wait<=12;wait++){
 const q=M.deskew({aheadA:a,aheadB:b,baseWait:wait});
 assert(q.valid);for(const chip of q.chips){assert.equal(chip.wait,wait+chip.error);assert.equal(chip.resume,q.target);}deskew++;
}
assert(!M.deskew({aheadA:0,aheadB:-12,baseWait:10}).valid);
const q=M.deskew();assert.equal(q.chips[0].wait,12);assert.equal(q.chips[1].wait,9);assert.equal(q.target,14);
assert.equal(M.signed(4,2,8),q.chips[0].error);assert.equal(M.signed(4,5,8),q.chips[1].error);
for(let step=0;step<5;step++){
 const s=M.instructionState(step);
 if(s.parked){assert.equal(s.worker,1);assert.equal(s.coordinator,1);assert(!s.notifying);}
 if(s.notifying){assert(!s.parked);assert.equal(s.coordinator,2);assert.equal(s.worker,2);}
 assert.equal(s.sampled,step>=2);
}
assert.throws(()=>M.instructionState(-1));assert.throws(()=>M.instructionState(5));
console.log(`Passed: 5 instruction-view events; ${reference} reference-offset cases, ${startup} startup schedules, ${deskew} normalized deskew cases and out-of-domain checks.`);
