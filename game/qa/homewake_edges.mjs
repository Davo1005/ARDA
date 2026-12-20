// node game/qa/homewake_edges.mjs PUBLICATION PHASE_FOLDER
import assert from "node:assert/strict";
import { readFileSync, writeFileSync } from "node:fs";
import { pathToFileURL } from "node:url";
import { indexScene } from "./ParallaxArrivals/scene_segments.mjs";

const [game,out]=process.argv.slice(2);
const read=file=>JSON.parse(readFileSync(file));
const save=(file,value)=>writeFileSync(out+"/"+file+".json",JSON.stringify(value)+"\n");
const {mapRevision,tracks,home}=read(out+"/native.json");
const world="saffron-tideworks";
const {lanes}=read("game/verification/arda-worlds/bookcloth/intervals.json").worlds[world];
const {RivalMotion}=await import(pathToFileURL(game+"/wwwroot/rival-motion.js"));
// The direct line ends at cylinder entry, even when another seat actually
// receives damage earlier. Keep both results to distinguish screening by A5.
const root=pathToFileURL(game+"/wwwroot/assets/");
const {dressSector}=await import(new URL("frontline-art.js",root));
const {worldScene}=await import(new URL("worlds/"+world+"/scene.js",root));
const map=read(new URL("maps/"+world+".json",root));
const line=read(new URL("frontlines.json",root))[world];
const blocks=[...map.blocks,...line.cover];
const {cast,count}=indexScene(dressSector(worldScene,{...map,world,blocks,
  walkSurfaces:[...(map.walkSurfaces??[]),...line.walkSurfaces]}));
function first(p,q,yaw,distance){
  const u=Math.sin(yaw),v=Math.cos(yaw);
  const along=(q.x-p.x)*u+(q.z-p.z)*v;
  const side=(q.x-p.x)*v-(q.z-p.z)*u;
  const s=along-Math.sqrt(.45**2-side**2);
  assert(Number.isFinite(s)&&s>0);
  if(distance!=null)assert(Math.abs(distance-s)<1e-6);
  const hit=cast([p.x,p.torsoY,p.z],[p.x+u*s,p.torsoY+(q.torsoY-p.torsoY)*s/along,p.z+v*s])[0];
  return hit?[...hit.slice(0,3),...hit.slice(3).map(x=>+x.toFixed(7))]:null;
}
const hits={},fixed={};
for(const {frames} of tracks)for(const f of frames){
  for(const [lane,{yaw,distance}] of Object.entries(f.shots)){
    const [p,q]=lane.split("/")[0].split(">");
    hits[lane+"/"+f.offsetMm]=first(f[p],f[q],yaw,distance);
  }
}
const trial=read(out+"/static.json");
assert.equal(trial.revision,mapRevision);
for(const {id,yaw} of trial.trials){
  const [pair,stance]=id.split("/");
  const [p,q]=pair.split(">").map((id,i)=>({...trial.poses[id],torsoY:trial.poses[id].y+(stance[i]==="S"?1.25:.87)}));
  fixed[id]=first(p,q,yaw);
}
save("geometry",{world,triangles:count,hits,fixed});

const primary={revision:mapRevision,poses:{},labels:{}};
const extra={revision:mapRevision,poses:{},labels:{}};
for(const {posture,phase,frames} of tracks){
  const motion={a7:new RivalMotion(),c5:new RivalMotion()};
  for(const frame of frames){
    const {tick,offsetMm,shots}=frame;
    const timeMs=4500+(tick-11)*1000/60;
    if(tick%3===0)for(const id in motion)motion[id].observe(frame[id],timeMs);
    if(tick<0)continue;
    const presented={a7:motion.a7.sample(timeMs),c5:motion.c5.sample(timeMs)};
    for(const [lane,shot] of Object.entries(shots)){
      const [pair,stance,number]=lane.split("/");
      const [source,target]=pair.split(">");
      const bands=lanes["a7>c5/"+posture+"/"+number].remaining;
      const key=lane+"/"+offsetMm;
      const reverseResidual=source==="c5"&&!shot.pulse&&!hits[key];
      if(!reverseResidual&&phase!==0&&!bands.some(([lo,hi])=>offsetMm>=lo-1&&offsetMm<=hi+1))continue;
      const {poses,labels}=reverseResidual?extra:primary;
      const rival={...presented[target],...frame[target]};
      const actors=Object.values(home).filter(p=>p.id!==source).map(p=>p.id===target?rival:p);
      poses[key]={camera:{...frame[source],yaw:shot.yaw},actors,target,presented:presented[target],timeMs};
      const {victim,withoutA5,pulse,block}=shot;
      labels[key]={stance,aim:+number,tick,offsetMm,phase,victim,withoutA5,pulse,block,
        forwardResidual:bands.some(([lo,hi])=>offsetMm>=lo&&offsetMm<=hi)};
    }
  }
}
save("poses",primary);
save("extra-poses",extra);
console.log(Object.keys(primary.poses).length,"camera controls,",Object.keys(extra.poses).length,"extra reverse");
