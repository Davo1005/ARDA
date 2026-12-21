// Isolate the two sewn badges in the rendered model. Check every original
// face and vertex after undoing their insertion into the equipment mesh.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync,writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';

const [before,after,action]=process.argv.slice(2);
const world='observatory',id='frontline-salvage';
const file=new URL('../verification/arda-worlds/crestmail/fit.json',import.meta.url);
const hashes={};
async function load(base,stage){
  const dir=pathToFileURL(resolve(base,'wwwroot/assets')+'/');
  const url=p=>new URL(p,dir);
  const read=p=>JSON.parse(readFileSync(url(p)));
  const {worldScene}=await import(url('worlds/observatory/scene.js'));
  const {dressSector}=await import(url('frontline-art.js'));
  const plan=read('maps/observatory.json'),extra=read('frontlines.json')[world];
  const scene=dressSector(worldScene,{...plan,world,blocks:plan.blocks.concat(extra.cover),
      walkSurfaces:[...plan.walkSurfaces??[],...extra.walkSurfaces]});
  hashes[stage]=createHash('sha256').update(readFileSync(url('worlds/observatory/aperture.js'))).digest('hex');
  const kit=scene.instances.filter(v=>v.mesh===id);
  assert.equal(kit.length,1);
  assert.deepEqual(kit[0].position,[8,0,-6.5]);
  assert.deepEqual(kit[0].scale,[2.1,1.85,.95]);
  assert.equal(kit[0].rotationY,0);
  return {mesh:scene.meshes.find(m=>m.id===id),materials:scene.materials,instances:scene.instances};
}
const a=await load(before,'before'),b=await load(after,'after');
assert.deepEqual(b.materials,a.materials);
assert.deepEqual(b.instances,a.instances);
const old=a.mesh,now=b.mesh;
const sides=[];
const project=([x,y,z])=>[x*2.1,y*1.85,z*.95];
const extra=new Set(),kept=[];
for(const side of [-1,1]){
  const points=[];
  let faces=0,triangles=0;
  for(const [index,{indices,material}] of now.faces.entries()){
    const vs=indices.map(i=>project(now.vertices[i]));
    if(!vs.every(([x,y,z])=>Math.abs(x+.59535)<.223 && Math.abs(y-1.395)<.238 && side*z>.404 && side*z<.417))continue;
    assert(Object.hasOwn(b.materials,material));
    extra.add(index);
    points.push(...vs);
    faces++;
    const [x0,y0,z0]=vs[0];
    for(let i=1;i<vs.length-1;i++){
      const [x1,y1,z1]=vs[i],[x2,y2,z2]=vs[i+1];
      assert.equal(z0,z1);
      assert.equal(z0,z2);
      assert(side*((x1-x0)*(y2-y0)-(x2-x0)*(y1-y0))>1e-10,'folded or reversed face '+index);
      triangles++;
    }
  }
  const mm=x=>Math.round(x*1e6)/1000;
  const lo=[0,1,2].map(k=>Math.min(...points.map(p=>p[k])));
  const hi=[0,1,2].map(k=>Math.max(...points.map(p=>p[k])));
  // The case has a dark front at .425 of its depth and a webbing face at .4435.
  const depth=points.map(p=>p[2]*side);
  const first=Math.min(...depth),last=Math.max(...depth);
  const gaps=[lo[0]-(-.413+.0125)*2.1,(-.154-.0125)*2.1-hi[0]];
  assert(Math.min(...gaps)>.023 && first>.425*.95 && last<.4435*.95);
  assert(hi[1]<(.952-.091/2)*1.85 && lo[1]>(.561+.035/2)*1.85);
  sides.push({side,faces,triangles,widthMm:mm(hi[0]-lo[0]),heightMm:mm(hi[1]-lo[1]),
              strapGapMm:gaps.map(mm),clothReliefMm:[mm(first-.425*.95),mm(last-.425*.95)],
              belowStrapsMm:mm(.4435*.95-last)});
}
const added=new Set();
for(const [i,face] of now.faces.entries()){
  if(extra.has(i))for(const j of face.indices)added.add(j);
  else kept.push(face);
}
const remap=new Map(),vertices=[];
for(const [i,v] of now.vertices.entries()){
  if(added.has(i))continue;
  remap.set(i,vertices.length);
  vertices.push(v);
}
assert.deepEqual(vertices,old.vertices);
assert.deepEqual(kept.map(f=>({...f,indices:f.indices.map(i=>remap.get(i))})),old.faces);
assert.deepEqual({...sides[0],side:1},sides[1]);
assert.equal(extra.size,124);
const count=m=>({faces:m.faces.length,vertices:m.vertices.length,
  triangles:m.faces.reduce((s,f)=>s+f.indices.length-2,0)});
const result={hashes,mesh:id,before:count(old),after:count(now),addedFaces:extra.size,
              addedVertices:added.size,sides};
if(action==='record')writeFileSync(file,JSON.stringify(result,null,2)+'\n');
assert.deepEqual(result,JSON.parse(readFileSync(file)));
console.log(result);
