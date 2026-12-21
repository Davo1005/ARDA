// Verify the stamp against the wheel, rivet and placard on both faces.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync,writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';

const [before,after,action]=process.argv.slice(2);
const world='gyumri',id='frontline-salvage';
const file=new URL('../verification/arda-worlds/quillmark/fit.json',import.meta.url);
const hashes={};
async function load(base,stage){
  const dir=pathToFileURL(resolve(base,'wwwroot/assets')+'/');
  const url=p=>new URL(p,dir);
  const read=p=>JSON.parse(readFileSync(url(p)));
  const {worldScene}=await import(url('worlds/gyumri/scene.js'));
  const {dressSector}=await import(url('frontline-art.js'));
  const plan=read('maps/gyumri.json'),extra=read('frontlines.json')[world];
  const scene=dressSector(worldScene,{...plan,world,blocks:plan.blocks.concat(extra.cover),
      walkSurfaces:[...plan.walkSurfaces??[],...extra.walkSurfaces]});
  hashes[stage]=createHash('sha256').update(readFileSync(url('worlds/gyumri/rekindle.js'))).digest('hex');
  const kit=scene.instances.filter(v=>v.mesh===id);
  assert.equal(kit.length,1);

  assert.deepEqual(kit[0].position,[-22,0,-23]);
  assert.deepEqual(kit[0].scale,[3.5,1.65,1.2]);
  assert.equal(kit[0].rotationY,Math.PI/2);
  const m=scene.meshes.find(t=>t.id===id);
  assert.equal(m.faces.length,1232);
  assert.equal(m.vertices.length,3098);
  return m;
}

const round=x=>Math.round(x*1e5)/1e5;
const stamp=f=>f.indices.every(i=>b.vertices[i][0]<-.35)&&['rkPatina','rkFeather','rkNick','rkEye','rkCut'].includes(f.material);
const points=(m,f)=>f.indices.map(i=>m.vertices[i]);
const rim=(p,k)=>[Math.min(...p.map(v=>v[k])),Math.max(...p.map(v=>v[k]))];
const edges=p=>p.map((a,i)=>[a,p[(i+1)%p.length]]);
function inside([u,v],shape){
  let hit=false;
  for(const [[x,y],[x2,y2]] of edges(shape)){
    if((y>v)!==(y2>v)&&u<(x2-x)*(v-y)/(y2-y)+x)hit=!hit;
  }
  return hit;
}
function distance([x,y],[[u,v],[a,b]]){
  const dx=a-u,dy=b-v;
  const t=Math.max(0,Math.min(1,((x-u)*dx+(y-v)*dy)/(dx*dx+dy*dy)));
  return Math.hypot(x-u-t*dx,y-v-t*dy);
}
function crossing([[a,b],[c,d]],[[e,f],[g,h]]){
  const left=(x,y)=>Math.sign((c-a)*(y-b)-(d-b)*(x-a));
  const right=(x,y)=>Math.sign((g-e)*(y-f)-(h-f)*(x-e));
  return left(e,f)*left(g,h)<0&&right(a,b)*right(c,d)<0;
}
function gap(p,q){
  if(p.some(a=>inside(a,q))||q.some(b=>inside(b,p)))return 0;
  const a=edges(p),b=edges(q);
  if(a.some(e=>b.some(f=>crossing(e,f))))return 0;
  return Math.min(...p.flatMap(v=>b.map(e=>distance(v,e))),...q.flatMap(v=>a.map(e=>distance(v,e))));
}
function clearance(m,sign){
  const side=m.faces.filter(f=>points(m,f).every(v=>sign*v[2]>.451));
  const shape=f=>points(m,f).map(([x,y])=>[3500*x,1650*y]);
  const print=side.filter(stamp).map(shape);
  assert.equal(print.length,15);
  const faces={wheel:[],rivet:[],placard:[]};
  for(const f of side.filter(f=>!stamp(f))){
    const pts=points(m,f);
    const [lo,hi]=rim(pts,0),top=rim(pts,1)[1];
    if(f.material==='flRubber'&&lo<-.42&&top<.32)faces.wheel.push(shape(f));
    if(f.material==='flAluminium'&&round(lo)===-.422&&round(hi)===-.402)faces.rivet.push(shape(f));
    if(f.material==='flAluminium'&&lo>-.34&&hi<-.23&&top>.47)faces.placard.push(shape(f));
  }
  const gaps={};
  for(const [name,polygons]of Object.entries(faces)){
    assert.equal(polygons.length,1,name);
    gaps[name]=round(Math.min(...print.map(p=>gap(p,polygons[0]))));
  }
  const panel=rim(print.flat(),0);
  gaps.panelEdge=round(panel[0]+.4925*3500);
  return gaps;
}
const a=await load(before,'before'),b=await load(after,'after');
assert.deepEqual(a.faces,b.faces);
const changed=new Set();
for(const f of b.faces){
  if(!stamp(f)){
    assert.deepEqual(points(a,f),points(b,f));
    continue;
  }
  for(const i of f.indices){
    const [x,y,z]=a.vertices[i],actual=b.vertices[i];
    assert.deepEqual(actual.map(round),[-.426+(x+.269)*.104/.163,.356+(y-.411)*.16/.235,z].map(round));
    assert.equal(z,actual[2]);
    changed.add(i);
  }
}
for(let i=0;i<a.vertices.length;i++)if(!changed.has(i))assert.deepEqual(a.vertices[i],b.vertices[i]);
const sides=[-1,1].map(sign=>{
  const previous=clearance(a,sign),current=clearance(b,sign);
  assert.equal(previous.placard,0);
  assert.ok(Object.values(current).every(value=>value>0));
  return {sign,previous,current};
});
const result={world,mesh:id,hashes,vertices:a.vertices.length,faces:a.faces.length,
  movedFaces:b.faces.filter(stamp).length,movedVertices:changed.size,units:'mm',sides};
if(action==='seal')writeFileSync(file,JSON.stringify(result,null,2)+'\n');
else if(action==='verify')assert.deepEqual(result,JSON.parse(readFileSync(file)));
console.log(result.movedFaces,result.movedVertices,sides);
