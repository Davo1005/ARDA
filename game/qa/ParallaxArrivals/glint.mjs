// From the checkout root: node game/qa/ParallaxArrivals/glint.mjs PUBLICATION poses.json glint-sight.json glint-rays.json
// Reconstruct rays from geometry. The browser evidence is used for assertions only.
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {projectionIndex} from "./rivetline_segments.mjs";
import {indexScene} from "./scene_segments.mjs";
import {gunzipSync} from "node:zlib";
import {readFileSync,writeFileSync} from "node:fs";
import {pathToFileURL} from "node:url";

const root=pathToFileURL(process.argv[2]+"/wwwroot/assets/");
const json=async file=>(await import(new URL(file,root),{with:{type:"json"}})).default;
const {dressSector}=await import(new URL("frontline-art.js",root));
const {worldScene}=await import(new URL("worlds/opal-viaduct/scene.js",root));
const world="opal-viaduct", map=await json("maps/opal-viaduct.json"), line=(await json("frontlines.json"))[world];
const scene=dressSector(worldScene,{...map,world,blocks:[...map.blocks,...line.cover],
  walkSurfaces:[...(map.walkSurfaces??[]),...line.walkSurfaces]});

const {cast,count:worldTriangles}=indexScene(scene);
const {surveyLights}=await import(new URL("worlds/opal-viaduct/rivetline.js",root));
const lights=projectionIndex(surveyLights);
const browser=JSON.parse(readFileSync(process.argv[4]));
const {poses,revision,labels,controls}=JSON.parse(readFileSync(process.argv[3]));
const {getAvatarModel}=await import(new URL("../avatar-model.js",root));
const {equipAvatar,skinForPlayerDevice}=await import(new URL("../loadout-model.js",root));

const {floorMaterialLookup,MechanicRenderer}=await import(new URL("../world-renderer.js",root));
const heightAt=floorMaterialLookup(scene,line.walkSurfaces).heightAt;
const {eyeHeight}=await import(new URL("../movement-stance.js",root));
const close=n=>+n.toFixed(6);
const zNear=.06,width=640,height=360,focal=450;

const reference="game/verification/arda-worlds/rivetline/";
const hash=value=>createHash("sha256").update(value).digest("hex");
assert.equal(browser.revision,revision);
assert.equal(browser.posesSha256,hash(readFileSync(process.argv[3])));
for(const [asset,sha] of Object.entries(browser.sources)){
  assert.equal(hash(readFileSync(new URL("../"+asset,root))),sha);
}
const files={"poses.json":browser.posesSha256,"glint-sight.json":hash(readFileSync(process.argv[4]))};
function receipt(filename){
  const bytes=readFileSync(reference+filename);
  files[filename]=hash(bytes);
  const result=JSON.parse(filename.endsWith(".gz")?gunzipSync(bytes):bytes);
  if(result.mapRevision)assert.equal(result.mapRevision,revision);
  return result;
}
const prism=receipt("../prismline/motion/prismline-sight.json");
const blocked=[...prism.canvas["canvas640/active"].all.missedWebGLAfter,...prism.prior.all.missedWebGLAfter];
assert.equal(blocked.length,11);
assert.deepEqual(controls,["c6-a7-ab/c6/389","c3-a6-ab/a6/235"]);
assert.deepEqual(Object.keys(poses).sort(),[...blocked,...controls].sort());
const edges=receipt("native/after-opal-edges.json.gz");
const races=receipt("native/after-opal-contact.json.gz");
const story=receipt("native/after-opal-story.json");
const walks=receipt("motion/poses.json.gz");
const boxes=[...map.blocks,...line.cover].map(b=>[
  [b.x-b.w/2,b.x+b.w/2],[0,b.h],[b.z-b.d/2,b.z+b.d/2]]);
const dist=(p,q)=>Math.hypot(...p.map((a,i)=>q[i]-a));
const torso=p=>[p.x,p.torsoY??(p.y+1.25-(p.crouching ? .38 : 0)),p.z];
const xyz=hit=>hit.slice(5,8).map(close);

// Clip the independent torso-to-torso segment at the near side of the
// 45 cm target cylinder, as for centred aim in the native contact test.
function clips(p,q,limit=1){
  const result=[];
  for(const [block,box] of boxes.entries()){
    let enter=0,leave=limit;
    for(let i=0;i<3;i++){
      const d=q[i]-p[i],[lo,hi]=box[i];
      if(!d){if(p[i]<lo||p[i]>hi)leave=-1;continue;}
      const u=(lo-p[i])/d,v=(hi-p[i])/d;
      enter=Math.max(enter,Math.min(u,v));leave=Math.min(leave,Math.max(u,v));
    }
    if(leave>=enter){
      const point=p.map((v,i)=>v+(q[i]-v)*enter);
      const insideEdgeMm=close(1000*Math.min(point[0]-box[0][0],box[0][1]-point[0]));
      result.push({block,point:point.map(close),range:close(dist(p,point)),insideEdgeMm});
    }
  }
  return result.sort((a,b)=>a.range-b.range);
}

function native(key,pose){
  const [prefix,face,posture]=key.split("/"),{tick,pulse}=labels[key];
  const {camera}=pose;
  let p,q,contact,room,source;
  if(prefix==="south"){
    const route=walks.routes.find(r=>r.site===prefix&&r.face===face&&r.posture===posture&&r.returning);
    const row=route.samples.find(r=>r.tick===tick);
    assert(row.measure&&row.pulse===pulse);
    assert.equal(row.camera.modelId,"wayfinder");
    assert.equal(row.actor.modelId,"wayfinder");
    p=row.camera;q=row.actor;
    source="walk";
  }else{
    const [c,a,mark]=prefix.split("-");
    const list=key.includes("/aim/")?races:edges;
    const row=list.assignments.find(trial=>trial.samples[0].cyan.id===c&&trial.samples[0].amber.id===a&&
      (trial.cyanMark+trial.amberMark).toLowerCase()===mark).samples[tick];
    const cyan=camera.id===c;
    p=cyan?row.cyan:row.amber;
    q=cyan?row.amber:row.cyan;
    const aim=cyan?row.cyanToAmber:row.amberToCyan;
    contact=aim.pulseHit;
    assert(aim.pulseReaches===pulse&&aim.torsoSight===pulse&&aim.aimYaw===camera.yaw);
    source=list===edges?"edges":"races";
    const trial=edges.shots.find(r=>r.tick===tick&&r.name===(c+"/"+a+" "+mark).toUpperCase())??
      story.shots.find(r=>r.tick===tick&&r.c===Number(c.slice(1))&&r.a===Number(a.slice(1))&&
        r.cyanMark===mark[0].toUpperCase());
    if(trial){
      room={};
      for(const phase of ["duel","occupied"]){
        assert.equal(trial[phase].acceptedShots,2);
        room[phase]=trial[phase][cyan?"cyanRecipient":"amberRecipient"];
        assert.equal(room[phase],pulse?q.id:null);
      }
    }
  }
  assert.equal(pulse,controls.includes(key));
  assert.equal(q.id,pose.target);
  for(const k of ["x","y","z","crouching","id"])assert.equal(camera[k],p[k]);
  const start=torso(p),goal=torso(q);
  const distance=Math.hypot(q.x-p.x,q.z-p.z);
  const stops=clips(start,goal,1-.45/distance);
  assert.equal(stops.length===0,pulse);
  if(contact){
    assert(contact.faces.some(f=>f.index===stops[0].block));
    assert(dist(stops[0].point,[contact.x,contact.y,contact.z])<1e-6);
  }
  const opaque=cast(start,goal)[0];
  assert.equal(Boolean(opaque),!pulse);
  return {tick,source,pulse,start:start.map(close),goal:goal.map(close),room,
    stop:stops[0]??null,torsoMesh:opaque?[opaque[0],opaque[1],opaque[2],...xyz(opaque)]:null};
}
// Capture the real joint transforms, triangle buffers and draw ranges with
// no rasterizer attached. A second triangle tree supplies exact body rays.
function actorTree(pose,remote){
  const model={id:"rig",vertices:[],faces:[]};
  // Label each triangle from the same published mesh, leaving the weapon
  // pose and both hands untouched even for the body-only control.
  const base=getAvatarModel(remote.modelId,remote.team);
  const rig=equipAvatar(base,remote.activeSlot,skinForPlayerDevice(remote));
  const materials=[];
  for(const part of rig.parts)for(const f of part.mesh.faces){
    const kind=!f.material.startsWith("equipment-")?"body":part.id==="handR"?"prop":"vest";
    for(let i=2;i<f.indices.length;i++){
      for(const index of [f.indices[0],f.indices[i-1],f.indices[i]]){
        materials.push({part:part.id,kind,material:f.material,point:part.mesh.vertices[index]});
      }
    }
  }
  let stride,m,data;
  const noop=()=>{};
  const gl={
    bufferData(_,v){data=v;},
    vertexAttribPointer(_a,_b,_c,_d,bytes){stride=bytes/4;},
    uniformMatrix4fv(_a,_b,value){m=value;},
    uniform1i:noop,uniform1f:noop,enableVertexAttribArray:noop,disableVertexAttribArray:noop,
    vertexAttrib2f:noop,createBuffer:noop,bindBuffer:noop,
    drawArrays(_,first,count){
      for(let n=first;n<first+count;n++){
        const j=n*stride,i=model.vertices.length;
        model.vertices.push([0,1,2].map(k=>m[k]*data[j]+m[k+4]*data[j+1]+m[k+8]*data[j+2]+m[k+12]));
        if(!materials[n].point.every((v,k)=>Math.fround(v)===data[j+k]))throw Error("Rig order changed");
        if(i%3===2)model.faces.push({indices:[i-2,i-1,i],material:materials[n]});
      }
    }
  };
  MechanicRenderer.prototype.draw.call({gl,buffers:new Map()},pose.camera,[remote],pose.timeMs,heightAt);
  const instance={mesh:model.id,position:[0,0,0],scale:[1,1,1],rotationY:0};
  return {remote,points:model.vertices,...indexScene({meshes:[model],instances:[instance]})};
}


const samples={
  centre:[[.5,.5]],
  canvas:[[1/6,.5],[.5,.5],[5/6,.5]],
  webgl:[[.625,.125],[.125,.375],[.875,.625],[.375,.875]]
};
const focus={left:275,top:135,right:365,bottom:225};
assert.deepEqual(samples.webgl.map(pair=>[...pair,1]),browser.calibration.points);
assert.deepEqual(browser.resolution,[width,height]);
function inspect(pose,shot,measured){
  const p=pose.camera,c=Math.cos(p.yaw),s=Math.sin(p.yaw),eye=eyeHeight(p);
  const target=actorTree(pose,pose.actors.find(actor=>actor.id===pose.target));
  const others=pose.actors.filter(actor=>actor.id!==pose.target).map(a=>actorTree(pose,a));
  const at=(u,v,d)=>[p.x+d*(s+c*(u-320)/focal),eye+d*(180-v)/focal,p.z+d*(c-s*(u-320)/focal)];
  let left=width,top=height,right=0,bottom=0,far=0;
  for(const [x,y,z] of target.points){
    const d=s*(x-p.x)+c*(z-p.z),u=320+focal*(c*(x-p.x)-s*(z-p.z))/d,v=180-focal*(y-eye)/d;
    assert(d>zNear&&d<200);far=Math.max(far,d);
    left=Math.min(left,u);right=Math.max(right,u);top=Math.min(top,v);bottom=Math.max(bottom,v);
  }
  const bounds=[Math.max(0,Math.floor(left)),Math.max(0,Math.floor(top)),
    Math.min(width,Math.ceil(right)),Math.min(height,Math.ceil(bottom))];
  function ray(x,y){
    const origin=at(x,y,zNear),end=at(x,y,far+.01);
    const faces=target.cast(origin,end);
    if(!faces.length)return;
    let [wall]=cast(origin,end);
    for(const peer of others){
      const other=peer.cast(origin,end)[0];
      if(other&&(!wall||other[3]<wall[3]))wall=other;
    }
    return {faces,wall};
  }
  // The screen-centre pattern is horizontal. Its side rays only run in the focus square.
  // The observed WebGL alpha values encode coverage after the 4x multisample resolve.
  const parts=["full","body","gear"];
  const alpha=Object.fromEntries(parts.map(part=>[part,new Map()]));
  const canvas=Object.fromEntries(parts.map(part=>[part,[0,0,0]]));
  const group=()=>({projected:0,obscured:{},body:0,prop:0,vest:0,bodyWithoutGear:0,visible:[]});
  const stats={centre:group(),canvas:group(),webgl:group()};
  function record(summary,hit,x,y){
    if(!hit)return;
    const {faces,wall}=hit,actor=faces[0];
    summary.projected++;
    if(wall&&wall[3]<=actor[3]){
      summary.obscured[wall[0]]=(summary.obscured[wall[0]]??0)+1;
      return;
    }
    const inFront=h=>!wall||wall[3]>h[3];
    const body=faces.some(h=>h[2].kind!=="prop"&&inFront(h));
    const gear=faces.some(h=>h[2].kind==="prop"&&inFront(h));
    if(faces.some(h=>h[2].kind==="body"&&inFront(h)))summary.bodyWithoutGear++;
    for(const part of parts){
      if((part==="body"&&!body)||(part==="gear"&&!gear))continue;
      const i=Math.floor(y)*width+Math.floor(x);
      if(summary===stats.webgl)alpha[part].set(i,(alpha[part].get(i)??0)+1);
      if(summary===stats.canvas)canvas[part][Math.floor((x%1)*3)]++;
    }
    const {part,material,kind}=actor[2];
    summary[kind]++;
    if(shot.pulse){
      summary.visible.push([x,y]);
      return;
    }
    // Measure horizontal clearance at the two Z limits of the hit box.
    // This is a camera-to-equipment ray, distinct from the server pulse.
    const point=actor.slice(5),block=shot.stop.block;
    const [[west,east],,zs]=boxes[block];
    const xs=zs.map(z=>p.x+(point[0]-p.x)*(z-p.z)/(point[2]-p.z));
    const gap=close(1000*Math.max(Math.min(...xs)-east,west-Math.max(...xs)));
    const along=clips([p.x,eye,p.z],point)[0]?.block??null;
    assert.equal(gap<0,along===block);
    const origin=at(x,y,zNear);
    assert.equal(cast(origin,point).length,0);
    const projected=[...new Set(lights.cast(origin,point).map(([,f])=>surveyLights[f].rivet))];
    summary.visible.push([x,y,part,material,actor[1],...xyz(actor),along,gap,projected]);
  }
  for(let y=bounds[1];y<bounds[3];y++)for(let x=bounds[0];x<bounds[2];x++){
    const centre=ray(x+.5,y+.5);
    record(stats.centre,centre,x+.5,y+.5);
    record(stats.canvas,centre,x+.5,y+.5);
    if(x>=focus.left&&x<focus.right&&y>=focus.top&&y<focus.bottom){
      for(const dx of [1/6,5/6])record(stats.canvas,ray(x+dx,y+.5),x+dx,y+.5);
    }
    for(const [dx,dy] of samples.webgl)record(stats.webgl,ray(x+dx,y+dy),x+dx,y+dy);
  }
  for(const summary of Object.values(stats)){
    const points=new Set(summary.visible.map(([x,y])=>Math.floor(y)*width+Math.floor(x)));
    summary.pixels=points.size;
    if(shot.pulse)delete summary.visible;
  }
  for(const part of parts){
    const pixels=[...alpha[part]].map(([i,count])=>[i%width,Math.floor(i/width),Math.round(255*count/4)]);
    assert.deepEqual(pixels,measured.webgl[part].alpha,part+" mask: "+shot.tick);
    assert.deepEqual(canvas[part],measured.canvas[part].rays,part+" focus: "+shot.tick);
  }
  stats.canvas.samples=canvas.full;
  return {bounds,triangles:target.count,otherActors:others.length,...stats};
}
const rows={};
for(const [key,pose] of Object.entries(poses)){
  const shot=native(key,pose);
  const row=inspect(pose,shot,browser.rows[key]);
  if(shot.pulse){
    assert(row.webgl.body>0&&row.canvas.body>0);
  }else{
    assert.equal(row.centre.pixels+row.canvas.pixels,0);
    assert.equal(row.webgl.body+row.webgl.vest+row.webgl.bodyWithoutGear,0);
    assert(row.webgl.prop>0);
  }
  rows[key]={shot,...row};
}
const misses=blocked.map(key=>rows[key]);
const exposed=misses.flatMap(row=>row.webgl.visible);
const summary={
  blocked:blocked.length,positive:controls.length,
  blockedWebglPixels:misses.reduce((sum,r)=>sum+r.webgl.pixels,0),
  blockedWebglBodyRays:misses.reduce((sum,r)=>sum+r.webgl.bodyWithoutGear,0),
  blockedWebglPropRays:exposed.length,throughBox:exposed.filter(row=>row[8]!==null).length,
  throughLight:exposed.filter(row=>row[10].length).length,
  throughOpaque:0,roomTrials:misses.filter(r=>r.shot.room).length,
  matchedWebglMasks:3*Object.keys(rows).length,matchedCanvasCounts:3*Object.keys(rows).length
};
const schema={
  native:"Archive pulse from native contact or walking ledger. Independent torso clip stops at the near radius of the target. Room recipients only where both real shots were recorded.",
  camera:"Opposing actor in the supplied render pose. Each ray traverses all opaque scene and avatar triangles from near plane to actor. Survey lights are translucent and tested separately.",
  counts:"Projected counts all rays meeting the actor. Obscured groups nearest opaque blockers. Body, prop and vest count nearest visible surfaces. BodyWithoutGear excludes vest and handheld. Pixels count unique visible locations.",
  masks:"For all three masks (full, body including vest, handheld), require exact WebGL pixel coordinates and alpha plus Canvas left, centre and right depth counts. Same hand and joint transforms.",
  visible:"For blocked shots, each exposed sample gives top-left x,y, part, material, actor triangle, hit XYZ, first collision box or null, signed lateral clearance in mm, translucent cover IDs. Negative clearance enters the original box.",
  bounds:"Left, top, exclusive right, exclusive bottom. Screen coordinates are in pixels. World coordinates in metres."
};
const report={revision,files,samples,focus,worldTriangles,summary,schema,rows};
writeFileSync(process.argv[5],JSON.stringify(report)+"\n");
console.log(summary);
