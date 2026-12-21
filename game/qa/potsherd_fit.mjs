// Isolate the nursery tags in the rendered model. Check every original
// face and vertex after undoing their insertion into the equipment mesh.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync,writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';

const [before,after,action]=process.argv.slice(2);
const world='reedline-conservatory',id='reed-bed';
const file=new URL('../verification/arda-worlds/potsherd/fit.json',import.meta.url);
const hashes={};
async function load(base,stage){
  const dir=pathToFileURL(resolve(base,'wwwroot/assets')+'/');
  const url=p=>new URL(p,dir);
  const read=p=>JSON.parse(readFileSync(url(p)));
  const {worldScene}=await import(url('worlds/reedline-conservatory/scene.js'));
  const {dressSector}=await import(url('frontline-art.js'));
  const plan=read('maps/reedline-conservatory.json'),extra=read('frontlines.json')[world];
  const scene=dressSector(worldScene,{...plan,world,blocks:plan.blocks.concat(extra.cover),
      walkSurfaces:[...plan.walkSurfaces??[],...extra.walkSurfaces]});
  hashes[stage]=createHash('sha256').update(readFileSync(url('worlds/reedline-conservatory/power.js'))).digest('hex');
  const kit=scene.instances.filter(v=>v.mesh===id);
  assert.equal(kit.length,1);
  assert.deepEqual(kit[0].position,[-20,0,-9]);
  assert.deepEqual(kit[0].scale,[3,2.05,1.4]);
  assert.equal(kit[0].rotationY,0);
  return {mesh:scene.meshes.find(m=>m.id===id),materials:scene.materials,instances:scene.instances};
}
const a=await load(before,'before'),b=await load(after,'after');
assert.deepEqual(b.materials,a.materials);
assert.deepEqual(b.instances,a.instances);
const old=a.mesh,now=b.mesh;
const sides=[],extra=new Set(),kept=[];
const centres=[.039,.208,.377];
for(const side of [-1,1]){
  const groups=centres.map(()=>[]);
  let triangles=0,margin=Infinity;
  for(const [i,{indices,material}] of now.faces.entries()){
    const vs=indices.map(j=>now.vertices[j]);
    const local=cx=>vs.map(([x,y,z])=>[x-cx,y-.625,z*side]);
    const tag=centres.findIndex(cx=>local(cx).every(([u,v,d])=>
      Math.abs(u)<.029 && Math.abs(v)<.011 && d>.428 && d<.436));
    if(tag<0 || material==='rlCream')continue;
    const pts=local(centres[tag]);
    assert(Object.hasOwn(b.materials,material));
    for(const [u,v,d] of pts){
      // The pot widens linearly from .034 to .046. Its lip starts at .6375.
      const width=.034+(v+.019)/3;
      const clearance=Math.min(3*(width-Math.abs(u)),2.05*(.0125-v),2.05*(v+.019));
      assert(clearance>.005);
      margin=Math.min(margin,clearance);
      assert.equal(d,pts[0][2]);
      if(d===.435){
        assert(Math.abs(u)<.009 && Math.abs(v)<.007);
      }else if(d>=.432){
        assert(Math.abs(u)>.009); // cord holes clear the existing panel
      }
    }
    for(let j=1;j+1<vs.length;j++){
      const [[x,y],[a,b],[u,v]]=[vs[0],vs[j],vs[j+1]];
      assert(side*((a-x)*(v-y)-(b-y)*(u-x))>1e-10,'inverted triangle');
      triangles++;
    }
    groups[tag].push([material,pts.length,pts[0][2]]);
    extra.add(i);
  }
  for(const group of groups)assert.deepEqual(group,[
    ['rlInk',8,.429],['rlBrass',8,.430],['rlWarm',8,.431],
    ['rlClay',4,.432],['rlInk',4,.433],['rlClay',4,.432],['rlInk',4,.433],['rlInk',6,.435]
  ]);
  sides.push({side,faces:groups.flat().length,triangles,labels:groups.length,marginMm:+(margin*1000).toFixed(3)});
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
assert.equal(extra.size,48);
const count=m=>({faces:m.faces.length,vertices:m.vertices.length,
  triangles:m.faces.reduce((s,f)=>s+f.indices.length-2,0)});
const result={hashes,mesh:id,before:count(old),after:count(now),addedFaces:extra.size,
              addedVertices:added.size,sides};
if(action==='record')writeFileSync(file,JSON.stringify(result,null,2)+'\n');
assert.deepEqual(result,JSON.parse(readFileSync(file)));
console.log(result);
