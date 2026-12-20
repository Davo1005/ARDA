// node game/qa/sunshower_route/poses.mjs PUBLICATION WORK/SEALED
import {readFileSync,writeFileSync} from "node:fs";
import {createHash} from "node:crypto";
import {pathToFileURL} from "node:url";
import assert from "node:assert/strict";
const [game,out]=process.argv.slice(2);
const {RivalMotion}=await import(pathToFileURL(game+"/wwwroot/rival-motion.js"));
const hash=b=>createHash("sha256").update(b).digest("hex");
const native=readFileSync(out+"/native.json");
const {serverSha256,mapRevision,accepted,selected,series,seats,frozen,west,north,crossX,crossZ}=JSON.parse(native);
assert.equal(serverSha256,hash(readFileSync(game+"/PrismYard.Server.dll")));
const poses={},labels={},first={},trials={},staticAt={};
const round=n=>Number(n.toFixed(6))+0;
for(const {model,stance,delta,hits,matchedArchive} of frozen){
  const tag=String(delta);
  const sample=staticAt[tag]??={sets:0,hitsPer109:hits.length,matchedArchive:0};
  assert.equal(hits.length,sample.hitsPer109);
  if(delta===0)assert.deepEqual(hits,selected);
  if(matchedArchive)sample.matchedArchive++;
  sample.sets++;
}
assert.equal(frozen.length,40);
assert.equal(accepted,8040);
for(const [seriesId,{frames,first:firstHits}] of Object.entries(series)){
  const [model,stance,mode]=seriesId.split("/");
  const animation=new RivalMotion();
  const sourceHome=seats.a7,targetHome=seats.c6;
  const observed={},trail=[];
  let hitCount=0;
  first[seriesId]=firstHits;
  for(const {tick,offsetMm,source,target,shots} of frames){
    const timeMs=4500+(tick-11)*1000/60;
    if(tick%3===0)animation.observe(target,timeMs);
    if(tick<0)continue;
    const presented=animation.sample(timeMs);
    const current={...presented,...target};
    assert.equal(tick*50-550,offsetMm);
    assert.equal(source.crouching,stance[0]==="C");
    assert.equal(target.crouching,stance[1]==="C");
    assert.equal(source.isMoving,true);
    assert.equal(target.isMoving,mode==="both");
    const shift=(v,home)=>1000*((v.x-home.x)*crossX+(v.z-home.z)*crossZ);
    assert.equal(round(shift(source,sourceHome)),offsetMm);
    assert.equal(round(shift(target,targetHome)),mode==="both"?offsetMm:0);
    const lag=round(shift(target,targetHome)-shift(presented,targetHome));
    assert.equal(lag,mode==="solo"?0:Math.min(150,112.5+tick*12.5));
    trail.push(lag);
    const actors=Object.values(seats).filter(p=>p.id!=="a7").map(p=>p.id==="c6"?current:{...p,modelId:model,
      torsoY:model==="wayfinder"?1.25:1.21});
    for(const i of selected){
      const key=seriesId+"/"+i+"/"+tick;
      const {yaw,pulse,gapMm}=shots[i];
      const gap=1000*(source.z+(west-source.x)/Math.tan(yaw)-north);
      assert(Math.abs(gap-gapMm)<=1e-6);
      assert.equal(pulse,gap>0);
      if(pulse){
        observed[i]??=tick;
        hitCount++;
      }else assert.equal(observed[i],undefined,"Line closed again after a hit");
      poses[key]={camera:{...source,yaw},actors,target:"c6",presented,timeMs};
      labels[key]={model,stance,mode,aim:i,tick,offsetMm,gapMm,pulse,victim:pulse?"c6":null};
    }
  }
  assert.deepEqual(observed,firstHits);
  trials[seriesId]={hitCount,first101:firstHits[101],
    gapBefore101mm:frames[firstHits[101]+5].shots[101].gapMm,
    gapAt101mm:frames[firstHits[101]+6].shots[101].gapMm,
    trailAt101mm:trail[firstHits[101]]};
}
assert.equal(Object.keys(poses).length,3680);
const feed=JSON.stringify({revision:mapRevision,poses,labels})+"\n";
writeFileSync(out+"/poses.json",feed);
const method={
  scope:"16 native Rain Gardens players, all Wayfinder or all Fitter. A7 aims at C6. Stance letters identify shooter then target, S standing and C crouched. Slot 19. Every heading is a separate accepted damage probe. Counts are not a continuous firing rate.",
  motion:"Move 700 mm left of the original sight line, accelerate from rest over six pre-roll ticks. Simulate at 60 Hz. Use full crouching and half standing input for a matched lateral speed of 3 m/s. The controlled input uses the server movement API. Both means the same displacement for C6. Solo holds C6 still.",
  motionFrames:"Scored ticks 0 through 22, every 50 mm. Tick 11 crosses the original spawn. Heading IDs and static controls use the archived Afterrain table. The source yaw in each shot replaces the walk orientation. Use each native actor position for damage and exact rendering.",
  geometry:"Gap is signed Z clearance in millimetres at the west face of cover 17. Positive values clear the north edge. A new room for each position keeps prior shots from moving actors. First hits are checked against the assigned recipient and the finite corner.",
  display:"The published RivalMotion consumes 20 Hz snapshots starting at tick -6. Both comparisons use the sampled gait and identical animation time, 4500 ms at tick 11. The optional presented record replaces only C6. It trails the native position by 150 mm from tick 3 during the paired walk.",
  controls:"40 static rooms cover 109 headings in each posture and model at -550, -220, 0, +220 and +550 mm. Compare 24 sets to Afterrain, which sampled all Wayfinder controls and Fitter origin. Origin hits are also checked on the moving sweep."
};
const summary={mapRevision,serverSha256,nativeSha256:hash(native),posesSha256:hash(feed),accepted,method,
  staticAt,staticHits:frozen.reduce((n,r)=>n+r.hits.length,0),
  motionHits:Object.values(trials).reduce((n,r)=>n+r.hitCount,0),trials,
  motionFrames:Object.keys(poses).length,staticShots:frozen.length*109,selected,first};
writeFileSync(out+"/summary.json",JSON.stringify(summary,null,2)+"\n");
console.log(summary.posesSha256,summary.motionFrames);
