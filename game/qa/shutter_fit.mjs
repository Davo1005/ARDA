// Verify the mitten plates between the straps on both faces.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync,writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';

const [before,after,action]=process.argv.slice(2);
const world='kestrel-cableway',id='frontline-salvage';
const file=new URL('../verification/arda-worlds/shutter/fit.json',import.meta.url);
const hashes={};
async function load(base,stage){
  const dir=pathToFileURL(resolve(base,'wwwroot/assets')+'/');
  const url=p=>new URL(p,dir);
  const read=p=>JSON.parse(readFileSync(url(p)));
  const {worldScene}=await import(url('worlds/kestrel-cableway/scene.js'));
  const {dressSector}=await import(url('frontline-art.js'));
  const plan=read('maps/kestrel-cableway.json'),extra=read('frontlines.json')[world];
  const scene=dressSector(worldScene,{...plan,world,blocks:plan.blocks.concat(extra.cover),
      walkSurfaces:[...plan.walkSurfaces??[],...extra.walkSurfaces]});
  hashes[stage]=createHash('sha256').update(readFileSync(url('worlds/kestrel-cableway/lantern.js'))).digest('hex');
  const kit=scene.instances.filter(v=>v.mesh===id);
  assert.equal(kit.length,1);
  assert.deepEqual(kit[0].position,[-7,0,-17]);
  assert.deepEqual(kit[0].scale,[3.25,1.45,1.15]);
  assert.equal(kit[0].rotationY,Math.PI/2);
  return {mesh:scene.meshes.find(m=>m.id===id),materials:scene.materials,instances:scene.instances};
}
const a=await load(before,'before'),b=await load(after,'after');
assert.deepEqual(b.materials,a.materials);
assert.deepEqual(b.instances,a.instances);
const old=a.mesh,now=b.mesh;
const extra=new Set(),kept=[],sides=[];
const key=(m,f)=>JSON.stringify([f.material,...f.indices.map(i=>m.vertices[i])]);
const prior=new Set(old.faces.map(f=>key(old,f)));
const scaled=([x,y,z])=>[x*3.25,y*1.45,z*1.15];
const mm=d=>Math.round(d*10000)/10;
for(const side of [-1,1]){
  const faces=[];
  for(const [i,f] of now.faces.entries()){
    if(prior.has(key(now,f)))continue;
    const pts=f.indices.map(j=>scaled(now.vertices[j]));
    if(pts[0][2]*side<0)continue;
    const area=pts.reduce((a,[x,y],i)=>{
      const [u,v]=pts[(i+1)%pts.length];
      return a+x*v-y*u;
    },0)/2;
    assert(area*side>0);
    for(const [x,y,d] of pts){
      assert(-1.302<x && x<-.541);
      assert(.912<y && y<1.314);
      assert(d*side>.489 && d*side<.51);
    }
    faces.push({material:f.material,pts});
    extra.add(i);
  }
  assert.equal(faces.length,36);
  // The picture is handed like the real passenger, even from the other path.
  const centre=mat=>{
    const points=faces.filter(f=>f.material===mat).flatMap(f=>f.pts);
    return points.reduce((sum,[x])=>sum-side*(x+.82),0)/points.length;
  };
  assert(centre('ltGlove')<centre('ltAmber'));
  const points=faces.flatMap(f=>f.pts);
  const straps=old.faces.filter(f=>f.material==='flRubber')
      .map(f=>f.indices.map(i=>scaled(old.vertices[i])))
      .filter(pts=>pts.every(([x,y,d])=>x<0&&y>.9&&d*side>.509));
  assert.equal(straps.length,2);
  const strapGapMm=mm(Math.min(...straps.flat().map(([u])=>
    Math.min(...points.map(([x])=>Math.abs(x-u))))));
  const lidGapMm=mm(Math.min(...points.map(([,y])=>1.314-y)));
  const depthMm=[Math.min,Math.max].map(fn=>mm(fn(...points.map(([, ,d])=>side*d))));
  const materials=Object.fromEntries([...new Set(faces.map(f=>f.material))].map(m=>
    [m,faces.filter(f=>f.material===m).length]));
  assert(strapGapMm>30 && lidGapMm>50);
  sides.push({side,strapGapMm,lidGapMm,depthMm,materials});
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
assert.equal(extra.size,72);
const count=m=>({faces:m.faces.length,vertices:m.vertices.length,
  triangles:m.faces.reduce((s,f)=>s+f.indices.length-2,0)});
const result={hashes,mesh:id,before:count(old),after:count(now),addedFaces:extra.size,
              addedVertices:added.size,sides};
if(action==='record')writeFileSync(file,JSON.stringify(result,null,2)+'\n');
assert.deepEqual(result,JSON.parse(readFileSync(file)));
console.log(result);
