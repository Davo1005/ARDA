// Use the published scene so the cut follows the actual fittings and rotation.
import {centreCheck} from "./spindle_centre.mjs";
import {gunzipSync} from "node:zlib";
import {readFileSync} from "node:fs";
import {pathToFileURL} from "node:url";

const root=pathToFileURL(process.argv[2]+"/wwwroot/assets/");
const json=async file=>(await import(new URL(file,root),{with:{type:"json"}})).default;
const {dressSector}=await import(new URL("frontline-art.js",root));
const {worldScene}=await import(new URL("worlds/cape-town/scene.js",root));
const world="cape-town", map=await json("maps/cape-town.json"), line=(await json("frontlines.json"))[world];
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

const {x,z,h,w,d}=line.cover[1];
const box=[[x-w/2,x+w/2],[0,h],[z-d/2,z+d/2]];
const sides=[["west","east"],["floor","top"],["south","north"]];

function crossings(p,dir) {
  const faces=[],fractions=[];
  for(const [axis,ends] of box.entries()) {
    if(!dir[axis])continue;
    for(const [i,limit] of ends.entries()){
      const t=(limit-p[axis])/dir[axis];
      if(t<0||t>1)continue;
      if(box.every(([lo,hi],j)=>p[j]+t*dir[j]>=lo-1e-9&&p[j]+t*dir[j]<=hi+1e-9))
        {faces.push(sides[axis][i]);fractions.push(t);}
    }
  }
  if(faces.length!==2)throw new Error("Expected two physical receiver faces");
  return {key:faces.sort().join("/"),fractions:fractions.sort((a,b)=>a-b)};
}

function sweep(held,tracks,contacts) {
  const torso=([x,,z,,y])=>[x,y,z];
  const rows={samples:0,clear:0,levelClear:0,clearHits:0,blocked:0,receiverHits:0,guardHits:0,
    guardOnly:0,unmatched:0,unmatchedByFaces:{}};
  const pairs=new Set(),assignments=new Set();
  const patch={fixed:0,raised:0,top:0,missing:0,clearHits:0,examples:[],runs:{}};
  const include=(trial,t)=>{
    const ranges=patch.runs[trial]??=[];
    const last=ranges.at(-1);
    if(last&&last[1]+1===t)last[1]=t;
    else ranges.push([t,t]);
  };
  for(const row of contacts) {
    const cyan=tracks["c"+row.cyan+"-"+row.cyanMark], amber=tracks["a"+row.amber+"-"+row.amberMark];
    const trial=held?row.stopped:row;
    for(let t=trial.first;t<=row.throughTick;t++){
      const p=torso(cyan[held?Math.min(t,row.cyanDeckTick):t]);
      const q=torso(amber[held?Math.min(t,row.amberDeckTick):t]),dir=sub(q,p);
      const oldHit=housing.some(test=>test(p,dir)),newHit=fender.some(test=>test(p,dir));
      rows.samples++;
      if(trial.cyanToAmber.some(([start,end])=>start<=t&&t<=end)){
        rows.clear++;
        if(p[1]===height&&q[1]===height)rows.levelClear++;
        if(oldHit||newHit)rows.clearHits++;
        // Containment was checked against the same receiver that the native
        // perspective tests clip against. No clear segment can touch it.
        if(extended&&intersectsBox(p,dir))throw new Error("Unexpected clear line through block 84");
        continue;
      }
      rows.blocked++;
      if(oldHit)rows.receiverHits++;
      if(newHit)rows.guardHits++;
      if(oldHit)continue;
      if(newHit){
        rows.guardOnly++;
        const pair=row.cyan+"/"+row.amber;
        pairs.add(pair);
        assignments.add(pair+row.cyanMark);
      }else{
        rows.unmatched++;
        const {key,fractions}=crossings(p,dir);
        if(extended){
          const raw=fractions.map(k=>p.map((n,i)=>n+k*dir[i]));
          const raised=raw.some(point=>point[1]>height+1e-9);
          if(raised)patch.raised++;
          if(key.includes("top"))patch.top++;
          const trial="C"+row.cyan+"/A"+row.amber+" "+row.cyanMark+row.amberMark;
          if(raised||row.cyan===2&&row.amber===8)include(trial,t);
          const hits=shoulder.map(test=>test(p,dir)).filter(t=>t!==false);
          if(hits.length){
            if(!fractions.every(k=>hits.some(h=>Math.abs(h-k)*Math.hypot(...dir)<1e-8)))
              throw new Error("Incomplete shoulder contact "+trial+" at "+t);
            patch.fixed++;
          }else patch.missing++;
          if(!held&&((row.cyan===2&&row.amber===8&&[399,448,537,540].includes(t))||
              raised&&[619,627,629,630,638,639,641,649].includes(t))){
            patch.examples.push([trial,t,key,...raw.map(point=>point.map(n=>Number(n.toFixed(9))))]);
          }
        }
        rows.unmatchedByFaces[key]=(rows.unmatchedByFaces[key]??0)+1;
      }
    }
  }
  if(extended)rows.shoulder=patch;
  return {...rows,pairsWithNewHits:pairs.size,assignmentsWithNewHits:assignments.size};
}

function intersectsBox(p,v){
  let start=0,end=1;
  for(let i=0;i<3;i++){
    const [lo,hi]=box[i];
    if(!v[i]){
      if(p[i]<lo||p[i]>hi)return false;
      continue;
    }
    const a=(lo-p[i])/v[i],b=(hi-p[i])/v[i];
    start=Math.max(start,Math.min(a,b));
    end=Math.min(end,Math.max(a,b));
    if(start>end)return false;
  }
  return true;
}

const compare=process.argv.includes("--sweep"), extended=process.argv.includes("--breakline");
const housing=[], fender=[], shoulder=[];

function slice({mesh:id,position:[px,py,pz],scale:[sx,sy,sz],rotationY},height) {
  const mesh=scene.meshes.find(m=>m.id===id);
  const c=Math.cos(rotationY),s=Math.sin(rotationY);
  const points=mesh.vertices.map(([x,y,z])=>[px+c*x*sx+s*z*sz,py+sy*y,pz-s*x*sx+c*z*sz]);
  if(extended&&id==="spindle-breakline"){
    if(!mesh.decoration||shoulder.length||points.some(p=>box.some(([lo,hi],k)=>p[k]<lo-1e-9||p[k]>hi+1e-9)))
      throw new Error("Expected one shoulder inside the receiver");
  }
  if(compare&&(id==="frontline-foundry"||id==="spindle-fender"||extended&&id==="spindle-breakline")){
    const tests=id==="frontline-foundry"?housing:id==="spindle-fender"?fender:shoulder;
    for(const {indices} of mesh.faces){
      for(let i=2;i<indices.length;i++)
        tests.push(triangle(points[indices[0]],points[indices[i-1]],points[indices[i]]));
    }
  }
  if(id==="spindle-fender"){
    if(!mesh.decoration||guard.bounds)throw new Error("Expected a single decorative guard");
    guard.bounds=[0,1,2].map(k=>{
      const values=points.map(p=>p[k]);
      return [Math.min(...values),Math.max(...values)];
    });
  }
  return mesh.faces.flatMap(({indices},face)=>{
    const ends=[];
    for(const [i,index] of indices.entries()) {
      const [x,y,z]=points[index], [xx,yy,zz]=points[indices[(i+1)%indices.length]];
      if((y>height)===(yy>height))continue;
      const t=(height-y)/(yy-y);
      ends.push([x+t*(xx-x),z+t*(zz-z)]);
    }
    if(!ends.length)return [];
    if(ends.length!==2)throw new Error("Ambiguous cut "+id+"/"+face);
    return [[face,...ends]];
  });
}

const contact=JSON.parse(readFileSync(process.argv[3],"utf8"));
const {cyan:c,amber:a}=contact.assignments.find(({samples:[{cyan,amber}]})=>
  cyan.seat===5&&amber.seat===5).samples[97];
const height=c.torsoY;
const shutter=[], receiver=[], guard={edges:[]}, otherHits=[];
const gap=([x,z])=>x-(c.x+(a.x-c.x)*(z-c.z)/(a.z-c.z));
for(const inst of scene.instances) {
  for(const edge of slice(inst,height)) {
    const [face,p,q]=edge;
    if(inst.mesh==="frontline-foundry"||extended&&inst.mesh==="spindle-breakline")receiver.push(edge);
    if(inst.mesh==="spindle-fender")guard.edges.push(edge);
    if(inst.mesh==="cape-auction-hall-fittings"&&[p,q].every(([x,z])=>x>=7.25&&z>=5&&z<7.1)){
      shutter.push(edge);
      continue;
    }
    const u=gap(p), v=gap(q);
    if(u*v>0||u===v)continue;
    const z=p[1]+(q[1]-p[1])*u/(u-v);
    if(z>c.z&&z<a.z)otherHits.push([inst.mesh,face,Number(z.toFixed(6))]);
  }
}
const result={height,shutter,receiver,guard,otherHits};
if(compare){
  const prefix=process.argv[3].replace(/-contact\.json$/,"");
  const {tracks}=JSON.parse(gunzipSync(readFileSync(prefix+"-tracks.json.gz")));
  const {contacts}=JSON.parse(readFileSync(prefix+"-openings.json","utf8"));
  if(process.argv.includes("--gullwing")){
    const parked=JSON.parse(readFileSync(prefix+"-parked.json","utf8"));
    result.centre=centreCheck(scene,triangle,tracks,contacts,contact,parked);
  }
  result.sweep={moving:sweep(false,tracks,contacts),held:sweep(true,tracks,contacts)};
}
console.log(JSON.stringify(result));
