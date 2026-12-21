// Replay both spawn orders and inspect the actual view interpolator after a delivery stall.
import {readFileSync, writeFileSync} from "node:fs";
import {createHash} from "node:crypto";
import {resolve} from "node:path";
import {pathToFileURL} from "node:url";
import assert from "node:assert/strict";

const [publication, recording, output, origin, version] = process.argv.slice(2);
const source = resolve(publication,"wwwroot/rival-motion.js");
const {RivalMotion} = await import(pathToFileURL(source));
const digest = bytes => createHash("sha256").update(bytes).digest("hex");
const tape = JSON.parse(readFileSync(recording));
assert.equal(tape.assembly,digest(readFileSync(resolve(publication,"PrismYard.Server.dll"))));
const worlds = new Map();
const results = [];
const fixed=version==="after";
assert.ok(fixed || version==="before");
assert.equal(new URL(origin).hostname,"127.0.0.1");
const maps=new Map();
for(const lane of tape.recordings){
  if(!maps.has(lane.Key)){
    const arena=await (await fetch(new URL("/api/arena?world="+lane.Key,origin))).json();
    assert.equal(arena.mapRevision,lane.MapRevision);
    maps.set(lane.Key,arena.blocks);
  }
}
for (const stall of [0,250,650,1200]) {
  const obstructed={};
  let spans=0,batches=0;
  let lanes=0, observations=0, stationary=0, intervals=0, longest=0;
  for (const {Key,MapRevision,cyanAtA,xyz} of tape.recordings) {
    worlds.set(Key,MapRevision);
    const samples=Buffer.from(xyz,"base64");
    assert.equal(samples.length,360*16*3*8);
    for(let seat=0;seat<16;seat++){
      const motion=new RivalMotion();
      const point=tick=>{
        const start=(tick*16+seat)*24;
        return {id:seat+1,spawnSequence:1,pulseSequence:0,activeSlot:19,
          x:samples.readDoubleLE(start),y:samples.readDoubleLE(start+8),z:samples.readDoubleLE(start+16),yaw:0};
      };
      let previous=point(0);
      const near=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z)<1e-8;
      motion.observe(previous,0);
      // Sample a 60 Hz route at the room's normal 20 Hz broadcast cadence.
      for(let tick=3;tick<360;tick+=3){
        const ms=tick*1000/60;
        if(ms>=1000 && ms<1000+stall){
          assert.ok(near(motion.sample(ms),previous));
          if(ms>=1050){
            assert.equal(motion.sample(ms).walkAmount,0);
            stationary++;
          }
          continue;
        }
        const next=point(tick);
        const reset=fixed && stall>=500 && ms===1000+stall;
        motion.observe(next,ms);
        const span=Math.hypot(next.x-previous.x,next.z-previous.z);
        longest=Math.max(longest,span);
        for(const t of [0,.25,.5,.75,1]){
          const p=motion.sample(ms+50*t);
          assert.ok(near(p,reset?next:{x:previous.x+(next.x-previous.x)*t,z:previous.z+(next.z-previous.z)*t}));
          observations++;
        }
        previous=next;
        intervals++;
      }
      const spawn={...point(0),spawnSequence:2};
      motion.observe(spawn,6100);
      assert.ok(near(motion.sample(6100),spawn));
      assert.equal(motion.sample(6100).walkAmount,0);
      assert.equal(typeof cyanAtA,"boolean");
      const gap=stall*60/1000+3;
      for(let offset=0;offset+gap<360;offset+=3){
        const first=point(offset),last=point(offset+gap);
        const test=new RivalMotion();
        test.observe(first,0);
        test.observe(last,stall+50);
        spans++;
        // Conservative centre test. Only count walls above both sets of feet.
        const walls=maps.get(Key);
        const through=[.25,.5,.75].some(t=>{
          const p=test.sample(stall+50+50*t);
          return walls.some(w=>w.h>Math.max(first.y,last.y)+.001 &&
            Math.abs(p.x-w.x)<w.w/2-.002 && Math.abs(p.z-w.z)<w.d/2-.002);
        });
        if(through)obstructed[Key]=(obstructed[Key]??0)+1;
        if(stall>=500 && fixed){
          // Replay intermediate states arriving together after an interruption.
          const queued=new RivalMotion();
          queued.observe(first,0);
          for(let i=3;i<=gap;i+=3)queued.observe(point(offset+i),stall+50+i/gap);
          assert.ok(near(queued.sample(stall+51),last));
          batches++;
        }
      }
      lanes++;
    }
  }
  assert.equal(lanes,768);
  const crossings=Object.values(obstructed).reduce((x,y)=>x+y,0);
  if(fixed)assert.equal(crossings,0);
  results.push({stall,lanes,observations,stationary,intervals,spans,batches,obstructed,crossings,
    longestInputStepMetres:Number(longest.toFixed(3))});
}
assert.equal(worlds.size,24);
for(const key of worlds.keys()){
  assert.deepEqual(tape.recordings.filter(x=>x.Key===key).map(x=>x.cyanAtA).sort(),[false,true]);
}
const report={assembly:tape.assembly,source:digest(readFileSync(source)),worlds:Object.fromEntries(worlds),results};
writeFileSync(output,JSON.stringify(report,null,2)+"\n");
console.log(results);
