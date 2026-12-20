// Fixed-step, direct keyboard test of the deployed guide and camera. No rerouting.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {pathToFileURL} from 'node:url';

const [root,dest,phase]=process.argv.slice(2);
assert(['before','after'].includes(phase));
const source=file=>path.resolve(root,file);
const load=name=>import(pathToFileURL(source(name)));
const asset=name=>JSON.parse(fs.readFileSync(source(name),'utf8'));
const hash=name=>createHash('sha256').update(fs.readFileSync(source(name))).digest('hex');
const {bookWalk}=await load('melbourne-book-walk.js');
const {SoloCamera}=await load('solo-camera.js');
const {connectCityWalk}=await load('city-walk-guide.js');
const map=asset('assets/maps/melbourne.json');
const sector=asset('assets/frontlines.json').melbourne;
const layout={...map,world:'melbourne',blocks:[...map.blocks,...sector.cover],
              walkSurfaces:[...(map.walkSurfaces??[]),...sector.walkSurfaces]};
const rail=map.blocks[36],exchange=bookWalk.stops[1];
const [kitchen,gate,next]=exchange.via;
const limit=rail.x+rail.w/2+.45;
assert.equal(rail.id,'binder-deck-end');
assert.equal(gate.x,phase==='after'?-13.40:-13.55);
assert.equal(gate.z,20.2);
assert.equal(next.x,-13.55);
assert.equal(next.z,14.85);
const round=x=>+x.toFixed(7);

// Mock DOM fields only. The deployed walk code advances each via, rounds its
// arrow and restores the yaw of a saved Bookbinder's workroom checkpoint.
function widget(){
  return {style:{},addEventListener(){},setAttribute(k,v){this[k]=v},getAttribute(k){return this[k]}};
}
function test(start,hz,trace=false,pace='walk',dz=0) {
  let camera;
  const arrow=widget(),clue=widget(),stop=widget();
  globalThis.sessionStorage={
    getItem:key=>key===bookWalk.progressKey?'1':null,
    setItem(){throw Error('Unexpected checkpoint');}
  };
  const guide=connectCityWalk({button:widget(),panel:widget(),stop,clue,bearing:widget(),
    arrow,distance:widget(),restart:widget(),cameraPose:()=>camera,focusView(){},onOpen(){}});
  guide.ready(layout,{},pose=>{camera=new SoloCamera(layout,pose)});
  assert(guide.startFromJournal());
  assert.equal(camera.yaw,Math.PI);
  guide.update({...kitchen,y:0,yaw:camera.yaw},true);
  camera=new SoloCamera(layout,{x:start,z:gate.z+dz,yaw:camera.yaw});
  if(pace==='crouch')camera.setKey('KeyC',true);
  if(pace==='run')camera.setKey('ShiftLeft',true);
  const frames=[];
  let turn=null;
  let margin=Infinity;
  for(let tick=0;tick<=3*hz;tick++){
    guide.update(camera,true);
    const {x,y,z,yaw}=camera;
    const heading=parseFloat(arrow.style.transform.slice(7));
    const reached=Math.hypot(next.x-x,next.z-z)<=.55;
    const leg=reached?'west':clue.textContent===gate.clue?'south':'east';
    if(turn===null && leg==='south')turn={tick,x:round(x)};
    if(z<=rail.z+rail.d/2+.45+1e-9&&z>=rail.z-rail.d/2-.45)margin=Math.min(margin,x-limit);
    if(trace)frames.push({tick,x:round(x),y,z:round(z),yaw,heading,leg,clue:clue.textContent});
    assert.equal(y,0);
    if(reached||tick===3*hz)return {
      hz,start:round(start),turn,tick,reached,x:round(x),z:round(z),
      minimumClearance:margin===Infinity?null:round(margin),...(trace?{frames}:{})};
    const angle=heading*Math.PI/180;
    camera.setKey('KeyW',Math.cos(angle)>.41);
    camera.setKey('KeyS',Math.cos(angle)<-.41);
    camera.setKey('KeyD',Math.sin(angle)>.41);
    camera.setKey('KeyA',Math.sin(angle)<-.41);
    camera.step(1/hz);
  }
}

const samples=[],trials=[];
for(const hz of [30,60]){
  const sample=test(-14.045,hz,true);
  samples.push(sample);
  const grid=end=>Array.from({length:55},(_,i)=>test(end-(54-i)/100,hz));
  const released=grid(gate.x),original=grid(-13.55);
  const blocked=rows=>rows.filter(row=>!row.reached).length;
  assert.equal(blocked(released),phase==='after'?0:10);
  assert.equal(blocked(original),phase==='after'?0:10);
  assert.equal(sample.reached,phase==='after');
  const summary={hz,originalBlocked:blocked(original),releasedBlocked:blocked(released),
    earliestTurn:Math.min(...released.map(q=>q.turn.x)),limit:round(limit),
    marginAtEarliestTurn:round(Math.min(...released.map(q=>q.turn.x))-limit)};
  console.log(summary);
  trials.push({...summary,released,...(phase==='after'?{original}:{})});
}
const files=['melbourne-book-walk.js','solo-camera.js','city-walk-guide.js','assets/maps/melbourne.json','assets/frontlines.json'];
const urls=Object.fromEntries(files.map(s=>[s,hash(s)]));
fs.mkdirSync(dest,{recursive:true});
fs.writeFileSync(path.join(dest,'turn.json'),JSON.stringify({urls,rail,gate,next,samples,trials})+'\n');

// Additional stress test. Keep the same world-coordinate starts on both builds
// and vary the approach along the kitchen opening, pace and frame interval.
const matrix=[];
for(const hz of [24,30,60,90,120])
for(const pace of ['walk','run','crouch'])
for(const dz of [-.4,-.2,0,.2,.4]){
  const rows=Array.from({length:55},(_,i)=>test(-13.55-(54-i)/100,hz,false,pace,dz));
  const blocked=rows.filter(row=>!row.reached).map(r=>r.start);
  matrix.push({hz,pace,dz,starts:rows.length,blocked,
    earliest:Math.min(...rows.map(row=>row.turn.x)),latestTick:Math.max(...rows.map(row=>row.tick))});
}
const errors=matrix.reduce((sum,r)=>sum+r.blocked.length,0);
console.log('Blocked on pace and entry sweep:',errors);
fs.writeFileSync(path.join(dest,'pace.json'),JSON.stringify(matrix)+'\n');
if(phase==='after')assert.equal(errors,0);

// A floor-to-floor torso shot cannot touch a polygon wholly outside
// the vertical range of the six stance/model torso heights.
if(phase==='after'){
  const {worldScene}=await load('assets/worlds/melbourne/scene.js');
  const quill=worldScene.meshes.find(m=>m.id==='ink-quill');
  assert(quill.decoration);
  assert.deepEqual(worldScene.instances.filter(i=>i.mesh===quill.id),
    [{mesh:quill.id,position:[0,0,0],rotationY:0,scale:[1,1,1]}]);
  const groups={pavement:[],beam:[]};
  for(const face of quill.faces){
    const y=face.indices.map(i=>quill.vertices[i][1]);
    assert(Math.max(...y)<0 || Math.min(...y)>1.33);
    groups[y[0]<0?'pavement':'beam'].push(y);
  }
  const measurements=Object.fromEntries(Object.entries(groups).map(([name,group])=>
    [name,{faces:group.length,minY:round(Math.min(...group.flat())),maxY:round(Math.max(...group.flat()))}]));
  fs.writeFileSync(path.join(dest,'paint.json'),JSON.stringify(measurements,null,2)+'\n');
}
