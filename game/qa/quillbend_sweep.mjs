// Exercise the guide across the whole entrance semicircle on a 5 cm lattice.
// The SoloCamera and landmarks come directly from the selected build.
import path from 'node:path';
import fs from 'node:fs';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';

async function measure(dir) {
  const source=name=>path.resolve(dir,name);
  const asset=name=>JSON.parse(fs.readFileSync(source(name),'utf8'));
  const {SoloCamera}=await import(pathToFileURL(source('solo-camera.js')));
  const {bookWalk}=await import(pathToFileURL(source('melbourne-book-walk.js')));
  const map=asset('assets/maps/melbourne.json');
  const sector=asset('assets/frontlines.json').melbourne;
  const arena={...map,blocks:[...map.blocks,...sector.cover],walkSurfaces:[...map.walkSurfaces,...sector.walkSurfaces]};
  const [door,turn,south,west]=bookWalk.stops[1].via;
  const yaw=Math.atan2(door.x-bookWalk.stops[0].x,door.z-bookWalk.stops[0].z);
  function walk(ox,oz,hz,hold) {
    const camera=new SoloCamera(arena,{x:turn.x+ox/100,z:turn.z+oz/100,yaw});
    let target=south;
    for(let i=0;i<hz*4;i++){
      if(Math.hypot(camera.x-target.x,camera.z-target.z)<=.55){
        if(target===west)return 'clear';
        target=west;
      }
      if(i%hold===0){
        const a=Math.atan2(target.x-camera.x,target.z-camera.z)-camera.yaw;
        const degrees=Math.round(Math.atan2(Math.sin(a),Math.cos(a))*180/Math.PI);
        const angle=degrees*Math.PI/180;
        camera.setKey('KeyW',Math.cos(angle)>.41);
        camera.setKey('KeyS',Math.cos(angle)<-.41);
        camera.setKey('KeyD',Math.sin(angle)>.41);
        camera.setKey('KeyA',Math.sin(angle)<-.41);
      }
      camera.step(1/hz);
      assert.equal(camera.y,0);
    }
    return target===west?'west':'south';
  }
  const trials=[];
  for(const hz of [30,60]){
    for(const hold of [1,hz/15,2*hz/15]){
      const counts={clear:0,south:0,west:0};
      for(let ox=-50;ox<=0;ox+=5)
        for(let oz=-50;oz<=50;oz+=5)
          if(ox**2+oz**2<55**2)counts[walk(ox,oz,hz,hold)]++;
      trials.push({hz,hold,...counts});
    }
  }
  return {turn:turn.x,trials};
}
const [oldRoot,newRoot,output]=process.argv.slice(2);
const result={before:await measure(oldRoot),after:await measure(newRoot)};
for(const row of result.after.trials)assert.deepEqual([row.clear,row.south,row.west],[197,0,0]);
for(const row of result.before.trials)assert.deepEqual([row.clear,row.south,row.west],[175,22,0]);
console.table([...result.before.trials,...result.after.trials]);
if(output)fs.writeFileSync(output,JSON.stringify(result,null,2)+'\n');
