// Check both sets of open bolt holes, the slanted glazing and the original van.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync,writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';

const [before,after,action]=process.argv.slice(2);
const world='opal-viaduct',id='survey-van';
const file=new URL('../verification/arda-worlds/rivetmark/fit.json',import.meta.url);
const hashes={};
async function load(base,stage){
  const dir=pathToFileURL(resolve(base,'wwwroot/assets')+'/');
  const url=p=>new URL(p,dir);
  const read=p=>JSON.parse(readFileSync(url(p)));
  const {worldScene}=await import(url('worlds/opal-viaduct/scene.js'));
  const {dressSector}=await import(url('frontline-art.js'));
  const plan=read('maps/opal-viaduct.json'),extra=read('frontlines.json')[world];
  const scene=dressSector(worldScene,{...plan,world,blocks:plan.blocks.concat(extra.cover),
      walkSurfaces:[...plan.walkSurfaces??[],...extra.walkSurfaces]});
  hashes[stage]=createHash('sha256').update(readFileSync(url('worlds/opal-viaduct/trestle.js'))).digest('hex');
  const kit=scene.instances.filter(v=>v.mesh===id);
  assert.equal(kit.length,1);
  assert.deepEqual(kit[0].position,[-10,0,-13]);
  assert.deepEqual(kit[0].scale,[3.25,1.45,1.2]);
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
  let washers=0,triangles=0,margin=Infinity;
  for(const high of [true,false]){
    // Invert the two label projections, including the slope of the window.
    const unproject=([x,y,z])=>{
      const u=side*((high ? .214:.025)-x)/(high ? .184:.174);
      const v=(y-(high ? .715:.435))/(high ? .206:.115);
      const base=high ? .424-.033*(y-.55)/.291+.0004:.43385;
      return [u,v,z*side-base];
    };
    for(const x of [-.385,-.2765,.2765,.385]){
      const bounds=x<0?[-.439,-.331,-.222]:[.222,.331,.439];
      const left=Math.max(...bounds.filter(v=>v<x)),right=Math.min(...bounds.filter(v=>v>x));
      const edge=(w,h,t)=>[[-w,-t],[0,-h],[w,-t],[w,t],[0,h],[-w,t]];
      const bore=edge(.031,.054,.031),lip=edge(.045,.066,.038);
      let area=0;
      const facets=['opGlass','opSlate','opGlass','opPin','opChalk','spBoot'];
      for(const [i,f] of now.faces.entries()){
        const vs=f.indices.map(j=>now.vertices[j]);
        const pts=vs.map(unproject).map(([u,v,d])=>[u-x,v-.165,d]);
        if(!pts.every(([u,v,d])=>Math.abs(u)<.046&&Math.abs(v)<.067&&close(d,.0006)))continue;
        assert(!extra.has(i));
        extra.add(i);
        assert.equal(pts.length,4);
        const match=([u,v],[a,b])=>close(u,a)&&close(v,b);
        const indices=lip.map((p,j)=>pts.some(q=>match(q,p))?j:-1).filter(j=>j>=0);
        assert.equal(indices.length,2);
        const j=indices[0]===0&&indices[1]===5?5:indices[0],k=(j+1)%6;
        assert.equal(f.material,facets[j]);
        facets[j]=null;
        assert([lip[j],lip[k],bore[k],bore[j]].every(p=>pts.some(q=>match(q,p))));
        for(const [u,v] of pts){
          assert(x+u>left&&x+u<right&&v+.165>.092&&v+.165<.238);
          const mx=Math.min(x+u-left,right-x-u)*3.25*(high ? .184:.174);
          const my=(.073-Math.abs(v))*1.45*(high ? .206:.115);
          margin=Math.min(margin,mx,my);
        }
        for(let n=1;n<=2;n++){
          const [[a,b],[c,d],[e,f]]=[vs[0],vs[n],vs[n+1]];
          assert(side*((c-a)*(f-b)-(d-b)*(e-a))>1e-10);
          const [[u,v],[r,s],[t,z]]=[pts[0],pts[n],pts[n+1]];
          area+=Math.abs((r-u)*(z-v)-(s-v)*(t-u))/2;
          triangles++;
        }
      }
      assert(facets.every(v=>v===null));
      // Hexagon area is the central rectangle and both triangular caps.
      assert(close(area,2*.045*(.066+.038)-2*.031*(.054+.031)));
      washers++;
    }
  }
  sides.push({side,faces:triangles/2,triangles,washers,marginMm:+(margin*1000).toFixed(4)});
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
assert.equal(extra.size,96);
const count=m=>({faces:m.faces.length,vertices:m.vertices.length,
  triangles:m.faces.reduce((s,f)=>s+f.indices.length-2,0)});
const result={hashes,mesh:id,before:count(old),after:count(now),addedFaces:extra.size,
              addedVertices:added.size,sides};
if(action==='record')writeFileSync(file,JSON.stringify(result,null,2)+'\n');
assert.deepEqual(result,JSON.parse(readFileSync(file)));
console.log(result);
