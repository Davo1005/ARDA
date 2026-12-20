// Inspect published geometry without changing the loaded assets.
import {readFileSync, writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
const [pub,out]=process.argv.slice(2);
const assets=join(pub,'wwwroot/assets');
const {worldScene}=await import(pathToFileURL(join(assets,'worlds/tokyo/scene.js')));
const map=JSON.parse(readFileSync(join(assets,'maps/tokyo.json')));
const yard=worldScene.meshes.find(m=>m.id==='tokyo-umbrella-yard');
const gate=map.doors.find(d=>d.id==='umbrella-yard-fish-gate');
assert.equal(gate.width,2.04);
const hash=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
const seams=[];
const timber=new Set(yard.faces.filter(f=>f.material==='kasaTimber').flatMap(f=>f.indices));
for(const [i,[x,y,z]] of yard.vertices.entries()){
  if(timber.has(i)&&x>45.3584&&x<45.3601&&(Math.abs(y)<1e-8||Math.abs(y-2.72)<1e-8)&&
     (Math.abs(z+12.38)<1e-8||Math.abs(z+12.462)<1e-8))seams.push([i,x,y,z]);
}
assert(seams.length>0);
const set=new Set(seams.map(s=>s[0]));
// Building the shorter beam can change the last double on the other end.
// Retain exact bounds above and compare every other vertex within a nanometre.
const removedX=yard.vertices.map(([x,y,z],i)=>[set.has(i)?null:Math.round(x*1e9),y,z]);
const matchingFaces=yard.faces.filter(f=>f.indices.some(i=>set.has(i)));
assert(matchingFaces.every(f=>f.material==='kasaTimber'));
const boxes=[];
for(const sign of [-1,1]){
 const z=gate.z+sign*(gate.width/2+.041);
 for(const [mat,top] of [['kasaTimber',2.72],['kasaBase',.19],['kasaCut',2.4475]]){
   const verts=yard.faces.filter(f=>f.material===mat)
      .flatMap(f=>f.indices.map(i=>yard.vertices[i]))
      .filter(v=>Math.abs(v[0]-gate.x)<.115 && Math.abs(v[1]-top)<1e-8&&Math.abs(v[2]-z)<.071);
   assert(verts.length);
   const ranges=[0,2].map(axis=>[Math.min(...verts.map(v=>v[axis])),Math.max(...verts.map(v=>v[axis]))]);
   boxes.push({sign,mat,x:ranges[0],z:ranges[1]});
 }
}
const posts=boxes.filter(b=>b.mat==='kasaTimber');
assert(Math.abs(posts[1].z[0]-posts[0].z[1]-gate.width)<1e-9);
const {SoloCamera}=await import(pathToFileURL(join(assets,'../solo-camera.js')));
const sector=JSON.parse(readFileSync(join(assets,'frontlines.json'))).tokyo;
const world={...map,blocks:[...map.blocks,...sector.cover],walkSurfaces:[...(map.walkSurfaces??[]),...sector.walkSurfaces]};
const passage=[];
for(const hz of [30,60])for(const side of [-1,1])for(const [key,speed] of [['walk',6],['KeyC',3],['ShiftLeft',8.4]]){
  const spans=[];
  const steps=Math.ceil(1.5*hz/speed);
  for(let mm=-571;mm<=571;mm++){
    const z=(Math.round(1000*gate.z)+mm)/1000;
    const start=gate.x-.75*side;
    const cam=new SoloCamera(world,{x:start,z,yaw:side*Math.PI/2});
    cam.setKey('KeyW',true);
    if(key!=='walk')cam.setKey(key,true);
    let row;
    for(let i=0;i<steps;i++)row=cam.step(1/hz);
    assert.equal(row.crouching,key==='KeyC');
    assert.equal(row.sprinting,key==='ShiftLeft');
    assert(Math.abs(row.z-z)<1e-8&&row.y===0);
    const passed=Math.abs(row.x-start)>.75;
    const stop=passed?start+side*speed*steps/hz:gate.x-.54*side;
    assert(Math.abs(row.x-stop)<1e-8);
    if(passed!==spans.at(-1)?.passed)spans.push({from:mm,passed,endX:row.x});
    spans.at(-1).to=mm;
  }
  passage.push({hz,side,key,steps,spans});
}
console.log('First crossing band',passage[0]);
const added='tokyo-fish-gate-print';
const art=worldScene.meshes.find(m=>m.id===added);
const print=art?{faces:art.faces.length,triangles:art.faces.reduce((n,f)=>n+f.indices.length-2,0),
 colors:Object.fromEntries([...new Set(art.faces.map(f=>f.material))].map(k=>[k,worldScene.materials[k].color])),
 count:worldScene.instances.filter(m=>m.mesh===added).length,sha256:hash(art)}:null;
if(print)assert(print.count===1&&Object.values(print.colors).every(c=>/^#[0-9a-f]{6}$/i.test(c)));
const result={gate,blocks:hash(map.blocks),block99:map.blocks[99],boxes,seams,passage,print,faces:yard.faces.length,
  vertexCount:yard.vertices.length,original:hash(yard),unchanged:hash({...yard,vertices:removedX}),
  instances:hash(worldScene.instances.filter(m=>m.mesh!==added)),
  other:hash(worldScene.meshes.filter(m=>m!==yard&&m.id!==added))};
console.log('South and north posts',JSON.stringify(posts),seams.length,'candidate vertices');
writeFileSync(out,JSON.stringify(result));
