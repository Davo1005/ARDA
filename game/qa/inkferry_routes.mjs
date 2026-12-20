// Run the signed guide in the real Explore camera without drawing a frame.
import {readFileSync,writeFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import {join} from 'node:path';
import assert from 'node:assert/strict';

const [publication,out,turnFile]=process.argv.slice(2);
const web=join(publication,'wwwroot');
const {ferryWalk}=await import(pathToFileURL(join(web,'stockholm-ferry-walk.js')));
const {SoloCamera}=await import(pathToFileURL(join(web,'solo-camera.js')));
const layout=JSON.parse(readFileSync(join(web,'assets/maps/stockholm.json')));
const sector=JSON.parse(readFileSync(join(web,'assets/frontlines.json'))).stockholm;
layout.blocks.push(...sector.cover);
layout.walkSurfaces.push(...sector.walkSurfaces);
const points=[ferryWalk.start,...ferryWalk.stops.flatMap(v=>[...(v.via||[]),v])];
const turn=JSON.parse(readFileSync(turnFile));
assert.deepEqual(turn.path[0],[points.at(-1).x,points.at(-1).z]);
const path=points.map(p=>[p.x,p.z]).concat(turn.path.slice(1));
assert.equal(path.length,17);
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
writeFileSync(out,JSON.stringify({path,runs,checkpoints:ferryWalk.stops.map(s=>s.name),progressKey:ferryWalk.progressKey}));
