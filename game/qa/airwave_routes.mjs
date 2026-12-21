// Cross-check the playable rack footprint and occupied rays against rendered triangles.
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {readFileSync,writeFileSync} from "node:fs";
import {pathToFileURL} from "node:url";
import {indexScene} from "./ParallaxArrivals/scene_segments.mjs";

const [pub,source,dest]=process.argv.slice(2);
const assets=pathToFileURL(pub+"/wwwroot/assets/");
const get=p=>JSON.parse(readFileSync(p));
const data=get(source);
const world="cinder-library", library=p=>new URL("worlds/"+world+"/"+p,assets);
const {worldScene}=await import(library("scene.js"));
const {dressSector}=await import(new URL("frontline-art.js",assets));
const map=get(new URL("maps/"+world+".json",assets));
const extra=get(new URL("frontlines.json",assets))[world];
const blocks=[...map.blocks,...extra.cover];
const scene=dressSector(worldScene,{...map,world,blocks,walkSurfaces:[...(map.walkSurfaces??[]),...extra.walkSurfaces]});
const model=scene.meshes.find(m=>m.id==="cinder-endpaper-marbling");
const instances=scene.instances.filter(i=>i.mesh===model.id);
assert.equal(instances.length,1);
assert.deepEqual(instances[0].position,[0,0,0]);
assert.deepEqual(instances[0].scale,[1,1,1]);
assert.equal(instances[0].rotationY,0);

// The north rack is the only object in this model above z 26.
const points=model.vertices.filter(([,,z])=>z>26);
const lo=[0,1,2].map(i=>Math.min(...points.map(p=>p[i])));
const hi=[0,1,2].map(i=>Math.max(...points.map(p=>p[i])));
const b=blocks[15], slack=.000001;
for(const key of ["x","z","w","d","h"])assert.equal(data.block[key],b[key]);
assert(lo[0]>=b.x-b.w/2-slack && hi[0]<=b.x+b.w/2+slack);
assert(lo[1]>=-slack && hi[1]<=b.h+slack);
assert(lo[2]>=b.z-b.d/2-slack && hi[2]<=b.z+b.d/2+slack);
const hash=data=>createHash("sha256").update(data).digest("hex");
const transforms=hash(JSON.stringify([model.vertices,model.faces.map(f=>f.indices)]));
const {cast,count}=indexScene(scene);
const position=a=>[a.x,a.torsoY,a.z];
const shot=data.rays.map(({observer:p,rival:q,recipient})=>{
    const start=position(p),finish=position(q);
    const scale=1-.45/Math.hypot(p.x-q.x,p.z-q.z);
    const end=start.map((v,i)=>v+(finish[i]-v)*scale);
    const hit=cast(start,end)[0];
    if(recipient)assert(!hit);
    return hit??null;
});
let steps=0;
for(const run of data.runs)for(const frame of run.frames){
    assert.equal(cast(position(run.eye),position(frame.actor)).length,0);
    steps++;
}
writeFileSync(dest,JSON.stringify({source:hash(readFileSync(library("marbling.js"))),
    transforms,count,points:points.length,lo,hi,shot,steps}));
console.log(count,"triangles",steps,"clear traversals",shot.filter(Boolean).length,"intersections");
