// Run the signed guide in the real Explore camera without drawing a frame.
import {readFileSync,writeFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import {join} from 'node:path';
import assert from 'node:assert/strict';

const [publication,out]=process.argv.slice(2);
const web=join(publication,'wwwroot');
const {stationWalk}=await import(pathToFileURL(join(web,'yerevan-station-walk.js')));
const {SoloCamera}=await import(pathToFileURL(join(web,'solo-camera.js')));
const layout=JSON.parse(readFileSync(join(web,'assets/maps/yerevan.json')));
const sector=JSON.parse(readFileSync(join(web,'assets/frontlines.json'))).yerevan;
layout.blocks.push(...sector.cover);
layout.walkSurfaces.push(...sector.walkSurfaces);
const points=[stationWalk.start,...stationWalk.stops.flatMap(v=>[...(v.via||[]),v])];
const path=points.map(p=>[p.x,p.z]);
assert.equal(path.length,15);
const shelf=path.length-1;
path.push([-36.55,57.15],[-36.55,59.12],[-36.55,61.25],[-42.60,61.25],
    [-42.60,55.6],[-42.60,53.6],[-39.65,53.6],[-35.35,53.6],[-35.35,57.15],[-37.1,57.15]);
assert.deepEqual(path[shelf],path.at(-1));
const runs=[];
for(const reverse of [false,true])for(const crouch of [false,true]){
    const stops=reverse?[...path].reverse():path;
    const p=new SoloCamera(layout,{x:stops[0][0],z:stops[0][1]});
    p.setKey('KeyW',true);
    p.setKey('KeyC',crouch);
    const speed=crouch?3:6, frames=[];
    let length=0;
    for(let i=1;i<stops.length;i++){
        const [x,z]=stops[i];
        p.turn(Math.atan2(x-p.x,z-p.z)-p.yaw);
        let distance=Math.hypot(x-p.x,z-p.z);
        length+=distance;
        for(let left=distance;left>1e-8;left-=speed/60){
            const dt=Math.min(1/60,left/speed);
            const a=p.x,b=p.z;
            const actor=p.step(dt);
            assert.equal(actor.crouching,crouch);
            assert.equal(actor.y,0);
            assert(Math.hypot(p.x-a-Math.sin(p.yaw)*speed*dt,p.z-b-Math.cos(p.yaw)*speed*dt)<1e-7,
                'Blocked leg '+i+' to '+stops[i]);
            frames.push([i,p.x,p.y,p.z,p.yaw,dt]);
        }
        assert(Math.hypot(x-p.x,z-p.z)<1e-7);
    }
    runs.push({crouch,reverse,metres:+length.toFixed(5),ticks:frames.length,frames});
}
// A separate lateral offset test at the original platform. Hold a constant
// heading past the near shelter without auto-correcting toward the guide.
const platform=[];
for(const rate of [30,60])for(const crouch of [false,true])for(const reverse of [false,true]){
    for(const offsetMm of [-100,0,24,25,26,100]){
        const x=-2+offsetMm/1000, z=reverse?16:12;
        const p=new SoloCamera(layout,{x,z});
        p.setKey('KeyW',true);
        p.setKey('KeyC',crouch);
        p.turn((reverse?Math.PI:0)-p.yaw);
        const steps=4*rate/(crouch?3:6);
        for(let i=0;i<steps;i++)p.step(1/rate);
        const distance=Math.abs(p.z-z);
        assert(Math.abs(p.x-x)<1e-8);
        const clear=Math.abs(distance-4)<1e-8;
        assert.equal(clear,offsetMm<=25);
        platform.push({rate,crouch,reverse,offsetMm,clear,startZ:z,endX:p.x,endZ:p.z});
    }
}
writeFileSync(out,JSON.stringify({path,runs,platform,checkpoints:stationWalk.stops.map(s=>s.name),progressKey:stationWalk.progressKey}));
