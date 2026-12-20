// node game/qa/lantern_arrivals.mjs PUBLICATION WORK before|after
import { readFileSync, writeFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { pathToFileURL } from "node:url";
import assert from "node:assert/strict";
import { indexScene } from "./ParallaxArrivals/scene_segments.mjs";

const [game,work,phase]=process.argv.slice(2);
assert.ok(["before","after"].includes(phase));
const {RivalMotion}=await import(pathToFileURL(game+"/wwwroot/rival-motion.js"));
const sha=b=>createHash("sha256").update(b).digest("hex");
const native=readFileSync(work+"/"+phase+"-native.json");
const {serverSha256,mapRevision,accepted,selected,frames,seats,crossX,crossZ}=JSON.parse(native);
assert.equal(serverSha256,sha(readFileSync(game+"/PrismYard.Server.dll")));
// Reconcile a native ray to the finite target entry with the dressed static
// scene. Dynamic teammates can hide a rival even if no static triangle does.
const root=pathToFileURL(game+"/wwwroot/assets/");
const world="cinder-library";
const {dressSector}=await import(new URL("frontline-art.js",root));
const {worldScene}=await import(new URL("worlds/"+world+"/scene.js",root));
const map=JSON.parse(readFileSync(new URL("maps/"+world+".json",root)));
const line=JSON.parse(readFileSync(new URL("frontlines.json",root)))[world];
const blocks=[...map.blocks,...line.cover];
const {cast,count}=indexScene(dressSector(worldScene,{...map,world,blocks,
  walkSurfaces:[...(map.walkSurfaces??[]),...line.walkSurfaces]}));
const poses={}, labels={}, totals={}, stops={};
const staticScene={triangles:count,unmarked:{},hits:{},clear:0};
const edges={}, expected={13:[50,100],14:[0,50],15:[-50,0,50],94:[0,50]};
const shelf=blocks[19], wall=blocks[4];
assert.equal(wall.id,"east-south");
function trace(key,p,q,yaw,pulse,stop){
  const s=Math.sin(yaw), c=Math.cos(yaw);
  const along=(q.x-p.x)*s+(q.z-p.z)*c;
  const perp=(q.x-p.x)*c-(q.z-p.z)*s;
  const entry=along-Math.sqrt(.45**2-perp**2);
  assert.ok(Number.isFinite(entry)&&entry>0);
  const hit=cast([p.x,p.torsoY,p.z],[p.x+s*entry,p.torsoY+(q.torsoY-p.torsoY)*entry/along,p.z+c*entry])[0];
  if(pulse){
    assert.ok(!hit,"Static triangle in a clear shot at "+key);
    staticScene.clear++;
    return;
  }
  if(!hit){
    staticScene.unmarked[key]=stop;
    return;
  }
  const face=hit[0]+"/"+hit[2];
  staticScene.hits[face]=(staticScene.hits[face]??0)+1;
}
for(const stance of ["SS","CS","SC","CC"]){
  const track=new RivalMotion();
  for(const {tick,source,target,shots} of frames.filter(f=>f.stance===stance)){
    const timeMs=4500+(tick-11)*1000/60;
    if(tick%3===0)track.observe(target,timeMs);
    if(tick<0)continue;
    const presented=track.sample(timeMs);
    const current={...presented,...target};
    const actors=Object.values(seats).filter(p=>p.id!=="a7").map(p=>p.id==="c5"?current:p);
    const offsetMm=(tick-11)*50;
    const lagMm=1000*((target.x-presented.x)*crossX+(target.z-presented.z)*crossZ);
    assert.ok(Math.abs(lagMm-Math.min(150,112.5+tick*12.5))<1e-6);
    for(const aim of selected){
      const key="a7>c5/"+stance+"/"+aim+"/"+offsetMm;
      const {yaw,victim,pulse}=shots[aim];
      trace(key,source,target,yaw,pulse,shots[aim].stop);
      // Positive x clearance west of the shelf and positive z clearance
      // south of the wall have to coincide for an opening.
      const x=source.x+(shelf.z+shelf.d/2-source.z)*Math.tan(yaw);
      const z=source.z+(wall.x+wall.w/2-source.x)/Math.tan(yaw);
      const shelfMm=+(1000*(shelf.x-shelf.w/2-x)).toFixed(4);
      const wallMm=+(1000*(wall.z-wall.d/2-z)).toFixed(4);
      assert.equal(pulse,shelfMm>0&&wallMm>0);
      if(stance==="SS" && Math.abs(offsetMm)<=150){
        // A clear offset pulse need not run through the target's centre or
        // its interpolated presentation. Compare at the very same z plane.
        const centreGap=q=>{
          const t=(shelf.z+shelf.d/2-source.z)/(q.z-source.z);
          return +(1000*(shelf.x-shelf.w/2-source.x-t*(q.x-source.x))).toFixed(4);
        };
        edges[aim+"/"+offsetMm]={shelfMm,wallMm,nativeCentreMm:centreGap(target),
          presentedCentreMm:centreGap(presented),lagMm:+lagMm.toFixed(4)};
      }
      assert.equal(victim==="c5",expected[aim].includes(offsetMm));
      if(!pulse){
        stops[key]=shots[aim].stop;
        assert.deepEqual(stops[key].blocks,offsetMm<=0?[19]:[4]);
      }
      poses[key]={camera:{...source,yaw},actors,target:"c5",presented,timeMs};
      labels[key]={stance,aim,tick,offsetMm,victim,pulse};
      const recipient=victim??"none";
      totals[recipient]=(totals[recipient]??0)+1;
    }
  }
}
assert.equal(Object.keys(poses).length,368);
assert.equal(accepted,368);
const stem=work+"/sealed/"+phase+"-cinder-readability";
const stationary=JSON.parse(readFileSync(work+"/sealed/"+phase+"-cinder-static.json"));
if(phase==="after"){
  const previous=JSON.parse(readFileSync(work+"/sealed/before-cinder-static.json"));
  assert.deepEqual(stationary.trials,previous.trials);
  assert.deepEqual(stationary.poses,previous.poses);
  const before=JSON.parse(readFileSync(work+"/sealed/before-cinder-readability.json"));
  assert.deepEqual(labels,before.labels);
  assert.deepEqual(poses,before.poses);
  const baseline=JSON.parse(readFileSync(work+"/sealed/before-cinder-readability-summary.json"));
  assert.deepEqual(edges,baseline.edges);
  assert.deepEqual(stops,baseline.stops);
  if (process.argv[5] === "--bookcloth") {
    assert.equal(Object.keys(baseline.staticScene.unmarked).length,16);
    assert.deepEqual(staticScene.unmarked,{});
    assert.equal(staticScene.clear,baseline.staticScene.clear);
    // bookcloth_edges.mjs also compares the complete ordered hit lists
    // with the added faces excluded, including already blocked shots.
    assert.equal(Object.values(staticScene.hits).reduce((n,x)=>n+x,0),accepted-staticScene.clear);
  } else {
    assert.deepEqual(staticScene,baseline.staticScene);
  }
}
const feed=JSON.stringify({revision:mapRevision,serverSha256,poses,labels})+"\n";
writeFileSync(stem+".json",feed);
writeFileSync(stem+"-summary.json",JSON.stringify({
  mapRevision,serverSha256,accepted,totals,selected,nativeSha256:sha(native),feedSha256:sha(feed),
  motion:"Both players strafe right relative to A7's original line at 3 m/s following six acceleration frames. Test standing and crouched combinations for A7 and C5. All other seats remain occupied at spawn. Signed aim offsets come from Errata. Victim records native health or armour loss and pulse is the isolated A7 to C5 check.",
  rendering:"The target in actors uses native feet with published gait. Presented samples interpolate the same actor at 20 Hz. Tick 11 is the spawn position at 4500 ms.",
  margins:"For each aim and offset in mm, shelfMm is x clearance west of #19 at its north face and wallMm is z clearance south of #4 at its east face. All stances agree. Positive for both means clear. Centre values use the same shelf plane with the body centres instead of the signed heading. The triangle check goes to the 0.45 m target cylinder and excludes characters.",
  edges,staticScene,labels,stops
},null,2)+"\n");
console.log(phase,accepted,totals);
