// Walk from the last ferry stop to the printing bench and the bridge in Explore.
import {readFileSync,writeFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import {join} from 'node:path';
import assert from 'node:assert/strict';

const [publication,out]=process.argv.slice(2);
const web=join(publication,'wwwroot');
const {ferryWalk}=await import(pathToFileURL(join(web,'stockholm-ferry-walk.js')));
const {SoloCamera}=await import(pathToFileURL(join(web,'solo-camera.js')));
const layout=JSON.parse(readFileSync(join(web,'assets/maps/stockholm.json')));
const sector=JSON.parse(readFileSync(join(web,'assets/frontlines.json'))).stockholm;
layout.blocks.push(...sector.cover);
layout.walkSurfaces.push(...sector.walkSurfaces);
const block=id=>layout.blocks.find(b=>b.id===id);
const middle=block("chart-west-middle-post"),chest=block("chart-paper-chest"),entry=block("chart-west-entrance-post");
const gap=(a,b)=>+(b.z-b.d/2-a.z-a.d/2).toFixed(3);
const narrow=gap(middle,chest),wide=gap(entry,middle);
assert(narrow<.9&&wide>.9);
const table=ferryWalk.stops.at(-1);
const path=[[table.x,table.z],[-6.8,-8.65],[-10.45,-8.65],[-10.45,-.52],[-6.91,-.52],[-6.28,-.52],[-6.28,2.86]];
const attempts=[];
for(const crouch of [false,true])for(const reverse of [false,true]){
    const z=(middle.z+middle.d/2+chest.z-chest.d/2)/2;
    const x=reverse?-10.45:table.x;
    const p=new SoloCamera(layout,{x,z});
    p.setKey("KeyW",true);
    p.setKey("KeyC",crouch);
    p.turn((reverse?1:-1)*Math.PI/2-p.yaw);
    for(let i=0;i<120;i++)p.step(1/60);
    assert(Math.abs(p.x-x)>.1&&Math.sign(p.x-middle.x)===Math.sign(x-middle.x));
    assert(Math.abs(p.z-z)<1e-7);
    attempts.push({crouch,reverse,x,z:+z.toFixed(3),stoppedAtX:+p.x.toFixed(4)});
}
const runs=[];
for(const reverse of [false,true])for(const crouch of [false,true]){
    const stops=reverse?[...path].reverse():path;
    const p=new SoloCamera(layout,{x:stops[0][0],z:stops[0][1]});
    p.setKey('KeyW',true);
    p.setKey('KeyC',crouch);
    const speed=crouch?3:6;
    let ticks=0;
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
            ticks++;
        }
        assert(Math.hypot(x-p.x,z-p.z)<1e-7);
    }
    runs.push({crouch,reverse,metres:+length.toFixed(5),ticks});
}
const result={narrow,wide,attempts,path,runs};
writeFileSync(out,JSON.stringify(result,null,2)+"\n");
console.log(result);
