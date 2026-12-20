import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';

// Reproduce the Explore postcard controller's 0.4 threshold on fixed simulation steps.
async function run(root, capture=false) {
  const {SoloCamera} = await import(pathToFileURL(path.resolve(root, 'solo-camera.js')));
  const json = name => JSON.parse(fs.readFileSync(path.resolve(root, name), 'utf8'));
  const world = 'cloudbell-conservatory';
  const map = json('assets/maps/'+world+'.json'), sector = json('assets/frontlines.json')[world];
  const layout = {...map, blocks: [...map.blocks, ...sector.cover], walkSurfaces: sector.walkSurfaces};
  function walk([x,z], goals, yaw, hz, faceGoal=false, trail=null) {
    const cam = new SoloCamera(layout,{x,z,yaw});
    trail?.push([x,z]);
    for (const [tx,tz] of goals) {
      let done=false;
      for (let tick=0; tick<5*hz; tick++) {
        const dx=tx-cam.x, dz=tz-cam.z, d=Math.hypot(dx,dz);
        if (d<.2) { done=true; break; }
        if (faceGoal) cam.turn(Math.atan2(dx,dz)-cam.yaw);
        const sin=Math.sin(cam.yaw), cos=Math.cos(cam.yaw);
        const f=(dx*sin+dz*cos)/d, r=(dx*cos-dz*sin)/d;
        cam.setKey('KeyW',f>.4); cam.setKey('KeyS',f<-.4);
        cam.setKey('KeyD',r>.4); cam.setKey('KeyA',r<-.4);
        cam.setKey('KeyC',d<1); cam.step(1/hz);
        if(trail)
          trail.push([cam.x,cam.z]);
      }
      if (!done) return {x:cam.x,z:cam.z};
    }
    return null;
  }
  const hall=[0,0], gate=[12,3], bend=[8,3];
  const trials = [], examples = [];
  for (const hz of [30,60]) {
    for (const [source,target] of [[gate,hall],[hall,gate],[[12.19,3.02],hall]]) {
      const blocks = [{},{}];
      for (let deg=0;deg<360;deg++) {
        const yaw=deg*Math.PI/180;
        for(const [index,goals] of [[target],[bend,target]].entries()) {
          const stop=walk(source,goals,yaw,hz);
          if(stop) blocks[index][deg]=stop;
        }
      }
      const straight = walk(source,[target],0,hz,true);
      const [direct,via] = blocks;
      assert.equal(straight,null);
      assert.deepEqual(via,{});
      if(capture){
        const heading=Number(Object.keys(direct)[0] ?? 0);
        const yaw=heading*Math.PI/180;
        const single=[],turn=[];
        const hit=walk(source,[target],yaw,hz,false,single);
        assert.deepEqual(hit,direct[heading]??null);
        assert.equal(walk(source,[bend,target],yaw,hz,false,turn),null);
        examples.push({heading,single,turn});
      }
      trials.push({hz,source,target,bend,facingGoalPassed:true,headings:360,
        blockedDirect:Object.keys(direct).length, blockedVia:Object.keys(via).length,
        startsBlockedDegrees:Object.keys(direct).map(Number), example:Object.entries(direct)[0] ?? null});
    }
  }
  return {trials,examples,blocks:layout.blocks.filter(b=>b.x>8 && b.x<13 && b.z<4)};
}
const [before,after,out,graphic] = process.argv.slice(2);
const result=await run(before,Boolean(graphic));
assert.deepEqual(result,await run(after,Boolean(graphic)));
const {trials}=result;
if(graphic){
  const template=fs.readFileSync(new URL('./fernspring_route.html',import.meta.url),'utf8');
  fs.writeFileSync(graphic,template.replace('/*TRACES*/',JSON.stringify(result)));
}
console.log(trials.map(t=>[t.hz,t.source,t.target,t.blockedDirect,t.blockedVia,t.example]));
fs.writeFileSync(out,JSON.stringify(trials,null,2)+'\n');
