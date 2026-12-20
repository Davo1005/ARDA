// Exercise the actual geometry and the scene assembly from both packages.
import assert from "node:assert/strict";
import {readFile, writeFile} from "node:fs/promises";
import {resolve} from "node:path";
import {pathToFileURL} from "node:url";

const world="lisbon", name="wickglass-marker";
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
const marker=only(after.meshes.filter(m=>m.id===name));
const pose=only(after.instances.filter(p=>p.mesh===name));
assert(marker.decoration);
assert.deepEqual(pose.position,[0,0,0]);
assert.deepEqual(pose.scale,[1,1,1]);
assert.equal(pose.rotationY,0);
const materials={};
const faces=marker.faces.map(({material,indices})=>{
  assert(after.materials[material],"Unresolved material "+material);
  materials[material]=(materials[material]||0)+1;
  return indices.map(i=>marker.vertices[i])
});
after.instances=after.instances.filter(p=>p!==pose);
after.meshes=after.meshes.filter(m=>m!==marker);
// Keep material settings and relative texture paths comparable across checkouts.
for (const [pkg,root] of [[before,oldRoot],[after,newRoot]]) {
  const prefix=pathToFileURL(resolve(root,"wwwroot")).href;
  pkg.materials=JSON.parse(JSON.stringify(pkg.materials).replaceAll(prefix,"."));
}
for(const field of ["layout","line","instances","materials"])
  assert.deepEqual(after[field],before[field],field);
assert.equal(faces.length,270);
assert.deepEqual(after.meshes,before.meshes);
const post=only(after.layout.blocks.filter(b=>b.id==="lisbon-lamp-2"));
const extent=(points,i)=>[Math.min(...points.map(p=>p[i])),Math.max(...points.map(p=>p[i]))];
const intervals={};
for(const [part,lo,hi] of [["foot",0,58],["glass",58,109],["tiles",109,270]]){
  const points=faces.slice(lo,hi).flat();
  const bounds=intervals[part]=[0,1,2].map(i=>extent(points,i));
  if(part==="foot"){
    assert(bounds[1][0]>=0 && bounds[1][1]<=.435);
    for(const [x,,z] of points){
      assert(Math.abs(x-post.x)<=post.w/2+.005);
      assert(Math.abs(z-post.z)<=post.d/2+.005);
    }
  }else if(part==="glass")assert(bounds[1][0]>=3.115 && bounds[1][1]<=post.h);
  else assert(bounds[1][0]>2.3 && bounds[1][1]<3.8);
}
const load=root=>import(pathToFileURL(resolve(root,"wwwroot","frontline-tour.js")));
const api=await load(newRoot),prior=await load(oldRoot);
for(const key of ["waymarkStory","breaklineStory","gullwingStory"])assert.deepEqual(api[key](),prior[key]());
const story=api.wickglassStory(),options=api.storyOptions;
assert.deepEqual(options(story,null),[{step:0,label:"Light path"}]);
const stops=story.views.map(({arrivalClue:text,...pose},i)=>{
  const choices=options(story,{storyStep:i});
  assert.equal(new Set(choices.map(x=>x.label)).size,2);
  return {text,...pose,choices};
});
for(let j=0;j<stops.length;j++){
  const seen=new Set([j]);
  for(const i of seen)for(const {step}of stops[i].choices)seen.add(step);
  assert.equal(seen.size,11);
}
assert.deepEqual(stops.map(s=>s.wick),[null,null,null,null,"spark","spark","wait","alarm","ride","lit","home"]);
const {worldScene}=await import(pathToFileURL(resolve(newRoot,"wwwroot/assets/worlds/lisbon/scene.js")));
const player={wick:{stage:"ride",elapsed:1850,still:false}};
const draw=(active,player)=>worldScene.viewFaces({},0,{active,player,canvas:{}});
assert.deepEqual(draw(true,player),draw(true,{}));
assert(draw(false,player).length>draw(false,{}).length);
if(output)await writeFile(output,JSON.stringify({intervals,materials,faces:faces.length,stops},null,2)+"\n");
