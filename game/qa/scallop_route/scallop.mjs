// From repo root: node game/qa/scallop_route/scallop.mjs PUBLICATION RESULTS
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {projectionIndex} from "../ParallaxArrivals/rivetline_segments.mjs";
import {indexScene} from "../ParallaxArrivals/scene_segments.mjs";
import {gunzipSync} from "node:zlib";
import {readFileSync,writeFileSync,mkdirSync} from "node:fs";
import {pathToFileURL} from "node:url";
const [pub,out,flag]=process.argv.slice(2);
const quick=flag==="--quick";
const bytes=path=>readFileSync("game/verification/arda-worlds/"+path);
const read=path=>JSON.parse(path.endsWith(".gz")?gunzipSync(bytes(path)):bytes(path));
const hash=data=>createHash("sha256").update(data).digest("hex");
const glint=read("glint/poses.json");
const reference=read("glint/native/glint-rays.json");
const races=read("rivetline/native/after-opal-contact.json.gz");
const edges=read("rivetline/native/after-opal-edges.json.gz");
const walks=read("rivetline/motion/poses.json.gz");
const offsetsMm=[-300,-150,-50,0,50,150,300];
const poses={},labels={};
const torso=p=>p.torsoY??(p.y+1.25-(p.crouching ? .38:0));
const close=n=>+n.toFixed(6);
function native(key,pose) {
  const [prefix,face,posture]=key.split("/"),tick=glint.labels[key].tick;
  if(prefix==="south"){
    const route=walks.routes.find(r=>r.site===prefix&&r.face===face&&r.posture===posture&&r.returning);
    const row=route.samples.find(r=>r.tick===tick);
    return [row.actor,row.pulse];
  }
  const [c,a,mark]=prefix.split("-");
  const list=key.includes("/aim/")?races:edges;
  const row=list.assignments.find(trial=>trial.samples[0].cyan.id===c&&trial.samples[0].amber.id===a&&
    (trial.cyanMark+trial.amberMark).toLowerCase()===mark).samples[tick];
  return pose.camera.id===c?[row.amber,row.cyanToAmber.pulseReaches]:[row.cyan,row.amberToCyan.pulseReaches];
}
for(const [key,pose] of Object.entries(glint.poses)){
  const [q,basePulse]=native(key,pose);
  const p=pose.camera;
  assert.equal(basePulse,glint.labels[key].pulse);
  assert.equal(pose.target,q.id);
  assert.deepEqual([q.x,torso(q),q.z].map(close),reference.rows[key].shot.goal);
  for(const mm of offsetsMm){
    const x=p.x+mm*.001*Math.cos(p.yaw),z=p.z-mm*.001*Math.sin(p.yaw);
    const yaw=mm===0?p.yaw:Math.atan2(q.x-x,q.z-z);
    const k=key+"@"+mm;
    poses[k]={...pose,camera:{...p,x,z,yaw}};
    labels[k]={original:key,offsetMm:mm,basePulse,goal:[q.x,torso(q),q.z]};
  }
}
mkdirSync(out,{recursive:true});
const feed={revision:glint.revision,offsetsMm,poses,labels};
const serialized=JSON.stringify(feed)+"\n";
writeFileSync(out+"/poses.json",serialized);
console.log("poses",hash(serialized));

const root=pathToFileURL(pub+"/wwwroot/assets/");
const json=async file=>(await import(new URL(file,root),{with:{type:"json"}})).default;
const {dressSector}=await import(new URL("frontline-art.js",root));
const {worldScene}=await import(new URL("worlds/opal-viaduct/scene.js",root));
const world="opal-viaduct", map=await json("maps/opal-viaduct.json"), line=(await json("frontlines.json"))[world];
const scene=dressSector(worldScene,{...map,world,blocks:[...map.blocks,...line.cover],
  walkSurfaces:[...(map.walkSurfaces??[]),...line.walkSurfaces]});

const {cast,count:worldTriangles}=indexScene(scene);
const {surveyLights}=await import(new URL("worlds/opal-viaduct/rivetline.js",root));

const {getAvatarModel}=await import(new URL("../avatar-model.js",root));
const {equipAvatar,skinForPlayerDevice}=await import(new URL("../loadout-model.js",root));

const {floorMaterialLookup,MechanicRenderer}=await import(new URL("../world-renderer.js",root));
const heightAt=floorMaterialLookup(scene,line.walkSurfaces).heightAt;
const {eyeHeight}=await import(new URL("../movement-stance.js",root));
const zNear=.06;

const boxes=[...map.blocks,...line.cover].map(b=>[
  [b.x-b.w/2,b.x+b.w/2],[0,b.h],[b.z-b.d/2,b.z+b.d/2]]);
const dist=(p,q)=>Math.hypot(...p.map((a,i)=>q[i]-a));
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

const lights=projectionIndex(surveyLights);
const pulses={},grazing=[];
for(const [key,{camera:p}] of Object.entries(poses)){
 const {goal,basePulse,offsetMm}=labels[key];
 const start=[p.x,torso(p),p.z],limit=1-.45/Math.hypot(p.x-goal[0],p.z-goal[2]);
 const stop=clips(start,goal,limit)[0]??null;
 const end=start.map((v,i)=>v+(goal[i]-v)*limit);
 const wall=cast(start,end)[0];
 const mesh=wall?[wall[0],wall[1],wall[2],...wall.slice(5).map(close)]:null;
 if(!offsetMm)assert.equal(stop===null,basePulse);
 const projected=[...new Set(lights.cast(start,end).map(([,i])=>surveyLights[i].rivet))];
 pulses[key]={pulse:!stop,stop,mesh,projected};
 if(!mesh&&stop)console.log("No opaque surface:",key,stop.block,projected);
 if(!mesh&&stop){
   // Translate the line in X towards cover. Locate the adjacent opaque lip
   // without changing the pitch or yaw, independent of pixel quantization.
   const sign=stop.block===26?-1:1;
   const probe=du=>cast([p.x+du,start[1],p.z],[end[0]+du,end[1],end[2]])[0];
   let lo=0,hi=0,edge;
   for(let j=1;j<=100;j++){
     hi=j*sign/1000;
     edge=probe(hi);if(edge)break;
     lo=hi;
   }
   assert(edge&&projected.includes(stop.block));
   for(let i=0;i<28;i++){
     const mid=(lo+hi)/2;
     if(probe(mid)){hi=mid;edge=probe(mid);}else lo=mid;
   }
   grazing.push({key,block:stop.block,shiftMm:close(1000*hi),
     edge:[edge[0],edge[1],edge[2],...edge.slice(5).map(close)]});
 }
 if(!stop)assert.equal(mesh,null,"Unobstructed pulse hits an opaque triangle at "+key);
}
writeFileSync(out+"/geometry.json",JSON.stringify(pulses)+"\n");
console.log("open",Object.values(pulses).filter(r=>r.pulse).length,
 "new opaque on clear",Object.entries(pulses).filter(([,r])=>r.pulse&&r.mesh).map(([k])=>k));
if(quick)process.exit(0);

function actorTree(pose,remote){
  const model={id:"rig",vertices:[],faces:[]};
  // Label each triangle from the same published mesh, leaving the weapon
  // pose and both hands unchanged.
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

// Virtual design probes. No cap is submitted to the renderer. For a 12 mm
// total height limit retain the minimum symmetric thickness that would hide
// each already visible actor sample, including the connected version of #26.
const caps=[
  {id:"wide26",x:[-1.368,-1.3518],z:[16.166,16.2148]},
  {id:"small26",x:[-1.3565,-1.3528],z:[16.178,16.188]},
  {id:"joined26",x:[-1.392,-1.3528],z:[16.178,16.188]},
  {id:"joined27",x:[6.8003,6.825],z:[-10.138,-10.1252]}
];
const cuts=[],diagnostics={},original=[];
function inspect(key,pose,target,width,height,canvas,pilot){
  const focal=height*1.25,pattern=canvas?reference.samples.canvas:reference.samples.webgl;
  const size=Math.round(Math.min(width,height)/4);
  const x0=(width-size)>>1,y0=(height-size)>>1;
  const {camera:p}=pose,eye=eyeHeight(p),s=Math.sin(p.yaw),c=Math.cos(p.yaw);
  assert.equal(pose.actors.length,1);
  const start=[p.x,eye,p.z];
  const at=(u,v,d)=>[p.x+d*(s+c*(u-width/2)/focal),eye+d*(height/2-v)/focal,p.z+d*(c-s*(u-width/2)/focal)];
  let left=width,top=height,right=0,bottom=0,far=0;
  for(const [x,y,z] of target.points){
    const d=s*(x-p.x)+c*(z-p.z),u=width/2+focal*(c*(x-p.x)-s*(z-p.z))/d,v=height/2-focal*(y-eye)/d;
    assert(d>zNear&&d<200);far=Math.max(far,d);
    left=Math.min(left,u);right=Math.max(right,u);top=Math.min(top,v);bottom=Math.max(bottom,v);
  }
  const obscured={},visible=[],covered=[];
  const candidates=[];
  if(pilot){
    for(const cap of caps){
     let xlo=1e3,xhi=0,ylo=1e3,yhi=0;
     for(const x of cap.x)for(const z of cap.z)for(const y of [1.204,1.216]){
      const d=s*(x-p.x)+c*(z-p.z),u=width/2+focal*(c*(x-p.x)-s*(z-p.z))/d,v=height/2-focal*(y-eye)/d;
      if(d<zNear||d>far+.1) continue;
      xlo=Math.min(xlo,u);xhi=Math.max(xhi,u);ylo=Math.min(ylo,v);yhi=Math.max(yhi,v);
     }
     if(xlo<=right&&xhi>=left&&ylo<=bottom&&yhi>=top)candidates.push({...cap,xlo,xhi,ylo,yhi})
    }
    if(!candidates.length)return;
  }
  const {original:base,offsetMm}=labels[key];
  let body=0,gear=0,light=0;
  for(let y=Math.max(0,Math.floor(top));y<Math.min(height,Math.ceil(bottom));y++)
  for(let x=Math.max(0,Math.floor(left));x<Math.min(width,Math.ceil(right));x++)
  for(const [dx,dy] of pattern){
    const u=x+dx,v=y+dy,near=at(u,v,zNear),end=at(u,v,far+.01);
    if(canvas&&dx!==.5&&(x<x0||x>=x0+size||y<y0||y>=y0+size))continue;
    const closeCaps=pilot?candidates.filter(b=>b.xlo<=u&&b.xhi>=u&&b.ylo<=v&&b.yhi>=v):null;
    if(pilot&&!closeCaps.length)continue;
    const [actor]=target.cast(near,end);
    if(!actor)continue;
    const [first]=cast(near,end);
    if(first&&first[3]<=actor[3]){
      obscured[first[0]]=(obscured[first[0]]??0)+1;
      continue;
    }
    if(pilot){
      for(const cap of closeCaps){
        const hit=actor.slice(5);
        let lo=0,hi=1;
        for(const axis of [0,2]){
          const r=axis===0?cap.x:cap.z;
          const dir=hit[axis]-start[axis];
          const a=(r[0]-start[axis])/dir,b=(r[1]-start[axis])/dir;
          lo=Math.max(lo,Math.min(a,b));hi=Math.min(hi,Math.max(a,b));
        }
        if(hi<lo)continue;
        const first=eye+lo*(hit[1]-eye),last=eye+hi*(hit[1]-eye);
        const delta=Math.max(0,Math.min(first,last)-1.21,1.21-Math.max(first,last));
        if(delta<=.006)cuts.push({width,canvas,key,u,v,cap:cap.id,kind:actor[2].kind,minMm:2000*delta});
      }
      continue;
    }
    const {kind}=actor[2],point=actor.slice(5),block=clips(start,point)[0]?.block;
    const projected=lights.cast(near,point).map(([,i])=>surveyLights[i].rivet);
    if(kind==="prop")gear++;else body++;
    visible.push(y*width+x);
    if(!offsetMm&&!labels[key].basePulse){
      const expected=reference.rows[base].webgl.visible.find(a=>a[0]===u&&a[1]===v);
      assert(expected&&expected[4]===actor[1]&&expected[8]===(block??null));
    }
    if(block===undefined)continue;
    if(projected.includes(block))light++;
    const [[west,east],,zs]=boxes[block];
    const xs=zs.map(z=>p.x+(point[0]-p.x)*(z-p.z)/(point[2]-p.z));
    const gap=close(1000*Math.max(Math.min(...xs)-east,west-Math.max(...xs)));
    covered.push([block,kind,gap,y*width+x]);
    if(!offsetMm&&!labels[key].basePulse){
      // At the hit elevation, find the nearby opaque silhouette along a
      // horizontal scan from the exposed sample into the blocked pixel.
      let lo=0,hi=0,hit;
      const depth=s*(point[0]-p.x)+c*(point[2]-p.z);
      const test=du=>cast(at(u+du,v,zNear),at(u+du,v,depth))[0];
      const direction=Math.sign(width/2-u);
      for(let i=1;i<=240;i++){
        hi=i*direction/32;
        hit=test(hi);
        if(hit)break;
        lo=hi;
      }
      if(hit)for(let i=0;i<25;i++){
        const mid=(lo+hi)/2;
        if(test(mid)){hi=mid;hit=test(mid);}else lo=mid;
      }
      original.push({key,u,v,block,kind,material:actor[2].material,gapMm:gap,
        light:projected.includes(block),toPaintPx:hit?close(hi):null,
        edge:hit?[hit[0],hit[1],hit[2],...hit.slice(5).map(close)]:null});
    }
  }
  if(pilot)return;
  const pixels=new Set(visible).size;
  if(!offsetMm)assert.equal(pixels,reference.rows[base].webgl.pixels);
  const byBlock={};
  for(const id of new Set(covered.map(h=>h[0]))){
    const group=covered.filter(h=>h[0]===id),prop=group.filter(h=>h[1]==="prop").length;
    byBlock[id]={samples:group.length,pixels:new Set(group.map(h=>h[3])).size,gear:prop,body:group.length-prop,
      deepestMm:Math.min(...group.map(h=>h[2]))};
  }
  return {pixels,body,gear,obscured,covered:covered.length,light,byBlock};
}

for(const [key,pose] of Object.entries(poses)){
  const target=actorTree(pose,pose.actors[0]);
  diagnostics[key]=inspect(key,pose,target,640,360,false,false);
  for(const [width,height] of [[360,204],[640,360],[1280,720]]){
    inspect(key,pose,target,width,height,false,true);
    if(width<=640)inspect(key,pose,target,width,height,true,true);
  }
}
assert.equal(original.length,22);
assert.equal(Object.values(pulses).filter(p=>p.pulse).length,11);
const schema={
  source:"Feed revision is the archived Glint camera revision. The native room receipt identifies the tested publication. Original XY yaw and actor animation are unchanged at zero. Positive shifts move right, tracking exact native target feet and freezing the rendered avatar.",
  geometry:"Per key, pulse from independent finite box clipping, stop distance in 3D metres, nearest opaque mesh and intersected survey light IDs. A horizontal X sweep estimates the adjacent opaque lip for unfilled stops.",
  samples:"640 by 360, four measured WebGL locations per pixel, mathematical rays. Body includes vest. Gear denotes handheld. Covered counts visible rays that first pass inside a simplified blocker. Body and gear totals count foremost triangles only. The browser may round a projected edge differently.",
  original:"22 Glint handheld rays. Negative gapMm means the ray crosses that many millimetres inside the X boundary. toPaintPx is the signed horizontal distance to neighbouring opaque geometry.",
  pilot:"Solid hypothetical boxes centred at Y=1.21 m. minMm gives first total height touching a visible sample up to 12 mm. Canvas 360 and 640 plus WebGL 360, 640 and 1280. These virtual contacts do not alter the scene."
};
const report={sourceRevision:feed.revision,posesSha256:hash(serialized),pattern:reference.samples.webgl,
  geometrySha256:hash(readFileSync(out+"/geometry.json")),worldTriangles,schema,grazing,original,diagnostics,caps,cuts};
writeFileSync(out+"/trace.json",JSON.stringify(report)+"\n");
console.log("Glint boxed samples",original.length,"pilot intersections",cuts.length);
