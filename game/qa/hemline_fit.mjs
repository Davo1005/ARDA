// Compare the stitched ribbon on both faces against the original field case.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync,writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';

const [before,after,action]=process.argv.slice(2);
const world='cinder-library',id='frontline-salvage';
const file=new URL('../verification/arda-worlds/hemline/fit.json',import.meta.url);
const hashes={};
async function load(base,stage){
  const dir=pathToFileURL(resolve(base,'wwwroot/assets')+'/');
  const url=p=>new URL(p,dir);
  const read=p=>JSON.parse(readFileSync(url(p)));
  const {worldScene}=await import(url('worlds/cinder-library/scene.js'));
  const {dressSector}=await import(url('frontline-art.js'));
  const plan=read('maps/cinder-library.json'),extra=read('frontlines.json')[world];
  const scene=dressSector(worldScene,{...plan,world,blocks:plan.blocks.concat(extra.cover),
      walkSurfaces:[...plan.walkSurfaces??[],...extra.walkSurfaces]});
  hashes[stage]=createHash('sha256').update(readFileSync(url('worlds/cinder-library/bookmark.js'))).digest('hex');
  const kit=scene.instances.filter(v=>v.mesh===id);
  assert.equal(kit.length,1);
  assert.deepEqual(kit[0].position,[-11,0,-13.5]);
  assert.deepEqual(kit[0].scale,[2.75,1.85,1.15]);
  assert.equal(kit[0].rotationY,0);
  return {mesh:scene.meshes.find(m=>m.id===id),materials:scene.materials,instances:scene.instances};
}
const a=await load(before,'before'),b=await load(after,'after');
assert.deepEqual(b.materials,a.materials);
assert.deepEqual(b.instances,a.instances);
const old=a.mesh,now=b.mesh;
const sides=[],extra=new Set(),kept=[];
const close=(a,b)=>Math.abs(a-b)<1e-12;
for(const side of [-1,1]){
  let triangles=0,margin=Infinity;
  const layers=[],threads=[];
  for(const [i,f] of now.faces.entries()){
    const vs=f.indices.map(j=>now.vertices[j]);
    const local=vs.map(([x,y,z])=>[(x*2.75+.739)/.918,(y*1.85-1.339)/.918,z*1.15*side-.537]);
    if(!local.every(([u,v,d])=>u>.245 && u<.367 && v>-.364 && v<.388 && d>.0095 && d<.0125))continue;
    assert.equal(vs.length,4);
    assert(Object.hasOwn(b.materials,f.material));
    // The gold tab has a raked upper edge and ends at the fork at v=-.364.
    for(const [u,v,d] of local){
      assert(close(d,local[0][2]));
      const clearance=Math.min(u-.246,.366-u,v+.364,.360+(u-.246)*.225-v);
      assert(clearance>=-1e-10);
      if(f.material==='bmPaper' && close(d,.012)){
        assert(u>.250 && u<.277);
        // Measure perpendicular to the slanted top of the fold.
        const slope=.006/.027;
        margin=Math.min(margin,u-.250,.277-u,v+.354,(.349+(u-.250)*slope-v)/Math.hypot(1,slope));
      }
    }
    for(let j=1;j<3;j++){
      const [[x,y],[a,b],[u,v]]=[vs[0],vs[j],vs[j+1]];
      assert(side*((a-x)*(v-y)-(b-y)*(u-x))>1e-10);
      triangles++;
    }
    const depth=Math.round(local[0][2]*1000);
    if(depth===12)threads.push(Math.min(...local.map(([u,v])=>v)));
    layers.push([f.material,depth]);
    extra.add(i);
  }
  assert.deepEqual(layers,[['clOchre',10],['foWine',11],
      ...Array.from({length:9},()=>['bmPaper',12]),['bmPaper',10]]);
  assert(threads.every((v,i)=>close(v,-.327+.079*i)));
  assert(margin*.918>.0045);
  sides.push({side,faces:layers.length,triangles,stitches:threads.length,threadMarginMm:+(margin*918).toFixed(3)});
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
assert.equal(extra.size,24);
const count=m=>({faces:m.faces.length,vertices:m.vertices.length,
  triangles:m.faces.reduce((s,f)=>s+f.indices.length-2,0)});
const result={hashes,mesh:id,before:count(old),after:count(now),addedFaces:extra.size,
              addedVertices:added.size,sides};
if(action==='record')writeFileSync(file,JSON.stringify(result,null,2)+'\n');
assert.deepEqual(result,JSON.parse(readFileSync(file)));
console.log(result);
