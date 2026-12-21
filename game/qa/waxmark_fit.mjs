// Isolate the wax impressions in the rendered model. Check every original
// face and vertex after undoing their insertion into the equipment mesh.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync,writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';

const [before,after,action]=process.argv.slice(2);
const world='tideglass-works',id='tideglass-pump';
const file=new URL('../verification/arda-worlds/waxmark/fit.json',import.meta.url);
const hashes={};
async function load(base,stage){
  const dir=pathToFileURL(resolve(base,'wwwroot/assets')+'/');
  const url=p=>new URL(p,dir);
  const read=p=>JSON.parse(readFileSync(url(p)));
  const {worldScene}=await import(url('worlds/tideglass-works/scene.js'));
  const {dressSector}=await import(url('frontline-art.js'));
  const plan=read('maps/tideglass-works.json'),extra=read('frontlines.json')[world];
  const scene=dressSector(worldScene,{...plan,world,blocks:plan.blocks.concat(extra.cover),
      walkSurfaces:[...plan.walkSurfaces??[],...extra.walkSurfaces]});
  hashes[stage]=createHash('sha256').update(readFileSync(url('worlds/tideglass-works/flask.js'))).digest('hex');
  const kit=scene.instances.filter(v=>v.mesh===id);
  assert.equal(kit.length,1);
  assert.deepEqual(kit[0].position,[-1.5,0,-13]);
  assert.deepEqual(kit[0].scale,[3.5,1.65,1.15]);
  assert.equal(kit[0].rotationY,0);
  return {mesh:scene.meshes.find(m=>m.id===id),materials:scene.materials,instances:scene.instances};
}
const a=await load(before,'before'),b=await load(after,'after');
assert.deepEqual(b.materials,a.materials);
assert.deepEqual(b.instances,a.instances);
const old=a.mesh,now=b.mesh;
const sides=[],extra=new Set(),kept=[];
const centres=[.056,.228,.394];
for(const side of [-1,1]){
  const groups=centres.map(()=>[]);
  let triangles=0,margin=Infinity;
  for(const [i,{indices,material}] of now.faces.entries()){
    const vs=indices.map(j=>now.vertices[j]);
    const local=cx=>vs.map(([x,y,z])=>[(x-cx)*3.5-.134,(y-.729)*1.65-.149,z*side]);
    const tag=centres.findIndex(cx=>local(cx).every(([u,v,d])=>
      Math.abs(u)<.0315 && Math.abs(v+.001)<.039 && d>.405 && d<.409));
    if(tag<0)continue;
    const quad=local(centres[tag]);
    if(quad.every(([u,v,d])=>d===.407))continue; // original pale slot
    assert(Object.hasOwn(b.materials,material));
    assert.equal(vs.length,4);
    assert(quad.every(([u,v,d])=>[.4056,.4079,.4082].includes(d)));
    // There is a separating edge for each trapezoid and the full original slot.
    const slot=[[-.0135,-.0075],[-.0135,.0095],[.0135,.0095],[.0135,-.0075]];
    assert(quad.some(([x,y],j)=>{
      const [a,b]=quad[(j+1)%4];
      return slot.every(([u,v])=>side*((a-x)*(v-y)-(b-y)*(u-x))<0);
    }));
    for(const [u,v] of quad)margin=Math.min(margin,.0315-Math.abs(u),.039-Math.abs(v+.001));
    for(let n=1;n<3;n++){
      const [[x,y],[u,v],[r,s]]=[vs[0],vs[n],vs[n+1]];
      assert(side*((u-x)*(s-y)-(r-x)*(v-y))>1e-10,'reversed fan');
      triangles++;
    }
    groups[tag].push(material);
    extra.add(i);
  }
  for(const group of groups)assert.deepEqual(group,
    ['twBrass','twInk','twInk','twInk','twInk','twInk','twSling','twBrass','twPaper']);
  sides.push({side,faces:groups.flat().length,triangles,seals:groups.length,marginMm:+(margin*1000).toFixed(2)});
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
