// Isolate keyboard rounding at the first turn after resuming the Book walk.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';

const [root, destination] = process.argv.slice(2);
const source = name => path.resolve(root, name);
const asset = name => JSON.parse(fs.readFileSync(source(name),'utf8'));
const {SoloCamera} = await import(pathToFileURL(source('solo-camera.js')));
const {bookWalk} = await import(pathToFileURL(source('melbourne-book-walk.js')));
const map = asset('assets/maps/melbourne.json');
const sector = asset('assets/frontlines.json').melbourne;
const layout = {...map, blocks:[...map.blocks,...sector.cover],walkSurfaces:sector.walkSurfaces};
const [first,exchange]=bookWalk.stops;
const gate=exchange.via[1], next=exchange.via[2];
const radius=.55;
function test(x, hz, early, startOfTurn=gate) {
  const cam = new SoloCamera(layout,{x,z:gate.z,yaw:Math.atan2(exchange.via[0].x-first.x,exchange.via[0].z-first.z)});
  assert(Math.hypot(cam.x-startOfTurn.x,cam.z-startOfTurn.z)<=radius);
  for(let tick=0;tick<3*hz;tick++) {
    const target=early || cam.x>=gate.x-.20 ? next : gate;
    if(Math.hypot(cam.x-next.x,cam.z-next.z)<=radius) return {reached:true,tick};
    const a=Math.atan2(target.x-cam.x,target.z-cam.z)-cam.yaw;
    const heading=Math.round(Math.atan2(Math.sin(a),Math.cos(a))*180/Math.PI);
    const radians=heading*Math.PI/180;
    cam.setKey('KeyW',Math.cos(radians)>.41);
    cam.setKey('KeyS',Math.cos(radians)<-.41);
    cam.setKey('KeyD',Math.sin(radians)>.41);
    cam.setKey('KeyA',Math.sin(radians)<-.41);
    cam.step(1/hz);
  }
  return {reached:false,x:cam.x,z:cam.z};
}
const trials=[];
for(const hz of [30,60]){
  const starts=Array.from({length:55},(_,i)=>gate.x-(54-i)/100);
  const jams=starts.filter(x=>!test(x,hz,true).reached);
  const failures=starts.filter(x=>!test(x,hz,false).reached);
  // Proposed 15 cm shift to the east, keeping the next waypoint and labels.
  const proposed={...gate,x:gate.x+.15};
  const shifted=starts.map(x=>x+.15).filter(x=>!test(x,hz,true,proposed).reached);
  const sample=test(-14.045,hz,true);
  assert(!sample.reached && jams.length && !failures.length && !shifted.length);
  trials.push({hz,starts:starts.length,blocked:jams.length,min:Math.min(...jams),max:Math.max(...jams),sample,
               withSideStepBlocked:failures.length,proposedX:proposed.x,projectedBlocked:shifted.length});
}
console.log(trials);
fs.writeFileSync(destination,JSON.stringify({gate,next,trials},null,2)+'\n');
