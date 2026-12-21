// Find a flat walking line for each entrance and replay both directions with the game's camera.
import { readFile, writeFile, mkdir } from "node:fs/promises";
import { SoloCamera } from "../work/full-game/PrismYard.Server/wwwroot/solo-camera.js";
import { lobbyLandmarkPose } from "../work/full-game/PrismYard.Server/wwwroot/assets/lobby-look/landmark-poses.js";
import { sectors } from "../work/full-game/PrismYard.Server/wwwroot/assets/sector-profiles.js";
import assert from "node:assert/strict";

const base=process.argv[2] || "http://127.0.0.1:5081";
const out=process.argv[3] || ".local-check/gatefold-paths";
const read=async name=>JSON.parse(await readFile(new URL("../verification/arda-worlds/"+name+".json",import.meta.url),"utf8"));
const spots=await read("wayfinder/spots/spots");
const old=await read("wayfinder/entrance/survey");
const distance=([x,z],[u,v])=>Math.hypot(u-x,v-z);
const point=p=>[p.x,p.z];
const rounded=x=>Math.round(x*1000)/1000;

// Segment vs expanded box. Grazing an outer corner is valid because the box includes a margin.
function hits([x,z],[u,v],[x0,z0,x1,z1]){
  if(Math.max(x,u)<=x0 || Math.min(x,u)>=x1 || Math.max(z,v)<=z0 || Math.min(z,v)>=z1)return false;
  if(x===u || z===v)return true;
  const a=(x0-x)/(u-x), b=(x1-x)/(u-x), c=(z0-z)/(v-z), d=(z1-z)/(v-z);
  return Math.max(0,Math.min(a,b),Math.min(c,d)) < Math.min(1,Math.max(a,b),Math.max(c,d));
}

function plan(layout,start,end,pad){
  const limit=layout.halfSize-pad;
  const blocks=layout.blocks.concat(layout.walkSurfaces.map(s=>({...s,w:s.width,d:s.depth})));
  const boxes=blocks.map(({x,z,w,d})=>[x-w/2-pad,z-d/2-pad,x+w/2+pad,z+d/2+pad]);
  const clear=(a,b)=>!boxes.some(box=>hits(a,b,box));
  const valid=p=>Math.max(...p.map(Math.abs))<limit && clear(p,p);
  if(!valid(start) || !valid(end))return;
  const nodes=[start,end];
  for(const [x,z,u,v] of boxes){
    for(const p of [[x,z],[x,v],[u,z],[u,v]])if(valid(p))nodes.push(p);
  }
  const cost=nodes.map(()=>Infinity), parent=[], seen=new Set();
  cost[0]=0;
  for(;;){
    let i=-1,best=Infinity;
    for(let j=0;j<nodes.length;j++){
      if(seen.has(j) || cost[j]>=best)continue;
      const score=cost[j]+distance(nodes[j],end);
      if(score<best){i=j;best=score;}
    }
    if(i<0)return;
    if(i===1){
      const points=[];
      for(let j=1;j!==undefined;j=parent[j])points.unshift(nodes[j].map(rounded));
      return points;
    }
    seen.add(i);
    for(let j=1;j<nodes.length;j++){
      if(seen.has(j))continue;
      const next=cost[i]+distance(nodes[i],nodes[j]);
      if(next<cost[j] && clear(nodes[i],nodes[j])){
        cost[j]=next;
        parent[j]=i;
      }
    }
  }
}

function walk(layout,path,pace){
  const cam=new SoloCamera(layout,{x:path[0][0],z:path[0][1]});
  const speed={walk:6,run:8.4,crouch:3}[pace];
  const input=new Set(["ArrowUp"]);
  input.pace=pace;
  let frames=0,length=0;
  for(const [x,z] of path.slice(1)){
    const d=distance(point(cam),[x,z]);
    cam.turn(Math.atan2(x-cam.x,z-cam.z)-cam.yaw);
    const n=Math.max(1,Math.ceil(d/speed*60));
    for(let i=0;i<n;i++){
      const sample=cam.step(d/speed/n,input);
      assert.equal(sample.y,0);
      for(const b of layout.blocks){
        if(Math.abs(b.x-sample.x)<b.w/2+.45 && Math.abs(b.z-sample.z)<b.d/2+.45)
          throw Error("Blocked step");
      }
    }
    assert(distance(point(cam),[x,z])<1e-6);
    frames+=n;
    length+=d;
  }
  return {pace,frames,length:rounded(length)};
}

const results={};
for(const [world,sector] of Object.entries(spots)){
  const layout=await (await fetch(new URL("/api/arena?world="+world,base))).json();
  assert.equal(layout.mapRevision,sector.revision);
  const before=old[world].states.arrival.pose;
  const {x,z,yaw}=lobbyLandmarkPose(layout.mapId)??before;
  const start={x,z,yaw};
  const routes=[];
  for(const stop of sector.stops){
    let route;
    for(const pad of [.70,.60,.55,.49]){
      const points=plan(layout,point(start),point(stop),pad);
      if(!points)continue;
      try{
        const runs=[];
        for(const path of [points,[...points].reverse()]){
          for(const pace of ["walk","run","crouch"])runs.push(walk(layout,path,pace));
        }
        route={name:stop.name,points,pad,metres:runs[0].length,runs};
        break;
      }catch(e){
        if(pad===.49)throw e;
      }
    }
    if(!route)console.log("No flat path",world,stop.name);
    routes.push(route??null);
  }
  const obstacles=layout.blocks.map(({x,z,w,d})=>[x,z,w,d].map(rounded));
  results[world]={name:sectors[world].name,revision:sector.revision,start,routes,obstacles};
}
await mkdir(out,{recursive:true});
await writeFile(out+"/routes.json",JSON.stringify(results)+"\n");
const routes=Object.values(results).flatMap(s=>s.routes).filter(Boolean);
const runs=routes.flatMap(r=>r.runs);
console.log(routes.length,"paths",runs.length,"runs",runs.reduce((n,r)=>n+r.frames,0),"steps");
