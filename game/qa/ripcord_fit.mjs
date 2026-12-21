// Verify both torn ends sit on the parcels. Keep the open seams clear.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync,writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';

const [before,after,action]=process.argv.slice(2);
const world='saffron-tideworks',id='saffron-case';
const file=new URL('../verification/arda-worlds/ripcord/fit.json',import.meta.url);
const hashes={};
async function load(base,stage){
  const dir=pathToFileURL(resolve(base,'wwwroot/assets')+'/');
  const url=p=>new URL(p,dir);
  const read=p=>JSON.parse(readFileSync(url(p)));
  const {worldScene}=await import(url('worlds/saffron-tideworks/scene.js'));
  const {dressSector}=await import(url('frontline-art.js'));
  const plan=read('maps/saffron-tideworks.json'),extra=read('frontlines.json')[world];
  const scene=dressSector(worldScene,{...plan,world,blocks:plan.blocks.concat(extra.cover),
      walkSurfaces:[...plan.walkSurfaces??[],...extra.walkSurfaces]});
  hashes[stage]=createHash('sha256').update(readFileSync(url('worlds/saffron-tideworks/vane.js'))).digest('hex');
  const kit=scene.instances.filter(v=>v.mesh===id);
  assert.equal(kit.length,1);
  assert.deepEqual(kit[0].position,[0,0,-17]);
  assert.deepEqual(kit[0].scale,[3.5,1.65,1.4]);
  assert.equal(kit[0].rotationY,0);
  return {mesh:scene.meshes.find(m=>m.id===id),materials:scene.materials,instances:scene.instances};
}
const a=await load(before,'before'),b=await load(after,'after');
assert.deepEqual(b.materials,a.materials);
assert.deepEqual(b.instances,a.instances);
const old=a.mesh,now=b.mesh;
const sides=[],extra=new Set(),kept=[];
const key=(m,f)=>JSON.stringify([f.material,...f.indices.map(i=>m.vertices[i])]);
const prior=new Set(old.faces.map(f=>key(old,f)));
const parcels=[
  {bottom:.579,top:.683,left:-.009,right:.441,surface:.36},
  {bottom:.695,top:.799,left:-.027,right:.423,surface:.385},
  {bottom:.811,top:.915,left:-.045,right:.405,surface:.41}
];
for(const side of [-1,1]){
  let minGap=Infinity;
  const layers=parcels.map(()=>[]);
  for(const [i,f] of now.faces.entries()){
    if(prior.has(key(now,f)))continue;
    const pts=f.indices.map(j=>now.vertices[j]);
    if(pts[0][2]*side<0)continue;
    assert.equal(pts.length,4);
    const n=parcels.findIndex(({bottom,top,left,right,surface})=>pts.every(
      ([x,y,z])=>x>left && x<right && y>bottom && y<top && z*side>surface && z*side<.44
    ));
    assert(n>=0,JSON.stringify(pts));
    const {bottom,top}=parcels[n];
    for(const [,y] of pts)minGap=Math.min(minGap,y-bottom,top-y);
    for(let j=0;j<4;j++){
      const [x,y]=pts[j],[u,v]=pts[(j+1)%4],[s,t]=pts[(j+2)%4];
      assert(((u-x)*(t-y)-(v-y)*(s-x))*side>0);
    }
    assert(Object.hasOwn(b.materials,f.material));
    layers[n].push(f.material);
    extra.add(i);
  }
  const parcelFaces=layers.map(list=>list.length);
  assert.deepEqual(parcelFaces,[6,11,5]);
  assert.equal(layers[1].filter(v=>v==='sfStripe').length,3);
  assert(minGap*1650>2.9);
  sides.push({side,parcelFaces,triangles:parcelFaces.reduce((a,b)=>a+2*b,0),
      minGapMm:+(1650*minGap).toFixed(2)});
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
assert.equal(extra.size,44);
const count=m=>({faces:m.faces.length,vertices:m.vertices.length,
  triangles:m.faces.reduce((s,f)=>s+f.indices.length-2,0)});
const result={hashes,mesh:id,before:count(old),after:count(now),addedFaces:extra.size,
              addedVertices:added.size,sides};
if(action==='record')writeFileSync(file,JSON.stringify(result,null,2)+'\n');
assert.deepEqual(result,JSON.parse(readFileSync(file)));
console.log(result);
