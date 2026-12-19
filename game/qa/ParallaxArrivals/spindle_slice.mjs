// Use the published scene so the cut follows the actual fittings and rotation.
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
    return x>=0&&y>=0&&x+y<=area;
  };
}

const {x,z,h,w,d}=line.cover[1];
const box=[[x-w/2,x+w/2],[0,h],[z-d/2,z+d/2]];
const sides=[["west","east"],["floor","top"],["south","north"]];

function facePair(p,dir) {
  const faces=[];
  for(const [axis,ends] of box.entries()) {
    if(!dir[axis])continue;
    for(const [i,limit] of ends.entries()){
      const t=(limit-p[axis])/dir[axis];
      if(t<0||t>1)continue;
      if(box.every(([lo,hi],j)=>p[j]+t*dir[j]>=lo-1e-9&&p[j]+t*dir[j]<=hi+1e-9))
        faces.push(sides[axis][i]);
    }
  }
  if(faces.length!==2)throw new Error("Expected two physical receiver faces");
  return faces.sort().join("/");
}

function sweep(held,tracks,contacts) {
  const torso=([x,,z,,y])=>[x,y,z];
  const rows={samples:0,clear:0,levelClear:0,clearHits:0,blocked:0,receiverHits:0,guardHits:0,
    guardOnly:0,unmatched:0,unmatchedByFaces:{}};
  const pairs=new Set(),assignments=new Set();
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
        const key=facePair(p,dir);
        rows.unmatchedByFaces[key]=(rows.unmatchedByFaces[key]??0)+1;
      }
    }
  }
  return {...rows,pairsWithNewHits:pairs.size,assignmentsWithNewHits:assignments.size};
}

const compare=process.argv.includes("--sweep"), housing=[], fender=[];

function slice({mesh:id,position:[px,py,pz],scale:[sx,sy,sz],rotationY},height) {
  const mesh=scene.meshes.find(m=>m.id===id);
  const c=Math.cos(rotationY),s=Math.sin(rotationY);
  const points=mesh.vertices.map(([x,y,z])=>[px+c*x*sx+s*z*sz,py+sy*y,pz-s*x*sx+c*z*sz]);
  if(compare&&(id==="frontline-foundry"||id==="spindle-fender")){
    const tests=id==="frontline-foundry"?housing:fender;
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
    if(inst.mesh==="frontline-foundry")receiver.push(edge);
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
  result.sweep={moving:sweep(false,tracks,contacts),held:sweep(true,tracks,contacts)};
}
console.log(JSON.stringify(result));
