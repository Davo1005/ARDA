// node game/qa/bookcloth_edges.mjs PUBLICATION_OR_SERVER WORK BASELINE [--preview|cinder|saffron]
import assert from "node:assert/strict";
import { readFileSync, writeFileSync } from "node:fs";
import { pathToFileURL } from "node:url";
import { indexScene } from "./ParallaxArrivals/scene_segments.mjs";

const [game,work,prior,mode]=process.argv.slice(2);
const preview=mode==="--preview"||prior==="--preview";
const root=pathToFileURL(game+"/wwwroot/assets/");
const {dressSector}=await import(new URL("frontline-art.js",root));
const read=path=>JSON.parse(readFileSync(path,"utf8"));

for(const [id,world,mesh,wanted,open] of [
  ["cinder","cinder-library","vellum-cues",16,36],
  ["saffron","saffron-tideworks","tideprint-cues",6,90]
]){
  if(!preview && mode && mode!==id) continue;
  const path=work+"/"+id+"/sealed/";
  const ledger=read(path+"before-"+id+"-readability-summary.json");
  const {poses,labels}=read(path+"before-"+id+"-readability.json");
  const modulePath="worlds/"+world+"/scene.js";
  const {worldScene}=await import(new URL(modulePath,root));
  const map=read(new URL("maps/"+world+".json",root));
  const line=read(new URL("frontlines.json",root))[world];
  const scene=dressSector(worldScene,{...map,world,blocks:[...map.blocks,...line.cover],
    walkSurfaces:[...(map.walkSurfaces??[]),...line.walkSurfaces]});
  const {cast,count}=indexScene(scene);
  const part=scene.meshes.find(m=>m.id===mesh);
  let original,old;
  if(prior&&prior!=="--preview"){
    const before=pathToFileURL(prior+"/wwwroot/assets/");
    const {dressSector:build}=await import(new URL("frontline-art.js",before));
    const initial=build((await import(new URL(modulePath,before))).worldScene,{...map,world,
      blocks:[...map.blocks,...line.cover],walkSurfaces:[...(map.walkSurfaces??[]),...line.walkSurfaces]});
    old=initial.meshes.find(m=>m.id===mesh);
    assert.ok(part.decoration && old.decoration && part.faces.length > old.faces.length);
    assert.deepEqual(part.faces.slice(0,old.faces.length),old.faces);
    assert.deepEqual(part.vertices.slice(0,old.vertices.length),old.vertices);
    original=indexScene(initial);
  }
  const delta=old?{mesh,before:old.faces.length,after:part.faces.length,added:part.faces.length-old.faces.length}:null;
  const fixed={}, earlier={}, empty=[], blocked=[], unexpected=[];
  let clear=0, physical=0;
  for(const [key,pose] of Object.entries(poses)){
    const p=pose.camera, q=pose.actors.find(a=>a.id===pose.target);
    const u=Math.sin(p.yaw), v=Math.cos(p.yaw);
    const along=(q.x-p.x)*u+(q.z-p.z)*v;
    const offset=(q.x-p.x)*v-(q.z-p.z)*u;
    const limit=along-Math.sqrt(.45**2-offset**2);
    assert.ok(Number.isFinite(limit)&&limit>0);
    const start=[p.x,p.torsoY,p.z],end=[p.x+u*limit,p.torsoY+(q.torsoY-p.torsoY)*limit/along,p.z+v*limit];
    const hits=cast(start,end);
    if(original){
      const baseline=original.cast(start,end);
      // The intended sole geometry delta is faces appended to this mesh.
      // Restoring its old prefix must recover every ordered triangle hit.
      const added=h=>h[0]===mesh&&h[1]>=delta.before;
      assert.deepEqual(hits.filter(h=>!added(h)),baseline,key);
      if(key in ledger.staticScene.unmarked){
        assert.equal(baseline.length,0);
        if(hits.length && !added(hits[0]))unexpected.push(key);
      } else if(baseline.length && added(hits[0])){
        const [object,face,material,distance]=hits[0];
        const [previous,oldFace,oldMaterial,oldDistance]=baseline[0];
        earlier[key]={object,face,material,distance,previous,oldFace,oldMaterial,oldDistance};
      }
    }
    if(labels[key].pulse){
      if(hits.length) blocked.push({key,hit:hits[0]});
      else clear++;
    } else if(!hits.length) empty.push(key);
    else {
      physical++;
      if(key in ledger.staticScene.unmarked){
        const [object,face,material,distance,,x,y,z]=hits[0];
        if(object!==mesh)unexpected.push(key);
        fixed[key]={object,face,material,distance,x,y,z,stop:ledger.staticScene.unmarked[key]};
      }
    }
  }
  console.log(id,"covered",Object.keys(fixed).length+"/"+wanted,"clear",clear+"/"+open,"earlier on covered shots",Object.keys(earlier).length,{empty,blocked,unexpected});
  if(preview)continue;
  assert.ok(delta,"Supply original publication for the final proof");
  const checked=read(path+"after-"+id+"-readability-summary.json");
  assert.equal(checked.staticScene.triangles,count);
  assert.equal(clear,open);
  assert.equal(Object.keys(fixed).length,wanted);
  assert.equal(empty.length+blocked.length+unexpected.length,0);
  assert.equal(physical+clear,ledger.accepted);
  writeFileSync(path+"edge-hits.json",JSON.stringify({
    world,mapRevision:checked.mapRevision,count,clear,physical,delta,fixed,earlier,
    method:"The same finite shot runs from native torso to cylinder entry on both dressed scenes. First static triangle is recorded for each previously unmarked stop. Ignoring only the appended triangles reproduces every original hit in order. This checks static coverage, not the character silhouette."
  },null,2)+"\n");
}
