// Isolate the enamel marks in the rendered model. Check every original
// face and vertex after undoing their insertion into the equipment mesh.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync,writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';

const [before,after,action]=process.argv.slice(2);
const world='harbor',id='frontline-salvage';
const file=new URL('../verification/arda-worlds/brineglass/fit.json',import.meta.url);
const hashes={};
async function load(base,stage){
  const dir=pathToFileURL(resolve(base,'wwwroot/assets')+'/');
  const url=p=>new URL(p,dir);
  const read=p=>JSON.parse(readFileSync(url(p)));
  const {worldScene}=await import(url('worlds/harbor/scene.js'));
  const {dressSector}=await import(url('frontline-art.js'));
  const plan=read('maps/harbor.json'),extra=read('frontlines.json')[world];
  const scene=dressSector(worldScene,{...plan,world,blocks:plan.blocks.concat(extra.cover),
      walkSurfaces:[...plan.walkSurfaces??[],...extra.walkSurfaces]});
  hashes[stage]=createHash('sha256').update(readFileSync(url('worlds/harbor/drawdown.js'))).digest('hex');
  const kit=scene.instances.filter(v=>v.mesh===id);
  assert.equal(kit.length,1);
  assert.deepEqual(kit[0].position,[-3.5,0,-5]);
  assert.deepEqual(kit[0].scale,[2.1,1.65,.95]);
  assert.equal(kit[0].rotationY,0);
  return {mesh:scene.meshes.find(m=>m.id===id),materials:scene.materials,instances:scene.instances};
}
const a=await load(before,'before'),b=await load(after,'after');
assert.deepEqual(b.materials,a.materials);
assert.deepEqual(b.instances,a.instances);
const old=a.mesh,now=b.mesh;
const sides=[];
const project=([x,y,z])=>[x*2.1,y*1.65,z*.95];
const extra=new Set(),kept=[];
for(const side of [-1,1]){
  const points=[];
  let faces=0,triangles=0;
  for(const [index,{indices,material}] of now.faces.entries()){
    const vs=indices.map(i=>project(now.vertices[i]));
    if(!vs.every(([x,y,z])=>Math.hypot(x+.5607,y-1.25895)<.168 && side*z>.4579 && side*z<.4601))continue;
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
  // Test every triangle against the dial layers and reserve the hub and tick marks.
  const depth=points.map(p=>p[2]*side);
  const radii=points.map(([x,y])=>Math.hypot(x+.5607,y-1.25895));
  const first=Math.min(...depth),last=Math.max(...depth);
  const rays=points.filter(([,y])=>y>=1.25895);
  const maxRay=Math.max(...rays.map(([x,y])=>Math.hypot(x+.5607,y-1.25895)));
  const hubGap=Math.min(...radii)-.039;
  const rimGap=.203*Math.cos(Math.PI/16)-Math.max(...radii);
  assert(first>.457 && last<.462 && hubGap>.014 && rimGap>.03 && maxRay<.135);
  sides.push({side,faces,triangles,widthMm:mm(hi[0]-lo[0]),heightMm:mm(hi[1]-lo[1]),
              hubGapMm:mm(hubGap),rimGapMm:mm(rimGap),tickGapMm:mm(.147-maxRay),
              enamelMm:[mm(first-.457),mm(last-.457)],belowNeedleMm:mm(.462-last)});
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
assert.equal(extra.size,54);
const count=m=>({faces:m.faces.length,vertices:m.vertices.length,
  triangles:m.faces.reduce((s,f)=>s+f.indices.length-2,0)});
const result={hashes,mesh:id,before:count(old),after:count(now),addedFaces:extra.size,
              addedVertices:added.size,sides};
if(action==='record')writeFileSync(file,JSON.stringify(result,null,2)+'\n');
assert.deepEqual(result,JSON.parse(readFileSync(file)));
console.log(result);
