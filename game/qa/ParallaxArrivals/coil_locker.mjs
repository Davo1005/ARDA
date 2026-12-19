// Run against one published scene. Follow both torso tracks from spawn through second deck entry.
import {gunzipSync} from "node:zlib";
import {readFileSync} from "node:fs";
import {pathToFileURL} from "node:url";

const root=pathToFileURL(process.argv[2]+"/wwwroot/assets/");
const json=async file=>(await import(new URL(file,root),{with:{type:"json"}})).default;
const {dressSector}=await import(new URL("frontline-art.js",root));
const {worldScene}=await import(new URL("worlds/tokyo/scene.js",root));
const world="tokyo", map=await json("maps/tokyo.json"), line=(await json("frontlines.json"))[world];
const scene=dressSector(worldScene,{...map,world,blocks:[...map.blocks,...line.cover],
  walkSurfaces:[...map.walkSurfaces,...line.walkSurfaces]});


const prefix=process.argv[3];
const {tracks}=JSON.parse(gunzipSync(readFileSync(prefix+"-tracks.json.gz")));
const {contacts}=JSON.parse(readFileSync(prefix+"-openings.json","utf8"));
if(map.blocks.length+2!==107)throw new Error("Locker index changed");
const {x,y=0,z,w,h,d}=line.cover[2];
const bounds=[[x-w/2,x+w/2],[y,y+h],[z-d/2,z+d/2]];
const sides=[["west","east"],["floor","top"],["south","north"]];
const sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]];
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const point=(p,v,t)=>p.map((n,i)=>n+v[i]*t);
const metres=n=>Number(n.toFixed(8));
const mm=n=>Number((1000*n).toFixed(4));

function clip(p,v) {
  let first=0,last=1,enter,exit;
  for(const [axis,[lo,hi]] of bounds.entries()){
    if(!v[axis]){
      if(p[axis]<lo||p[axis]>hi)return null;
      continue;
    }
    const i=v[axis]>0?0:1;
    const a=(bounds[axis][i]-p[axis])/v[axis],b=(bounds[axis][1-i]-p[axis])/v[axis];
    if(a>first){first=a;enter=sides[axis][i];}
    if(b<last){last=b;exit=sides[axis][1-i];}
    if(first>last)return null;
  }
  if(!enter||!exit)throw new Error("Torso inside locker");
  return {first,last,faces:[enter,exit].sort().join("/")};
}

// Return the fraction along the segment at which it touches the triangle, from either side.
function triangle(a,b,c) {
  const e1=sub(b,a),e2=sub(c,a);
  return (p,v)=>{
    const q=cross(v,e2),det=dot(e1,q);
    if(Math.abs(det)<1e-12)return null;
    const s=sub(p,a),u=dot(s,q)/det;
    if(u<0||u>1)return null;
    const r=cross(s,e1),w=dot(v,r)/det;
    if(w<0||u+w>1)return null;
    const t=dot(e2,r)/det;
    return t>0&&t<1?t:null;
  };
}

function model(id) {
  const instances=scene.instances.filter(item=>item.mesh===id);
  if(!instances.length&&id==="coil-rivet")return [];
  const mesh=scene.meshes.find(item=>item.id===id);
  if(instances.length!==1||id==="coil-rivet"&&!mesh.decoration)throw new Error("Unexpected locker instance");
  const {position:[tx,ty,tz],scale:[sx,sy,sz],rotationY}=instances[0];
  const c=Math.cos(rotationY),s=Math.sin(rotationY);
  const points=mesh.vertices.map(([x,y,z])=>[tx+c*x*sx+s*z*sz,ty+sy*y,tz-s*x*sx+c*z*sz]);
  // A miss against the box cannot touch any contained face.
  if(points.some(p=>p.some((n,i)=>n<bounds[i][0]-1e-9||n>bounds[i][1]+1e-9)))
    throw new Error(id+" outside locker bounds");
  return mesh.faces.flatMap(({indices},face)=>indices.slice(2).map((index,i)=>({
    face,test:triangle(points[indices[0]],points[indices[i+1]],points[index])
  })));
}

const locker=model("frontline-screen-0"),rivet=model("coil-rivet");
const torso=([x,,z,,y])=>[x,y,z];
function sweep(held) {
  const stats={samples:0,clear:0,levelClear:0,intersections:0,afterOpening:0,lockerHits:0,rivetHits:0,
    rivetOnly:0,matchingEnds:0,remaining:0,remainingFaces:{}};
  const poses=[],north=[],changed=new Set(),examples=[];
  for(const row of contacts) {
    const c=tracks["c"+row.cyan+"-"+row.cyanMark],a=tracks["a"+row.amber+"-"+row.amberMark];
    const trial=held?row.stopped:row;
    const pair="C"+row.cyan+"/A"+row.amber+" "+row.cyanMark+row.amberMark;
    for(let t=0;t<=row.throughTick;t++){
      const p=torso(c[held?Math.min(t,row.cyanDeckTick):t]),q=torso(a[held?Math.min(t,row.amberDeckTick):t]);
      const v=sub(q,p),box=clip(p,v);
      const clear=trial.cyanToAmber.some(([start,end])=>t>=start&&t<=end);
      stats.samples++;
      if(clear){
        stats.clear++;
        if(p[1]===1.21&&q[1]===1.21)stats.levelClear++;
        if(box)throw new Error(pair+" clear segment crosses locker at "+t);
      }
      if(row.cyan===2&&row.amber===2&&t===37){
        const margin=bounds[0][0]-(p[0]+v[0]*(bounds[2][0]-p[2])/v[2]);
        if(!clear||margin<=0)throw new Error("Opening lost");
        poses.push({mark:row.cyanMark+row.amberMark,tick:t,westClearanceMm:mm(margin)});
      }
      if(!box)continue;
      stats.intersections++;
      if(t>=trial.first)stats.afterOpening++;
      const oldHit=locker.some(tri=>tri.test(p,v)!==null);
      const hits=[];
      for(const {face,test} of rivet){
        const value=test(p,v);
        if(value!==null)hits.push({face,value});
      }
      if(oldHit)stats.lockerHits++;
      if(hits.length)stats.rivetHits++;
      if(oldHit)continue;
      hits.sort((a,b)=>a.value-b.value);
      const first=hits[0],last=hits.at(-1);
      if(hits.length){
        stats.rivetOnly++;
        changed.add(pair);
        const delta=Math.max(Math.abs(first.value-box.first),Math.abs(last.value-box.last));
        if(delta*Math.hypot(...v)<1e-8)stats.matchingEnds++;
        else examples.push([pair,t,"ends",box.faces]);
      }else{
        stats.remaining++;
        stats.remainingFaces[box.faces]=(stats.remainingFaces[box.faces]??0)+1;
        if(examples.length<6)examples.push([pair,t,"miss",box.faces]);
      }
      if(box.faces.includes("north")){
        const entry=point(p,v,box.first),exit=point(p,v,box.last);
        if(entry[1]!==1.21||exit[1]!==1.21)throw new Error("North shot height changed");
        north.push([row.cyan,row.amber,row.cyanMark,t,metres(entry[0]),metres(entry[2]),
          metres(exit[0]),metres(exit[2]),mm((box.last-box.first)*Math.hypot(...v)),first?.face,last?.face]);
      }
      if(row.cyan===2&&row.amber===2&&t===36){
        const entry={mark:row.cyanMark+row.amberMark,tick:t,lockerHit:oldHit,rivetHit:!!hits.length};
        if(hits.length)Object.assign(entry,{cyanFace:first.face,amberFace:last.face,
          cyanXYZ:point(p,v,first.value).map(metres),amberXYZ:point(p,v,last.value).map(metres)});
        poses.push(entry);
      }
    }
  }
  return {...stats,assignmentsWithNewHits:changed.size,examples,poses,north};
}
console.log(JSON.stringify({moving:sweep(false),held:sweep(true)}));
