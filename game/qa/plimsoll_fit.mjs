// Verify the new markers against the existing scales on both faces.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync,writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';

const [before,after,action]=process.argv.slice(2);
const world='cloudbell-conservatory',id='frontline-salvage';
const file=new URL('../verification/arda-worlds/plimsoll/fit.json',import.meta.url);
const hashes={};
async function load(base,stage){
  const dir=pathToFileURL(resolve(base,'wwwroot/assets')+'/');
  const url=p=>new URL(p,dir);
  const read=p=>JSON.parse(readFileSync(url(p)));
  const {worldScene}=await import(url('worlds/cloudbell-conservatory/scene.js'));
  const {dressSector}=await import(url('frontline-art.js'));
  const plan=read('maps/cloudbell-conservatory.json'),extra=read('frontlines.json')[world];
  const scene=dressSector(worldScene,{...plan,world,blocks:plan.blocks.concat(extra.cover),
      walkSurfaces:[...plan.walkSurfaces??[],...extra.walkSurfaces]});
  hashes[stage]=createHash('sha256').update(readFileSync(url('worlds/cloudbell-conservatory/vent.js'))).digest('hex');
  const kit=scene.instances.filter(v=>v.mesh===id);
  assert.equal(kit.length,1);
  assert.deepEqual(kit[0].position,[-19.5,0,-6.5]);
  assert.deepEqual(kit[0].scale,[3,2.05,1.2]);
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
const centres=[.168,.684,1.182],levels=[1.493,1.383,1.579];
for(const side of [-1,1]){
  const tanks=centres.map((x,i)=>({x,water:levels[i],materials:[],goldGapMm:Infinity,
    tickGapMm:Infinity,glintGapMm:Infinity,top:-Infinity,bottom:Infinity}));
  for(const [i,f] of now.faces.entries()){
    if(prior.has(key(now,f)))continue;
    const pts=f.indices.map(j=>now.vertices[j]);
    if(pts[0][2]*side<0)continue;
    assert.equal(pts.length,4);
    const tank=tanks.find(t=>pts.every(([u])=>Math.abs(u*3-t.x)<.067));
    assert(tank);
    for(const [u,v,d] of pts){
      const x=3*u-tank.x,y=2.05*v;
      assert(1.2*d*side>.481 && 1.2*d*side<.489);
      assert(y>1.268 && y<1.604);
      tank.top=Math.max(y,tank.top);
      tank.bottom=Math.min(y,tank.bottom);
      tank.goldGapMm=Math.min(tank.goldGapMm,Math.round((1.604-y)*10000)/10);
      tank.tickGapMm=Math.min(tank.tickGapMm,Math.round((.0755-x)*10000)/10);
      tank.glintGapMm=Math.min(tank.glintGapMm,Math.round((x+.1025)*10000)/10);
    }
    for(let j=0;j<4;j++){
      const [x,y]=pts[j],[u,v]=pts[(j+1)%4],[s,t]=pts[(j+2)%4];
      assert(((u-x)*(t-y)-(v-y)*(s-x))*side>0);
    }
    assert(Object.hasOwn(b.materials,f.material));
    tank.materials.push(f.material);
    extra.add(i);
  }
  for(const t of tanks){
    assert.deepEqual(t.materials,['vtGlass','vtDial','vtPeak','vtDial','vtCool']);
    assert(t.goldGapMm>=16 && t.tickGapMm>=9.5 && t.glintGapMm>=36.5);
    assert(Math.abs(t.top-t.water-.009)<1e-10 && Math.abs(t.bottom-t.water+.0495)<1e-10);
  }
  sides.push({side,tanks});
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
assert.equal(extra.size,30);
const count=m=>({faces:m.faces.length,vertices:m.vertices.length,
  triangles:m.faces.reduce((s,f)=>s+f.indices.length-2,0)});
const result={hashes,mesh:id,before:count(old),after:count(now),addedFaces:extra.size,
              addedVertices:added.size,sides};
if(action==='record')writeFileSync(file,JSON.stringify(result,null,2)+'\n');
assert.deepEqual(result,JSON.parse(readFileSync(file)));
console.log(result);
