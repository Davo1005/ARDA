// Exercise the actual geometry and the scene assembly from both packages.
import assert from "node:assert/strict";
import {readFile, writeFile} from "node:fs/promises";
import {resolve} from "node:path";
import {pathToFileURL} from "node:url";

const world="cape-town", name="spindle-breakline";
async function published(root) {
  const assets=resolve(root,"wwwroot/assets");
  const file=p=>pathToFileURL(resolve(assets,p));
  const json=async p=>JSON.parse(await readFile(file(p),"utf8"));
  const {worldScene}=await import(file("worlds/"+world+"/scene.js"));
  const {dressSector}=await import(file("frontline-art.js"));
  const layout=await json("maps/"+world+".json");
  const line=(await json("frontlines.json"))[world];
  const scene=dressSector(worldScene,{...layout,world,blocks:[...layout.blocks,...line.cover],
    walkSurfaces:[...layout.walkSurfaces,...line.walkSurfaces]});
  return {layout,line,meshes:scene.meshes,instances:scene.instances,materials:scene.materials};
}

const [oldRoot,newRoot,output]=process.argv.slice(2);
assert(oldRoot && newRoot,"Pass baseline and candidate publication directories");
const before=await published(oldRoot),after=await published(newRoot);
const only=items=>{assert.equal(items.length,1);return items[0]};
const fender=only(after.meshes.filter(m=>m.id===name));
const pose=only(after.instances.filter(p=>p.mesh===name));
assert(fender.decoration);
assert.deepEqual(pose.position,[0,0,0]);
assert.deepEqual(pose.scale,[1,1,1]);
assert.equal(pose.rotationY,0);
const cover=after.line.cover[1];
assert.deepEqual(cover,{x:11.5,z:-.5,w:1.4,d:3.1,h:1.3});
const west=cover.x-cover.w/2,south=cover.z-cover.d/2;
const lo=[west,0,south],hi=[cover.x+cover.w/2,cover.h,cover.z+cover.d/2];
const bounds=lo.map((_,i)=>{
  const values=fender.vertices.map(p=>p[i]);
  const a=Math.min(...values),b=Math.max(...values);
  assert(a>=lo[i]-1e-10 && b<=hi[i]+1e-10,"Corner extends beyond cover");
  return [a,b].map(n=>+n.toFixed(6))
});
assert.deepEqual([bounds[0],bounds[2]],[[10.8,12.2],[-2.05,1.05]]);
assert(bounds[1][0]>.15 && bounds[1][1]===cover.h);
const materials={};
const faces=fender.faces.map(({material,indices})=>{
  assert(after.materials[material],"Unresolved material "+material);
  materials[material]=(materials[material]||0)+1;
  return indices.map(i=>fender.vertices[i])
});
after.instances=after.instances.filter(p=>p!==pose);
after.meshes=after.meshes.filter(m=>m!==fender);
// Keep material settings and relative texture paths comparable across checkouts.
for (const [pkg,root] of [[before,oldRoot],[after,newRoot]]) {
  const prefix=pathToFileURL(resolve(root,"wwwroot")).href;
  pkg.materials=JSON.parse(JSON.stringify(pkg.materials).replaceAll(prefix,"."));
}
for(const field of ["layout","line","instances","meshes","materials"])
  assert.deepEqual(after[field],before[field],field);
assert.equal(faces.length,451);
const load=(root,path)=>import(pathToFileURL(resolve(root,"wwwroot",path)));
const api=await load(newRoot,"frontline-tour.js");
const prior=await load(oldRoot,"frontline-tour.js");
assert.deepEqual(api.waymarkStory(),prior.waymarkStory());
const story=api.breaklineStory();
const reached=new Set([0]),returning=new Set([0]);
const stops=story.views.map((v,storyStep)=>{
  const links=api.storyOptions(story,{storyStep});
  assert.equal(links.length,2);
  assert.notEqual(links[0].label,links[1].label);
  for(const l of links)assert(l.step!==storyStep&&story.views[l.step]);
  return {name:v.name,text:v.arrivalClue,phase:v.tug,links};
});
for(const i of reached)for(const l of stops[i].links)reached.add(l.step);
for(const i of returning)stops.forEach(({links},k)=>{if(links.some(l=>l.step===i))returning.add(k)});
assert.equal(reached.size,10);
assert.equal(returning.size,10);
const {tugFaces}=await load(newRoot,"assets/worlds/cape-town/rescue-tug.js");
const cam=story.views[0],canvas={},second={};
const sample=(phase,tick,still=false,key=canvas)=>tugFaces(cam,
  {player:{tug:{phase,elapsed:tick*1000/24,still}},canvas:key,active:false});
assert.deepEqual(tugFaces(cam,{}),[]);
const player={tug:{phase:"free",elapsed:3011}};
assert.deepEqual(tugFaces(cam,{player,active:true}),[]);
assert.deepEqual(tugFaces(story.views[1],{player,active:false}),[]);
const sequences={};
for(const phase of new Set(stops.map(x=>x.phase).filter(Boolean))){
  let near=-Infinity,min=Infinity,max=0;
  for(let tick=0;tick<=120;tick++){
    const frame=sample(phase,tick);
    assert.equal(frame,sample(phase,tick));
    min=Math.min(min,frame.length);
    max=Math.max(max,frame.length);
    for(const {color,points,opacity=1} of frame){
      assert(opacity>=0&&opacity<=1&&points.length>=3);
      assert(color.length===3&&color.every(c=>c>=0&&c<=255));
      for(const [x,y,z]of points){
        assert(x< -30 && x> -50 && y> -1 && y<5 && z>0 && z<14);
        near=Math.max(near,x);
      }
    }
  }
  const last=sample(phase,120);
  assert.equal(last,sample(phase,999));
  assert.equal(last,sample(phase,0,true));
  assert.deepEqual(last,sample(phase,120,false,second));
  assert.notDeepEqual(last,sample(phase,0));
  assert.deepEqual(last,sample(phase,120));
  sequences[phase]={closestX:near,frames:121,minFaces:min,maxFaces:max};
}
// The last bow wave has a sin(pi) round-off in its opacity.
const rest=sample("home",120),arrived=sample("free",120);
assert.equal(arrived.length,rest.length);
for(const [i,f]of arrived.entries()){
  assert.deepEqual(f.points,rest[i].points);
  assert.deepEqual(f.color,rest[i].color);
  assert(Math.abs((f.opacity??1)-(rest[i].opacity??1))<1e-14);
}
const packet={name,cover,vertices:fender.vertices.length,faces:faces.length,materials,bounds,
  start:story.start,stops,sequences};
await writeFile(output,JSON.stringify(packet,null,2)+"\n");
console.log(name,faces.length,bounds,sequences);
