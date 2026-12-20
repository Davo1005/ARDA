// Pixel-centre and fractional-ray controls for the one-tick Opal opening.
import {indexScene} from "./scene_segments.mjs";
import {gunzipSync} from "node:zlib";
import {readFileSync} from "node:fs";
import {pathToFileURL} from "node:url";

const root=pathToFileURL(process.argv[2]+"/wwwroot/assets/");
const json=async file=>(await import(new URL(file,root),{with:{type:"json"}})).default;
const {dressSector}=await import(new URL("frontline-art.js",root));
const {worldScene}=await import(new URL("worlds/opal-viaduct/scene.js",root));
const world="opal-viaduct", map=await json("maps/opal-viaduct.json"), line=(await json("frontlines.json"))[world];
const scene=dressSector(worldScene,{...map,world,blocks:[...map.blocks,...line.cover],
  walkSurfaces:[...(map.walkSurfaces??[]),...line.walkSurfaces]});

const {cast}=indexScene(scene);
const {poses}=JSON.parse(gunzipSync(readFileSync(process.argv[3])));
const screenIDs=["frontline-screen-1","frontline-screen-5"];

const {floorMaterialLookup,MechanicRenderer,SoftwareWorld}=await import(new URL("../world-renderer.js",root));
const heightAt=floorMaterialLookup(scene,line.walkSurfaces).heightAt;
const {eyeHeight}=await import(new URL("../movement-stance.js",root));
const close=n=>+n.toFixed(6);
const zNear=.06,width=640,height=360,focal=450;
const profiles={
  centre:[[.5,.5]],
  prismline:[[1/6,.5],[.5,.5],[5/6,.5]]
};

// The software renderer writes its depth buffers before either presentation
// call. Supply the backing arrays in Node and skip only the final blits.
const {worldTriangles}=await import(new URL("../depot-renderer.js",root));
const surface={canvas:{width,height},drawImage(){},putImageData(){},
  createImageData:(w,h)=>({data:new Uint8ClampedArray(w*h*4)})};
globalThis.ImageData??=class {constructor(data,width,height){Object.assign(this,{data,width,height});}};
globalThis.document={createElement:()=>({getContext:()=>surface})};
const software=new SoftwareWorld(worldTriangles(scene,world));
const samples=Number(process.argv[4]);
if(![1,3].includes(samples))throw new Error("Expected 1 or 3 horizontal samples");
const raster={samples,trials:0,depthSamples:0,visible:0,disagreements:0};
function compareDepth(pose,actor,expected){
  software.draw(surface,pose.camera,[actor],pose.camera.yaw,pose.timeMs,focal,eyeHeight(pose.camera),[],heightAt);
  if(software.w!==width||software.h!==height)throw new Error("Wrong raster dimensions");
  const f=software.focus;
  if(samples===3&&(!f||f.left>302||f.top>162||f.right<338||f.bottom<198))
    throw new Error("Insufficient focus coverage");
  if(samples===3)raster.focus=f;
  const mask=new Set();
  for(const addr of expected){
    const pixel=Math.floor(addr/samples),j=Math.floor(pixel/width),i=pixel%width,k=addr%samples;
    if(samples===1||k===1)mask.add(pixel);
    else mask.add(f.first+(j-f.top)*f.stride+(k===0?0:f.width)+i-f.left);
  }
  if(mask.size!==expected.size)throw new Error("Overlapping depth samples");
  raster.trials++;
  for(let n=0;n<software.depth.length;n++){
    const seen=software.depth[n]>software.staticDepth[n];
    raster.depthSamples++;
    if(seen)raster.visible++;
    if(mask.has(n)!==seen){
      raster.disagreements++;
      if(raster.disagreements<=4)console.error(pose.camera.id,pose.timeMs,n,seen,actor.activeSlot);
    }
  }
}

// Capture the real joint transforms, triangle buffers and draw ranges with
// no rasterizer attached. A second triangle tree supplies exact body rays.
function actorTree(pose,equipped){
  const model={id:"rig",vertices:[],faces:[]};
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
        if(i%3===2)model.faces.push({indices:[i-2,i-1,i]});
      }
    }
  };
  const remote={...pose.actors[0]};
  if(!equipped){delete remote.activeSlot;delete remote.activeSkinId;}
  MechanicRenderer.prototype.draw.call({gl,buffers:new Map()},pose.camera,[remote],pose.timeMs,heightAt);
  const instance={mesh:model.id,position:[0,0,0],scale:[1,1,1],rotationY:0};
  return {remote,points:model.vertices,...indexScene({meshes:[model],instances:[instance]})};
}

function inspect(pose){
  const p=pose.camera,r=pose.actors[0],c=Math.cos(p.yaw),s=Math.sin(p.yaw);
  const dx=r.x-p.x,dz=r.z-p.z,h=c*dz+s*dx,eye=eyeHeight(p);
  const at=(u,v,depth)=>[p.x+depth*(s+c*(u-width/2)/focal),eye+depth*(height/2-v)/focal,
    p.z+depth*(c-s*(u-width/2)/focal)];
  const visible=(u,v)=>cast(at(u,v,zNear),at(u,v,h))[0]?.[0]??null;
  // Find each transition in the narrow aperture around the crosshair.
  const aperture=y=>{
    const start=318,stop=324;
    let prev=visible(start,y),edge=prev?null:start;
    const gaps=[];
    for(let i=1;i<=(stop-start)*64;i++){
      const next=start+i/64,mesh=visible(next,y);
      if(Boolean(prev)!==Boolean(mesh)){
        let left=next-1/64,right=next;
        for(let j=0;j<26;j++){
          const x=(left+right)/2;
          if(Boolean(visible(x,y))===Boolean(prev))left=x;else right=x;
        }
        if(prev)edge=close(left);
        else gaps.push([edge,close(right)]);
      }
      prev=mesh;
    }
    if(!prev)gaps.push([edge,stop]);
    return {y,gaps,nearest:[visible(319.5,y),visible(320.5,y)]};
  };
  const trace=equipped=>{
    const body=actorTree(pose,equipped),result={triangles:body.count};
    for(const [x,y,z] of body.points){
      const D=c*(z-p.z)+s*(x-p.x);
      if(D<zNear||D>=h+3||Math.abs(focal*(y-eye)/D)>=18||Math.abs(focal*(c*(x-p.x)-s*(z-p.z))/D)>=18)
        throw new Error("Rig outside test window");
    }
    for(const [name,pattern] of Object.entries(profiles)){
      let projected=0,lit=0,pixels=0,throughTwoScreens=0;
      const obscured={},mask=new Set(),columns=pattern.map(()=>0);
      for(let i=302;i<338;i++)for(let j=162;j<198;j++){
        let seen=false;
        for(const [sub,[u,v]] of pattern.entries()){
          const origin=at(i+u,j+v,zNear),target=at(i+u,j+v,h+3);
          const actor=body.cast(origin,target)[0];
          if(!actor)continue;
          projected++;
          const walls=cast(origin,target),wall=walls[0];
          if(!walls.some(hit=>hit[3]<=actor[3]&&screenIDs.includes(hit[0])))throughTwoScreens++;
          if(wall&&wall[3]<=actor[3])obscured[wall[0]]=(obscured[wall[0]]??0)+1;
          else{
            seen=true;lit++;columns[sub]++;
            mask.add((j*width+i)*pattern.length+sub);
          }
        }
        if(seen)pixels++;
      }
      if(samples===pattern.length)compareDepth(pose,body.remote,mask);
      result[name]={projected,unoccluded:lit,pixels,columns,obscured,throughTwoScreens};
    }
    return result;
  };
  return {actorScreenX:close(320+focal*(c*dx-s*dz)/h),actorDepthM:close(h),
    rows:[180.5,184.5].map(aperture),equipped:trace(true),unequipped:trace(false)};
}
const frames=[];
for(const seat of ["c6","a7"])for(const tick of [388,389,390]){
  const get=mark=>poses["c6-a7-"+mark+"/"+seat+"/"+tick];
  if(JSON.stringify(get("ab"))!==JSON.stringify(get("ba")))throw new Error("Marks differ");
  frames.push({seat,tick,...inspect(get("ab"))});
}
console.log(JSON.stringify({width,height,focal,zNear,screenIDs,profiles,frames,raster}));
