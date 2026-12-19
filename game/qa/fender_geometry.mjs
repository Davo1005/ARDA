// Exercise the actual geometry and the scene assembly from both packages.
import assert from "node:assert/strict";
import {readFile, writeFile} from "node:fs/promises";
import {resolve} from "node:path";
import {pathToFileURL} from "node:url";

const world="cape-town", name="spindle-fender";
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
assert(bounds[0][1]<cover.x && bounds[2][1]<cover.z);
assert(bounds[1][0]>.15 && bounds[1][1]===cover.h);
const materials={};
const faces=fender.faces.map(({material,indices})=>{
  assert(after.materials[material],"Unresolved material "+material);
  materials[material]=(materials[material]||0)+1;
  return indices.map(i=>fender.vertices[i])
});
// Require continuous skin at the actual collision corner around the torso ray.
const corner=faces.filter(points=>points.some(([x,y,z])=>
  Math.abs(x-west)<1e-9 && Math.abs(z-south)<1e-9 && y<=1.21)
  && points.some(([x,y,z])=>Math.abs(x-west)<1e-9 && Math.abs(z-south)<1e-9 && y>=1.21));
assert.equal(corner.length,2);
for(const axis of [0,2])assert(corner.some(points=>points.every(p=>Math.abs(p[axis]-lo[axis])<1e-9)));
const maximum=corner.map(points=>Math.max(...points.map(p=>p[1])));
const minimum=corner.map(points=>Math.min(...points.map(p=>p[1])));
after.instances=after.instances.filter(p=>p!==pose);
after.meshes=after.meshes.filter(m=>m!==fender);
assert.deepEqual(after.layout,before.layout);
assert.deepEqual(after.line,before.line);
assert.deepEqual(after.instances,before.instances);
assert.deepEqual(after.meshes,before.meshes);
assert.deepEqual(Object.keys(after.materials).sort(),Object.keys(before.materials).sort());
const packet={name,cover,vertices:fender.vertices.length,faces:fender.faces.length,materials,bounds,
  cornerXZ:[west,south],continuousCornerY:[Math.max(...minimum),Math.min(...maximum)],
  retainedMeshes:before.meshes.length,retainedInstances:before.instances.length};
if(output)await writeFile(output,JSON.stringify(packet,null,2)+"\n");
console.log(packet);
