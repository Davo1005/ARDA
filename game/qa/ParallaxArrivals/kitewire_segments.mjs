// Use the transformed static scene including cover, score marks and the new station.
import {createHash} from "node:crypto";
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


const prefix=process.argv[3];
const {tracks}=JSON.parse(gunzipSync(readFileSync(prefix+"-tracks.json.gz")));
const {contacts}=JSON.parse(readFileSync(prefix+"-openings.json","utf8"));
const digest=data=>createHash("sha256").update(JSON.stringify(data)).digest("hex");
const stamp="waypost-cues",art="kitewire-station";
const {cast,count}=indexScene(scene);

function post(index) {
  const b=line.cover[index-map.blocks.length];
  const mesh=scene.meshes.find(m=>m.id===stamp);
  const placement=scene.instances.filter(v=>v.mesh===stamp);
  if(placement.length!==1||placement[0].rotationY||placement[0].scale.some(v=>v!==1)||placement[0].position.some(v=>v!==0))
    throw new Error("Unexpected punch coordinates");
  const marks=mesh.faces.map(f=>[f.material,f.indices.map(i=>mesh.vertices[i])])
    .filter(([,points])=>points.every(([x,y,z])=>Math.abs(b.x-x)<=b.w/2&&Math.abs(b.z-z)<=b.d/2&&y>=0&&y<=b.h));
  if(!marks.length)throw new Error("No marks at "+index);
  const xs=marks.flatMap(([,p])=>p.map(v=>v[0]));
  if(index===29&&Math.max(...xs)>=b.x)throw new Error("The south post acquired an east mark");
  return {index,marks:marks.length,westX:Math.min(...xs),eastX:Math.max(...xs),sha256:digest(marks)};
}

// Quantify already blocked native lines with no corresponding surface.
// Clip only these residuals to the original axis-aligned collision volumes.
const solids=[...map.blocks,...line.cover].map(b=>[
  [b.x-b.w/2,b.x+b.w/2],[0,b.h],[b.z-b.d/2,b.z+b.d/2]
]);
function clipped(p,q,box){
  let near=0,far=1;
  for(let i=0;i<3;i++){
    const d=q[i]-p[i],[a,b]=box[i];
    if(!d){
      if(p[i]<a||p[i]>b)return null;
      continue;
    }
    near=Math.max(near,Math.min((a-p[i])/d,(b-p[i])/d));
    far=Math.min(far,Math.max((a-p[i])/d,(b-p[i])/d));
    if(near>far)return null;
  }
  return [near,far].map(t=>p.map((v,i)=>+(v+t*(q[i]-v)).toFixed(9)));
}

function sweep(held){
  const torso=([x,,z,,y])=>[x,y,z];
  const stats={segments:0,clear:0,reportedStaticOnClear:0,clearMeshes:{},clearOnCues:0,clearOnStation:0,
    staticStops:0,emptyStops:0,stampContacts:0,stationContacts:0};
  const onClear=createHash("sha256");
  const issues=[],outer=[],byBlock={};
  const inspected=[];
  for(const row of contacts){
    const a=tracks["a"+row.amber+"-"+row.amberMark],c=tracks["c"+row.cyan+"-"+row.cyanMark];
    const label="C"+row.cyan+"/A"+row.amber+" "+row.cyanMark+row.amberMark;
    const windows=(held?row.stopped:row).cyanToAmber;
    for(let t=0;t<=row.throughTick;t++){
      const p=torso(c[held?Math.min(t,row.cyanDeckTick):t]),q=torso(a[held?Math.min(t,row.amberDeckTick):t]);
      const hits=cast(p,q),ids=new Set(hits.map(h=>h[0]));
      const clear=windows.some(([a,b])=>a<=t&&t<=b);
      stats.segments++;
      if(ids.has(stamp))stats.stampContacts++;
      if(ids.has(art))stats.stationContacts++;
      if(clear){
        stats.clear++;
        if(ids.size){
          stats.reportedStaticOnClear++;
          onClear.update(JSON.stringify([label,t,hits]));
        }
        for(const id of ids)stats.clearMeshes[id]=(stats.clearMeshes[id]??0)+1;
        if(ids.has(stamp))stats.clearOnCues++;
        if(ids.has(art))stats.clearOnStation++;
        if((ids.has(stamp)||ids.has(art))&&issues.length<12)issues.push([label,t,hits.filter(h=>[stamp,art].includes(h[0]))]);
      }else{
        stats.staticStops++;
        if(!ids.size){
          stats.emptyStops++;
          const span=[];
          for(const [index,box] of solids.entries()){
            const chord=clipped(p,q,box);
            if(!chord)continue;
            byBlock[index]=(byBlock[index]??0)+1;
            span.push([index,...chord]);
          }
          outer.push([label,t,span]);
        }
      }
      if(!held&&row.cyanMark==="A"&&(
         row.cyan===8&&row.amber===8&&t>=42&&t<=44||
         row.cyan===8&&row.amber===3&&(t>=104&&t<=106||t>=111&&t<=113)||
         row.cyan===6&&row.amber===7&&t>=388&&t<=390)){
        inspected.push([label,t,clear,[...ids]]);
      }
    }
  }
  return {...stats,outer,byBlock,onClearSha256:onClear.digest("hex"),issues,inspected};
}
const station=scene.meshes.find(m=>m.id===art);
const summary={triangles:count,posts:[28,29,30].map(post),station:station?
  {faces:station.faces.length,decoration:!!station.decoration,sha256:digest(station)}:null,
  moving:sweep(false),held:sweep(true)};
console.log(JSON.stringify(summary));
