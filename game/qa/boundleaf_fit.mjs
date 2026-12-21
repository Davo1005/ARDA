// Compare the Airwave geometry with the two repairs in isolation and together.
// Use the recorded, occupied-room poses. Test the same point on each torso as
// airwave_routes.mjs. The full scene and current room are in boundleaf_routes.py.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync,writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {gunzipSync} from 'node:zlib';
import {indexScene,sub} from './ParallaxArrivals/scene_segments.mjs';

const [oldDir,newDir,action]=process.argv.slice(2);
const root=new URL('../verification/arda-worlds/boundleaf/',import.meta.url);
const history=new URL('../airwave/routes/after.json.gz',root);
const {rack,art}=JSON.parse(gunzipSync(readFileSync(history)));
const path='wwwroot/assets/worlds/cinder-library/marbling.js';
const hashes={};
async function model(stage,dir){
  const file=pathToFileURL(resolve(dir,path));
  hashes[stage]=createHash('sha256').update(readFileSync(file)).digest('hex');
  return (await import(file)).buildMarbling();
}
const a=await model('before',oldDir),b=await model('after',newDir);
assert.equal(hashes.before,art.source);
assert.equal(a.id,b.id);
assert.deepEqual(b.vertices.slice(0,a.vertices.length),a.vertices);
assert.deepEqual(b.faces.slice(0,a.faces.length),a.faces);

const added=b.faces.slice(a.faces.length),vertices=b.vertices.slice(a.vertices.length);
const {x,z,w,d,h}=rack.block;
const inside=([u,y,v])=>Math.abs(u-x)<=w/2+1e-8&&Math.abs(v-z)<=d/2+1e-8&&y>=0&&y<=h;
assert(vertices.every(inside));
const cloth=[],wood=[],materials=new Set();
let triangles=0;
for(const f of added){
  const points=f.indices.map(i=>{
    assert(i>=a.vertices.length);
    return b.vertices[i];
  });
  const middle=points.every(([u])=>Math.abs(u-x)<.1);
  if(!middle)assert(points.every(([u])=>Math.abs(u-x)>1.32));
  (middle?cloth:wood).push(f);
  materials.add(f.material);
  for(let i=1;i<points.length-1;i++){
    const [a,b,c]=sub(points[i],points[0]),[d,e,f]=sub(points[i+1],points[0]);
    assert(Math.hypot(b*f-c*e,c*d-a*f,a*e-b*d)>1e-10);
    triangles++;
  }
}
const pos=p=>[p.x,p.torsoY,p.z];
function check(extra,expected){
  const mesh={...b,faces:a.faces.concat(extra)};
  const instance={mesh:b.id,rotationY:0,position:[0,0,0],scale:[1,1,1]};
  const {cast}=indexScene({meshes:[mesh],instances:[instance]});
  const closed={seam:0,edges:0};
  let open=0,stopped=0,clear=0;
  for(const [i,{observer:p,rival:q,recipient,side}] of rack.rays.entries()){
    const first=pos(p),last=pos(q),scale=1-.45/Math.hypot(p.x-q.x,p.z-q.z);
    const end=first.map((v,j)=>v+scale*(last[j]-v));
    const hit=cast(first,end).length>0;
    if(recipient){
      assert(!hit);
      open++;
    }else if(art.shot[i]){
      assert(hit);
      stopped++;
    }else if(hit){
      closed[side==='seam'?'seam':'edges']++;
      stopped++;
    }
  }
  for(const run of rack.runs)for(const frame of run.frames){
    assert.equal(cast(pos(run.eye),pos(frame.actor)).length,0);
    clear++;
  }
  assert.deepEqual([open,clear,closed.seam,closed.edges],[96,628,...expected]);
  assert.equal(stopped,48+closed.seam+closed.edges);
  return {faces:extra.length,open,clear,stopped,closed};
}
const report={hashes,mesh:b.id,addedFaces:added.length,addedVertices:vertices.length,
  triangles,materials:[...materials].sort(),block:rack.block,
  original:check([],[0,0]),linen:check(cloth,[8,0]),timber:check(wood,[0,64]),both:check(added,[8,64])};
const file=new URL('fit.json',root);
if(action==='record')writeFileSync(file,JSON.stringify(report,null,2)+'\n');
assert.deepEqual(report,JSON.parse(readFileSync(file)));
console.log(report);
