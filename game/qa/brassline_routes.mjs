// Side-to-side tolerance near the cabinet. Exercise the real SoloCamera
// with a constant heading on a 4 m strip, independent of the walk guide.
import {readFileSync,writeFileSync,existsSync} from 'node:fs';
import {join,dirname} from 'node:path';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';

const [publication,output]=process.argv.slice(2);
const web=join(publication,'wwwroot');
const {SoloCamera}=await import(pathToFileURL(join(web,'solo-camera.js')));
const map=JSON.parse(readFileSync(join(web,'assets/maps/yerevan.json')));
const area=JSON.parse(readFileSync(join(web,'assets/frontlines.json'))).yerevan;
map.blocks.push(...area.cover);
map.walkSurfaces.push(...area.walkSurfaces);
const desk=map.blocks[92];
assert.deepEqual([desk.x,desk.z,desk.w,desk.d,desk.h],[-.4,14,2.25,.65,1.85]);

const centreMm=-2440;
const bands=[];
for(const rate of [30,60])for(const crouch of [false,true])for(const reverse of [false,true]){
    const anchors=[],spans=[];
    const z=reverse?16:12;
    const limit=desk.z+(reverse?1:-1)*(.45+desk.d/2);
    for(let mm=-465;mm<=466;mm++){
        const x=(centreMm+mm)/1000;
        const cam=new SoloCamera(map,{x,z,yaw:reverse?Math.PI:0});
        cam.setKey('KeyW',true);
        cam.setKey('KeyC',crouch);
        const frames=4*rate/(crouch?3:6);
        let contact=null;
        for(let frame=1;frame<=frames;frame++){
            const pose=cam.step(1/rate);
            assert.equal(pose.crouching,crouch);
            assert.equal(pose.y,0);
            assert(Math.abs(pose.x-x)<1e-9);
            if(contact===null&&Math.abs(pose.z-z)<4*frame/frames-1e-8)contact=frame;
        }
        const through=contact===null;
        assert.equal(through,mm<=465);
        assert(Math.abs(cam.z-(through?28-z:limit))<1e-7);
        if(spans.at(-1)?.through!==through)spans.push({from:mm,through});
        spans.at(-1).to=mm;
        if([-465,-100,0,100,440,464,465,466].includes(mm))anchors.push({mm,x,end:cam.z,contact});
    }
    bands.push({rate,crouch,reverse,spans,anchors});
}
writeFileSync(output,JSON.stringify({desk,centreMm,bands}));
const module=join(web,'assets/worlds/yerevan/platform-inlay.js');
if(existsSync(module)){
    const {platformInlay}=await import(pathToFileURL(module));
    const m=platformInlay(desk);
    assert(m.decoration&&m.id==='brassline-platform');
    const pavement=m.vertices.filter(p=>p[1]<.01);
    const feet=desk.x-desk.w/2-.45;
    const gap=list=>Math.round(1000*(feet-Math.max(...list.map(p=>p[0]))));
    const minX=Math.min(...pavement.map(p=>p[0])),maxX=Math.max(...pavement.map(p=>p[0]));
    const middle=pavement.filter(p=>Math.abs(p[2]-desk.z)<=desk.d/2+.45);
    assert.equal(Math.round(500*(minX+maxX)),centreMm);
    assert.equal(gap(pavement),125);
    assert.equal(gap(middle),225);
    writeFileSync(join(dirname(output),'inlay.json'),JSON.stringify({minX,maxX,
        vertices:pavement.length,minLateralMm:gap(pavement),middleVertexMm:gap(middle)}));
}
