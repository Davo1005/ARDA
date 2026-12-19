// Exercise the actual geometry and the scene assembly from both packages.
import assert from "node:assert/strict";
import {readFile, writeFile} from "node:fs/promises";
import {resolve} from "node:path";
import {pathToFileURL} from "node:url";

const world="tokyo", name="coil-rivet";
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
const guard=only(after.meshes.filter(m=>m.id===name));
const pose=only(after.instances.filter(p=>p.mesh===name));
assert(guard.decoration);
assert.deepEqual(pose.position,[0,0,0]);
assert.deepEqual(pose.scale,[1,1,1]);
assert.equal(pose.rotationY,0);
const cover=after.line.cover[2];
assert.deepEqual(cover,{x:4,z:-16,w:3.8,d:.75,h:1.85});
const west=cover.x-cover.w/2,south=cover.z-cover.d/2;
const lo=[west,0,south],hi=[cover.x+cover.w/2,cover.h,cover.z+cover.d/2];
const bounds=lo.map((_,i)=>{
  const values=guard.vertices.map(p=>p[i]);
  const a=Math.min(...values),b=Math.max(...values);
  assert(a>=lo[i]-1e-10 && b<=hi[i]+1e-10,"Corner extends beyond cover");
  return [a,b].map(n=>+n.toFixed(6))
});
assert.deepEqual(bounds,[[2.1,5.9],[.94,1.6872],[-16.375,-15.625]]);
assert.equal(bounds[1][0],after.line.cover[7].h);
const materials={};
const faces=guard.faces.map(({material,indices})=>{
  assert(after.materials[material],"Unresolved material "+material);
  materials[material]=(materials[material]||0)+1;
  return indices.map(i=>guard.vertices[i])
});
// A torso segment enters on one limiting plane and leaves on the
// perpendicular one. Check both surfaces against the actual world vertices.
const corners=[];
for(const [x,z,minX,minZ] of [[lo[0],lo[2],.009,.063],[lo[0],hi[2],.019,.190],[hi[0],hi[2],.024,.215]]){
  const surfaces=[];
  for(const [axis,limit,normal,span] of [
    [0,x,x===west?-1:1,minZ],[2,z,z===south?-1:1,minX]
  ]){
    const along=2-axis;
    const face=only(faces.filter(points=>
      points.every(p=>Math.abs(p[axis]-limit)<1e-9) &&
      points.some(p=>Math.abs(p[along]-(axis===0?z:x))<1e-9) &&
      Math.min(...points.map(p=>p[1]))<1.21 && Math.max(...points.map(p=>p[1]))>1.21));
    const [a,b,c]=face;
    const u=b.map((v,i)=>v-a[i]),v=c.map((v,i)=>v-a[i]);
    const cross=[u[1]*v[2]-u[2]*v[1],0,u[0]*v[1]-u[1]*v[0]];
    assert(cross[axis]*normal>0);
    const width=Math.max(...face.map(p=>p[along]))-Math.min(...face.map(p=>p[along]));
    assert(width>=span);
    const index=faces.indexOf(face);
    assert.equal(guard.faces[index].material,"flSteel");
    surfaces.push({axis:axis===0?"X":"Z",face:index,width:+width.toFixed(6),
      bottom:+Math.min(...face.map(p=>p[1])).toFixed(6),top:+Math.max(...face.map(p=>p[1])).toFixed(6)});
  }
  corners.push({x,z,surfaces});
}
after.instances=after.instances.filter(p=>p!==pose);
after.meshes=after.meshes.filter(m=>m!==guard);
assert.deepEqual(after.layout,before.layout);
assert.deepEqual(after.line,before.line);
assert.deepEqual(after.instances,before.instances);
assert.deepEqual(after.meshes,before.meshes);
assert.deepEqual(Object.keys(after.materials).sort(),Object.keys(before.materials).sort());
const packet={name,cover,vertices:guard.vertices.length,faces:guard.faces.length,materials,bounds,
  corners,
  retainedMeshes:before.meshes.length,retainedInstances:before.instances.length};
if(output)await writeFile(output,JSON.stringify(packet,null,2)+"\n");
console.log(packet);
