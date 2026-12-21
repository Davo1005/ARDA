// Verify the nursery blades on the covered and lifted versions of tray nine.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync,writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';

const [before,after,action]=process.argv.slice(2);
const world='rain-gardens',id='frontline-salvage';
const file=new URL('../verification/arda-worlds/dewlace/fit.json',import.meta.url);
async function load(base){
  const dir=pathToFileURL(resolve(base,'wwwroot/assets')+'/');
  const url=p=>new URL(p,dir);
  const read=p=>JSON.parse(readFileSync(url(p)));
  const {worldScene}=await import(url('worlds/rain-gardens/scene.js'));
  const {dressSector}=await import(url('frontline-art.js'));
  const plan=read('maps/rain-gardens.json'),extra=read('frontlines.json')[world];
  const arena={...plan,world,blocks:plan.blocks.concat(extra.cover),
      walkSurfaces:[...plan.walkSurfaces??[],...extra.walkSurfaces]};
  const scene=dressSector(worldScene,arena);
  const lifted=scene.hiddenTrayScene(0);
  const hash=createHash('sha256').update(readFileSync(url('worlds/rain-gardens/rill.js'))).digest('hex');
  const kit=scene.instances.filter(v=>v.mesh===id);
  assert.equal(kit.length,1);
  assert.deepEqual(kit[0].position,[-17,0,-7.5]);
  assert.deepEqual(kit[0].scale,[3.25,1.45,1.4]);
  assert.equal(kit[0].rotationY,Math.PI/2);
  const model=(s,name)=>s.meshes.find(m=>m.id===name);
  assert.notDeepEqual(model(scene,'frontline-screen-0'),model(lifted,'frontline-screen-0'));
  assert.deepEqual(model(scene,id),model(lifted,id));
  return {mesh:model(scene,id),hash,materials:scene.materials,instances:scene.instances,
    other:[scene,lifted].map(s=>s.meshes.filter(m=>m.id!==id))};
}
const a=await load(before),b=await load(after);
assert.deepEqual(a.materials,b.materials);
assert.deepEqual(a.instances,b.instances);
assert.deepEqual(a.other,b.other);
const old=a.mesh,now=b.mesh;
const xyz=([x,y,z])=>[3.25*x,1.45*y,1.4*z];
const sub=(x,y)=>x.map((v,i)=>v-y[i]);
const cross=([x,y,z],[u,v,w])=>[y*w-z*v,z*u-x*w,x*v-y*u];
const dot=(v,w)=>v.reduce((n,x,i)=>n+x*w[i],0);
const normal=(p,q,r)=>cross(sub(q,p),sub(r,p));
const leaf=f=>['flLeaf','flVine'].includes(f.material)&&f.indices.length===3;
const fixed=new Map(),blades=[];
const point=(mesh,i)=>xyz(mesh.vertices[i]);
let cursor=0;
for(const original of old.faces){
  if(!leaf(original)){
    const face=now.faces[cursor++];
    assert.equal(original.material,face.material);
    assert.equal(face.indices.length,original.indices.length);
    for(const [j,index] of original.indices.entries()){
      const out=face.indices[j];
      if(fixed.has(index))assert.equal(fixed.get(index),out);
      fixed.set(index,out);
      assert.deepEqual(old.vertices[index],now.vertices[out]);
    }
    continue;
  }
  const [p,q,t]=original.indices.map(i=>point(old,i));
  const n=normal(p,q,t),square=dot(n,n),distance=Math.sqrt(square);
  assert(distance>0);
  const parts=now.faces.slice(cursor,cursor+9);
  cursor+=parts.length;
  const rib=original.material==='flLeaf'?'dwRay':'rgBud';
  assert.equal(parts.filter(f=>f.material===rib).length,5);
  const edges=new Map();
  let doubleArea=0,veinArea=0;
  for(const {material,indices} of parts){
    assert(Object.hasOwn(b.materials,material));
    const vertices=indices.map(i=>point(now,i));
    for(const [k,v] of vertices.entries()){
      // Constrain every corner to the old triangle and reject T-junctions below.
      assert(Math.abs(dot(n,sub(v,p)))/distance<1e-10);
      for(const [l,r] of [[p,q],[q,t],[t,p]])assert(dot(normal(l,r,v),n)>=-1e-10*square);
      const i=indices[k],j=indices[(k+1)%indices.length];
      if(!edges.delete(j+','+i)){
        assert(!edges.has(i+','+j));
        edges.set(i+','+j,[v,vertices[(k+1)%indices.length]]);
      }
    }
    for(let k=1;k<vertices.length-1;k++){
      const weight=dot(normal(vertices[0],vertices[k],vertices[k+1]),n)/square;
      assert(weight>1e-7);
      doubleArea+=weight;
      if(material===rib)veinArea+=weight;
    }
  }
  assert(Math.abs(doubleArea-1)<1e-10);
  assert.equal(edges.size,9);
  for(const [v,w] of edges.values()){
    assert([[p,q],[q,t],[t,p]].some(([l,r])=>[v,w].every(u=>Math.abs(dot(normal(l,r,u),n))<1e-10*square)));
  }
  blades.push({side:original.material,areaMm2:Math.round(distance*5e5),coverage:+veinArea.toFixed(5)});
}
assert.equal(cursor,now.faces.length);
assert.equal(blades.length,26);
for(let k=0;k<26;k+=2){
  assert.equal(blades[k].side,'flLeaf');
  assert.deepEqual({...blades[k],side:'flVine'},blades[k+1]);
}
const counts=m=>({faces:m.faces.length,vertices:m.vertices.length,
  triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)});
const result={mesh:id,hashes:{before:a.hash,after:b.hash},before:counts(old),after:counts(now),
  fixedFaces:old.faces.length-26,addedVertices:now.vertices.length-old.vertices.length,
  addedFaces:now.faces.length-old.faces.length,states:['covered','lifted'],blades};
if(action==='record')writeFileSync(file,JSON.stringify(result,null,2)+'\n');
assert.deepEqual(result,JSON.parse(readFileSync(file)));
console.log(result.before,result.after,blades[0]);
