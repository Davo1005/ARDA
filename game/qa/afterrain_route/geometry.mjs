// node game/qa/afterrain_route/geometry.mjs PUBLICATION before-pulses.json rays.json
// One ray per heading, first at pulse height, then through the screen centre.
// Rendered pixel masks are measured separately. Neither ray is a pixel count.
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {indexScene} from "../ParallaxArrivals/scene_segments.mjs";
import {readFileSync,writeFileSync} from "node:fs";
import {pathToFileURL} from "node:url";

const root=pathToFileURL(process.argv[2]+"/wwwroot/assets/");
const json=async file=>(await import(new URL(file,root),{with:{type:"json"}})).default;
const {dressSector}=await import(new URL("frontline-art.js",root));
const {worldScene}=await import(new URL("worlds/rain-gardens/scene.js",root));
const world="rain-gardens", map=await json("maps/rain-gardens.json"), line=(await json("frontlines.json"))[world];
const scene=dressSector(worldScene,{...map,world,blocks:[...map.blocks,...line.cover],
  walkSurfaces:[...(map.walkSurfaces??[]),...line.walkSurfaces]});

const {cast,count:worldTriangles}=indexScene(scene);
const {getAvatarModel}=await import(new URL("../avatar-model.js",root));
const {equipAvatar,skinForPlayerDevice}=await import(new URL("../loadout-model.js",root));

const {floorMaterialLookup,MechanicRenderer}=await import(new URL("../world-renderer.js",root));
const heightAt=floorMaterialLookup(scene,line.walkSurfaces).heightAt;
const {eyeHeight}=await import(new URL("../movement-stance.js",root));

// As in Glint, collect the renderer’s actual joint matrices and triangle order.
function actorTree(remote){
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
  MechanicRenderer.prototype.draw.call({gl,buffers:new Map()},{id:"observer"},[remote],timeMs,heightAt);
  const instance={mesh:model.id,position:[0,0,0],scale:[1,1,1],rotationY:0};
  return {remote,points:model.vertices,...indexScene({meshes:[model],instances:[instance]})};
}




const timeMs=4500;
const receipt=readFileSync(process.argv[3]);
const {rows,seats,mapRevision,serverSha256}=JSON.parse(receipt);
const sha=bytes=>createHash("sha256").update(bytes).digest("hex");
assert.equal(sha(readFileSync(new URL("../../PrismYard.Server.dll",root))),serverSha256);
const round=n=>+n.toFixed(6);
const cache=new Map();
function model(player){
  const id=[player.id,player.modelId,player.crouching].join("/");
  const start=seats[player.id];
  assert.equal(player.x,start.x);assert.equal(player.z,start.z);assert.equal(player.yaw,start.yaw);
  assert.equal(player.activeSlot,19);
  if(!cache.has(id))cache.set(id,actorTree({...player,grounded:true}));
  return cache.get(id);
}
function first(hit){
  if(!hit)return null;
  const [name,face,material,range]=hit;
  return typeof material==="string"?[name,face,material,round(range)]:
    [name,material.part,material.kind,round(range)];
}
function trace({source:p,target:q,slope,along,entry},eye){
  const y=eye?eyeHeight(p):p.torsoY;
  // Extend past the near cylinder entry to ask whether the very same line
  // ever intersects a posed triangle. Keep the true endpoint separately.
  const start=[p.x,y,p.z],d=along+1;
  const end=[p.x+d*Math.sin(p.yaw),y+(eye?0:slope*d),p.z+d*Math.cos(p.yaw)];
  const wall=cast(start,end)[0],target=model(q).cast(start,end)[0];
  const others=[];
  for(const peer of Object.values(seats)){
    if(peer.id===p.id||peer.id===q.id)continue;
    const hit=model({...peer,modelId:p.modelId}).cast(start,end)[0];
    if(hit)others.push([peer.id,...hit.slice(1)]);
  }
  others.sort((a,b)=>a[3]-b[3]);
  const toEntry=entry===null?null:entry*Math.hypot(1,eye?0:slope);
  const peers=others.filter(h=>h[3]<(toEntry??d));
  const blocked=wall && wall[3]<(toEntry??d);
  return {
    static:first(blocked?wall:null),
    earlier:peers.map(first),
    target:first(target?[q.id,...target.slice(1)]:null)
  };
}

const diagnostics={},summary={};
for (const [key,sample] of Object.entries(rows)){
  const [pair,stance,rig,,delta]=key.split("/");
  const pulse=trace(sample,false),eye=trace(sample,true);
  diagnostics[key]={pulse,eye};
  if(!sample.victim||delta!=="0")continue;
  const v=summary[pair+"/"+rig]??={shots:0,byStance:{}};
  v.shots++;
  const counts=v.byStance[stance]??={};
  for(const [label,ray] of Object.entries({pulse,eye})){
    const c=counts[label]??={cover:0,a3:0,other:0,body:0,vest:0,prop:0,miss:0};
    if(ray.static)c.cover++;
    if(ray.earlier.some(h=>h[0]==="a3"))c.a3++;
    if(ray.earlier.some(h=>h[0]!=="a3"))c.other++;
    c[ray.target?.[2]??"miss"]++;
  }
}
for(const [pair,data] of Object.entries(summary)){
  const a6=pair.startsWith("a6>");
  assert.equal(data.shots,a6?92:40);
  for(const stance of Object.values(data.byStance))for(const ray of Object.values(stance)){
    assert.equal(ray.cover,0);assert.equal(ray.other,0);
    if(pair.endsWith("/wayfinder"))assert.equal(ray.a3,a6?23:0);
  }
}

// Project the far actor's vertices onto the vertical plane through the
// western face of cover 17. A negative Z gap enters the nominal box.
// Bisect the local opaque silhouette at several heights on that plane.
const block=map.blocks.concat(line.cover)[17];
const x=block.x-block.w/2,z=block.z+block.d/2;
function project(stance){
  const {source:p,target:q}=rows["a7>c6/"+stance+"/wayfinder/101/0"];
  const origin=[p.x,eyeHeight(p),p.z];
  const span=values=>[round(Math.min(...values)),round(Math.max(...values))];
  const vertices=[...new Map(model(q).points.map(v=>[v.join(),v])).values()];
  const projection=vertices.map(v=>{
    const f=(x-p.x)/(v[0]-p.x);
    const height=origin[1]+f*(v[1]-origin[1]);
    const gapMm=1000*(p.z+f*(v[2]-p.z)-z);
    return {height,gapMm,open:!cast(origin,v).length};
  });
  const clear=projection.filter(v=>v.open);
  const heights=span(clear.map(v=>v.height));
  const gaps=span(clear.map(v=>v.gapMm));
  const maxGap=round(Math.max(...projection.map(v=>v.gapMm)));
  assert(clear.length>0 && maxGap<0);
  const sections=[heights[0],(heights[0]+heights[1])/2,heights[1]].map(height=>{
    function reach(mm){
      const end=[x,height,z+mm*.001].map((a,i)=>origin[i]+1.01*(a-origin[i]));
      return cast(origin,end)[0];
    }
    let lo=-100,hi=0;
    assert(reach(lo)&&!reach(hi));
    for(let i=0;i<35;i++){
      const mid=(lo+hi)/2;
      if(reach(mid))lo=mid;else hi=mid;
    }
    const wall=reach(lo);
    assert.equal(wall[0],"frontline-screen-3");
    assert.equal(wall[2],"flSteel");
    return {height:round(height),edgeMm:round(lo),face:first(wall),at:wall.slice(5).map(round)};
  });
  return {eye:origin[1],vertices:vertices.length,clearVertices:clear.length,maxGap,heights,gaps,sections};
}
const lip={x,z,SC:project("SC"),CC:project("CC")};
const report={mapRevision,serverSha256,receiptSha256:sha(receipt),worldTriangles,timeMs,
  method:"Native sloped torso line and level eye line. Static and earlier list intersections before the target cylinder. Target extends the same line through the actor to one metre past the centre even if another object intervenes. Tuple fields are ID, part or face, category or material, and ray distance in metres.",
  limits:"Frozen simulation poses at slot 19. Triangle intersections alone do not establish raster visibility. Vertex visibility tests describe sampled points on the model. No transparency, shadows, interpolation, or human reaction time included.",
  lipMethod:"Project every unique crouched C6 vertex onto x at A7. Negative gaps in mm are inside the nominal north face z. Heights in metres and gaps span sampled vertices unobscured by opaque static geometry. Sections locate the opaque edge at three heights via bisection.",
  summary,lip,diagnostics};
writeFileSync(process.argv[4],JSON.stringify(report)+"\n");
console.log(worldTriangles,summary,lip);
