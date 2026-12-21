// Isolate the knob faces in the rendered model. Check every original
// face and vertex after undoing their insertion into the equipment mesh.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync,writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';

const [before,after,action]=process.argv.slice(2);
const world='salt-archive',id='archive-register-radio';
const file=new URL('../verification/arda-worlds/copperband/fit.json',import.meta.url);
const hashes={};
async function load(base,stage){
  const dir=pathToFileURL(resolve(base,'wwwroot/assets')+'/');
  const url=p=>new URL(p,dir);
  const read=p=>JSON.parse(readFileSync(url(p)));
  const {worldScene}=await import(url('worlds/salt-archive/scene.js'));
  const {dressSector}=await import(url('frontline-art.js'));
  const plan=read('maps/salt-archive.json'),extra=read('frontlines.json')[world];
  const scene=dressSector(worldScene,{...plan,world,blocks:plan.blocks.concat(extra.cover),
      walkSurfaces:[...plan.walkSurfaces??[],...extra.walkSurfaces]});
  hashes[stage]=createHash('sha256').update(readFileSync(url('worlds/salt-archive/ledger.js'))).digest('hex');
  const kit=scene.instances.filter(v=>v.mesh===id);
  assert.equal(kit.length,1);
  assert.deepEqual(kit[0].position,[14.5,0,-13]);
  assert.deepEqual(kit[0].scale,[2.75,1.85,1.2]);
  assert.equal(kit[0].rotationY,0);
  return {drums:scene.meshes.find(m=>m.id==='frontline-salvage'),
          mesh:scene.meshes.find(m=>m.id===id),materials:scene.materials,instances:scene.instances};
}
const a=await load(before,'before'),b=await load(after,'after');
assert.deepEqual(b.materials,a.materials);
assert.deepEqual(b.instances,a.instances);
const old=a.mesh,now=b.mesh;
const sides=[],extra=new Set(),kept=[];
const centres=[.045,.12,.27];
assert.deepEqual(a.drums,b.drums);
for(const side of [-1,1]){
  const groups=centres.map(()=>[]);
  let triangles=0;
  for(const [i,{indices,material}] of now.faces.entries()){
    const vs=indices.map(j=>now.vertices[j]);
    const group=centres.findIndex(cx=>vs.every(([x,y,z])=>
      Math.abs(x-cx)<.021 && Math.abs(y-.632)<.033 && side*z>.3985 && side*z<.405));
    if(group<0)continue;
    assert(Object.hasOwn(b.materials,material));
    const cx=centres[group];
    const cap=b.drums.faces.find(f=>f.indices.length===8 && f.indices.every(j=>{
      const [x,y,z]=b.drums.vertices[j];
      return Math.abs(side*z-.3985)<1e-9 && Math.abs(Math.hypot((x-cx)/.021,(y-.632)/.033)-1)<1e-8;
    }));
    assert(cap,'missing mounting face');
    for(const [x,y,z] of vs){
      for(let k=0;k<8;k++){
        const angle=(k+.5)*Math.PI/4;
        const dot=(x-cx)/.021*Math.cos(angle)+(y-.632)/.033*Math.sin(angle);
        assert(dot<.90*Math.cos(Math.PI/8));
      }
      assert.equal(z,vs[0][2]);
    }
    for(let n=1;n<vs.length-1;n++){
      const [[x,y],[u,v],[r,s]]=[vs[0],vs[n],vs[n+1]];
      assert(side*((u-x)*(s-y)-(r-x)*(v-y))>1e-10,'reversed fan');
      triangles++;
    }
    extra.add(i);
    groups[group].push({material,depth:side*vs[0][2],vs});
  }
  const bearings=groups.map((disks,i)=>{
    assert.deepEqual(disks.map(p=>p.material),['flCopper','lgLatch','lgInk','lgSalt','lgLatch']);
    assert.deepEqual(disks.map(p=>p.vs.length),[8,5,8,4,8]);
    assert.deepEqual(disks.map(p=>p.depth),[.3996,.4004,.4012,.4021,.403]);
    const c=disks[3].vs;
    const dx=c.reduce((sum,[x])=>sum+x-centres[i],0)/.021;
    const dy=c.reduce((sum,[,y])=>sum+y-.632,0)/.033;
    return +Math.atan2(dx,dy).toFixed(3);
  });
  assert.deepEqual(bearings,[-.86,.24,1.16]);
  sides.push({side,faces:groups.flat().length,triangles,bearings,clearanceMm:[1.32,5.4]});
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
