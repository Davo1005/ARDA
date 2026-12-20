// Transform the same meshes as the client. Measure finite standing torso lines at 60 Hz.
import {createHash} from "node:crypto";
import {gunzipSync} from "node:zlib";
import {readFileSync} from "node:fs";
import {pathToFileURL} from "node:url";

const root=pathToFileURL(process.argv[2]+"/wwwroot/assets/");
const json=async file=>(await import(new URL(file,root),{with:{type:"json"}})).default;
const {dressSector}=await import(new URL("frontline-art.js",root));
const {worldScene}=await import(new URL("worlds/lisbon/scene.js",root));
const world="lisbon", map=await json("maps/lisbon.json"), line=(await json("frontlines.json"))[world];
const scene=dressSector(worldScene,{...map,world,blocks:[...map.blocks,...line.cover],
  walkSurfaces:[...map.walkSurfaces,...line.walkSurfaces]});

const sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]];
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];

// Intersect the entire torso segment with either side of a published triangle.
// Precompute the axes for barycentric coordinates, scaled by squared area.
function triangle(a,b,c) {
  const u=sub(b,a),v=sub(c,a),n=cross(u,v),offset=dot(n,a);
  const axes=[cross(v,n),cross(n,u)], area=dot(n,n);
  return (p,d)=>{
    const scale=dot(n,d);
    if(Math.abs(scale)<1e-12)return false;
    const t=(offset-dot(n,p))/scale;
    if(t<=0||t>=1)return false;
    const q=[p[0]+t*d[0]-a[0],p[1]+t*d[1]-a[1],p[2]+t*d[2]-a[2]];
    const x=dot(q,axes[0]),y=dot(q,axes[1]);
    return x>=0&&y>=0&&x+y<=area?t:false;
  };
}



const folder=process.argv[3],phase=process.argv[4];
const read=path=>JSON.parse(readFileSync(path,"utf8"));
const stem=folder+"/sealed/"+phase+"-cerulean-";
const paths=read(folder+"/"+phase+"-torso.json");
const focus=read(stem+"contact.json");
const {contacts}=read(stem+"openings.json");
const signed=JSON.parse(gunzipSync(readFileSync(stem+"tracks.json.gz")));
if(signed.paths.length!==32||contacts.length!==128)throw new Error("Incomplete approach");
for(const path of signed.paths)for(const [t,x,y,z] of path.samples){
  const p=paths[path.name][t];
  if(x!==p[0]||z!==p[2]||Math.abs(y+1.21-p[1])>1e-9)
    throw new Error("Disagreement on "+path.name+" at "+t);
}

const post=map.blocks[78];
if(post.x!==6.55||post.z!==-20.1||post.w!==.44||post.d!==.44)throw new Error("Moved lantern");
const bounds=[[post.x-post.w/2,post.x+post.w/2],[0,post.h],[post.z-post.d/2,post.z+post.d/2]];
function interval(p,d,box){
  let lo=0,hi=1;
  for(let i=0;i<3;i++){
    if(!d[i]){
      if(p[i]<box[i][0]||p[i]>box[i][1])return null;
      continue;
    }
    const a=(box[i][0]-p[i])/d[i],b=(box[i][1]-p[i])/d[i];
    lo=Math.max(lo,Math.min(a,b));hi=Math.min(hi,Math.max(a,b));
    if(lo>hi)return null;
  }
  return [lo,hi];
}

function model(name,keep=()=>true){
  const models=scene.instances.filter(v=>v.mesh===name&&keep(v));
  if(!models.length)return null;
  if(models.length!==1)throw new Error("Expected one instance of "+name);
  const {position:[tx,ty,tz],rotationY,scale:[sx,sy,sz]}=models[0];
  const mesh=scene.meshes.find(m=>m.id===name);
  const c=Math.cos(rotationY),s=Math.sin(rotationY);
  const vertices=mesh.vertices.map(([x,y,z])=>[tx+c*x*sx+s*z*sz,ty+sy*y,tz-s*x*sx+c*z*sz]);
  const box=[0,1,2].map(i=>[Math.min(...vertices.map(p=>p[i])),Math.max(...vertices.map(p=>p[i]))]);
  const tests=[];
  for(const [face,{indices}] of mesh.faces.entries()){
    for(let i=2;i<indices.length;i++){
      tests.push({face,test:triangle(vertices[indices[0]],vertices[indices[i-1]],vertices[indices[i]])});
    }
  }
  return {name,box,faces:mesh.faces.length,triangles:tests.length,decoration:!!mesh.decoration,
    hit(p,d){
      if(!interval(p,d,box))return null;
      let first=null;
      for(const item of tests){
        const t=item.test(p,d);
        if(t!==false&&(!first||first.t>t))first={face:item.face,t};
      }
      return first;
    }};
}

// Ignore appearance-only material changes. A matching digest verifies that
// all other vertices, face topology and object transforms are unchanged.
const retainedGeometry=createHash("sha256").update(JSON.stringify({
  shapes:scene.meshes.filter(m=>m.id!=="wickglass-marker")
    .map(m=>[m.id,m.vertices,m.faces.map(f=>f.indices)]),
  instances:scene.instances.filter(v=>v.mesh!=="wickglass-marker")
})).digest("hex");
const lamp=model("lisbon-street-lantern",({position:[x,,z]})=>x===post.x&&z===post.z);
const marker=model("wickglass-marker");
if(!lamp||phase==="after"&&!marker)throw new Error("Missing lantern or marker");
// The bank loader can replace the initial scene. Exercise failure first
// because its success path caches the promise. This checks graph retention,
// not browser image decoding or the final pixels.
function lanternState(scene) {
  const ids=["lisbon-street-lantern","wickglass-marker"];
  const models=scene.meshes.filter(m=>ids.includes(m.id));
  const placed=scene.instances.filter(i=>ids.includes(i.mesh));
  return {
    markerInstances:placed.filter(i=>i.mesh==="wickglass-marker").length,
    placedLampDigest:createHash("sha256").update(JSON.stringify([models,placed])).digest("hex"),
    viewHook:typeof scene.viewFaces==="function"
  };
}
async function bankStates(){
  const raw=lanternState(worldScene);
  const phases={raw};
  for(const ok of [false,true]){
    globalThis.Image=class {
      async decode(){if(!ok)throw new Error("No image for the fallback branch");}
    };
    const prepared=await worldScene.prepareBackground();
    if(!!prepared.drawBackground!==ok)throw new Error("Unexpected bank decoder branch");
    const state=lanternState(prepared);
    if(JSON.stringify(state)!==JSON.stringify(raw))
      throw new Error("Lamp model, envelope or view hook lost in "+(ok?"decoded":"failed")+" bank");
    phases[ok?"decoded":"failed"]=state;
  }
  delete globalThis.Image;
  return phases;
}
const background=await bankStates();
const round=n=>+n.toFixed(7);
const total={markerAny:0,segments:0,clear:0,lanternCrossings:0,lampMesh:0,markerMesh:0,combined:0,clearHits:0};
const markerFirstFaces={},exceptions=[],height=[Infinity,-Infinity],runs={};
for(const trial of contacts) {
  const label="C"+trial.cyan+"/A"+trial.amber+" "+trial.cyanMark+trial.amberMark;
  const cyan=paths["c"+trial.cyan+"-"+trial.cyanMark],amber=paths["a"+trial.amber+"-"+trial.amberMark];
  for(let t=0;t<=trial.throughTick;t++){
    const p=cyan[t],d=sub(amber[t],p);
    const clear=trial.cyanToAmber.some(([a,b])=>a<=t&&t<=b);
    const box=interval(p,d,bounds),old=lamp.hit(p,d),patch=marker?.hit(p,d);
    total.segments++;
    if(patch){
      total.markerAny++;
      const hit=markerFirstFaces[patch.face]??={samples:0,firstXYZ:p.map((v,i)=>round(v+patch.t*d[i]))};
      hit.samples++;
    }
    if(clear)total.clear++;
    if(box){
      if(clear)throw new Error("Open native path through #78 "+label+" at "+t);
      total.lanternCrossings++;
      if(old)total.lampMesh++;
      if(patch)total.markerMesh++;
      if(old||patch)total.combined++;
      for(const k of box){
        const y=p[1]+k*d[1];
        height[0]=Math.min(height[0],y);height[1]=Math.max(height[1],y);
      }
      if(!old&&!patch){
        const intervals=runs[label]??=[],end=intervals.at(-1);
        if(end&&end[1]===t-1)end[1]=t;
        else intervals.push([t,t]);
      }
    }
    if(clear&&(old||patch)){
      total.clearHits++;
      if(exceptions.length<20)exceptions.push([label,t,old?.face??null,patch?.face??null]);
    }
  }
}

const probes=[];
const parked=read(stem+"interception.json");
let parkedChecks=0;
for(const trial of focus.assignments){
  const targets=trial.pair==="c8-a6"?["moving","parkedA3"]:["moving"];
  for(const sample of trial.samples){
    for(const target of targets){
      const torso=a=>[a.x,a.torsoY,a.z];
      const p=torso(sample.cyan),q=torso(target==="moving"?sample.amber:focus.rosterAtSpawn.a3),d=sub(q,p);
      const span=interval(p,d,bounds);
      const old=lamp.hit(p,d),patch=marker?.hit(p,d);
      if(target==="parkedA3"){
        const direct=parked.cases.find(r=>r.cyanMark===trial.cyanMark).samples[sample.tick].aimedAtParkedA3;
        const hitsLamp=direct.centreHit?.faces.some(f=>f.index===78)??false;
        if(hitsLamp!==!!span||patch&&direct.pulseReaches)
          throw new Error("Direct parked A3 pulse at "+sample.tick);
        parkedChecks++;
      }
      if(sample.tick>=26&&sample.tick<=40&&trial.cyanMark==="A"){
        probes.push([trial.pair,target,sample.tick,
          span?.map(k=>p.map((v,i)=>round(v+k*d[i])))??null,old?.face??null,patch?.face??null]);
      }
    }
  }
}
console.log(JSON.stringify({background,retainedGeometry,lamp,marker,markerFirstFaces,total,parkedChecks,height:height.map(round),exceptions,runs,probes}));
