// Run RosevaultArrivals/run.py before PUB OUT Rivet first.
// node rosevault_relay.mjs PUB OUT/sealed/before-rosevault OUT/sealed/rosevault-relay.json
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {readFileSync,writeFileSync} from "node:fs";
import {pathToFileURL} from "node:url";
import {gunzipSync} from "node:zlib";

const [pub,prefix,output]=process.argv.slice(2);
const read=file=>JSON.parse(readFileSync(file));
const sha=file=>createHash("sha256").update(readFileSync(file)).digest("hex");
const run=read(prefix+".json"), opening=read(prefix+"-openings.json"), returns=read(prefix+"-returns.json");
const tracks=JSON.parse(gunzipSync(readFileSync(prefix+"-tracks.json.gz")));
const root=pathToFileURL(pub+"/wwwroot/assets/");
const mapFile=new URL("maps/yerevan.json",root), map=read(mapFile), world=map.key;
const line=read(new URL("frontlines.json",root))[world], blocks=[...map.blocks,...line.cover];
assert.equal(returns.mapSha256,sha(mapFile));
assert.equal(run.serverSha256,sha(pub+"/PrismYard.Server.dll"));
for(const item of [opening,tracks,returns]){
  assert.equal(item.serverSha256,run.serverSha256);
  assert.equal(item.mapRevision??item.revision,run.mapRevision);
}
assert.equal(opening.contacts.length,128);
assert(returns.views.length===4&&returns.views.every(row=>row.sight.every(ray=>ray.clear)));

const {dressSector}=await import(new URL("frontline-art.js",root));
const {worldScene}=await import(new URL("worlds/yerevan/scene.js",root));
const scene=dressSector(worldScene,{...map,world,blocks,walkSurfaces:[...map.walkSurfaces,...line.walkSurfaces]});
const sub=(a,b)=>a.map((n,i)=>n-b[i]);
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];

// Double-sided static triangles crossing the selected level torso plane.
const y=1.21, triangles=[];
for(const {mesh,position:[tx,ty,tz],rotationY,scale:[sx,sy,sz]} of scene.instances){
  const shape=scene.meshes.find(m=>m.id===mesh), c=Math.cos(rotationY),s=Math.sin(rotationY);
  const points=shape.vertices.map(([x,h,z])=>[tx+c*x*sx+s*z*sz,ty+sy*h,tz-s*x*sx+c*z*sz]);
  shape.faces.forEach(({indices},face)=>{
    for(let i=2;i<indices.length;i++){
      const [a,b,c]=[indices[0],indices[i-1],indices[i]].map(k=>points[k]);
      if(y<Math.min(a[1],b[1],c[1])||y>Math.max(a[1],b[1],c[1]))continue;
      triangles.push({a,e:sub(b,a),f:sub(c,a),id:mesh+"#"+face});
    }
  });
}
function hits(p,v,{a,e,f}){
  const h=cross(v,f),det=dot(e,h);
  if(Math.abs(det)<1e-12)return false;
  const s=sub(p,a),u=dot(s,h)/det;
  if(u<0||u>1)return false;
  const r=cross(s,e),w=dot(v,r)/det,t=dot(f,r)/det;
  return w>=0&&u+w<=1&&t>0&&t<1;
}

function measure(pair,block,ticks){
  const {x,z,w,d}=blocks[block],marks=pair.cyanMark+pair.amberMark;
  const at=(name,t)=>{
    const pose=tracks.paths.find(r=>r.name===name).samples[t];
    assert(pose[0]===t&&pose[2]===0);
    return [pose[1],y,pose[3]];
  };
  const samples=ticks.map(t=>{
    const p=at("c"+pair.cyan+"-"+marks[0],t),q=at("a"+pair.amber+"-"+marks[1],t),v=sub(q,p);
    assert(p[2]<z-d/2&&q[2]>z+d/2);
    const along=edge=>p[0]+(edge-p[2])*v[0]/v[2];
    const ends=[along(z-d/2),along(z+d/2)];
    const margin=Math.max(x-w/2-Math.max(...ends),Math.min(...ends)-x-w/2);
    const clear=pair.cyanToAmber.some(([a,b])=>t>=a&&t<=b);
    assert.equal(clear,margin>0);
    const faces=[...new Set(triangles.filter(tri=>hits(p,v,tri)).map(tri=>tri.id))];
    return [t,clear,Number((1000*margin).toFixed(4)),faces];
  });
  return {pair:"C"+pair.cyan+"/A"+pair.amber,marks,block,samples};
}
const edges=[];
for(const pair of opening.contacts){
  if(pair.cyan===3&&pair.amber===1){
    edges.push(measure(pair,90,[44,45,46,102,103,104,105,106]));
    edges.push(measure(pair,89,[53,54,55,96,97]));
  }
  if(pair.cyan===5&&pair.amber===3)edges.push(measure(pair,90,[147,148,149]));
}
assert.equal(edges.length,6);
const samples=edges.flatMap(r=>r.samples);
assert(samples.some(([,clear,,faces])=>!clear&&faces.length));
const report={release:run.release,mapRevision:run.mapRevision,serverSha256:run.serverSha256,
  tickRate:run.tickRate,torsoY:y,scenicChecks:returns.views.reduce((s,row)=>s+row.sight.length,0),
  note:"Signed X gap to the chosen block across its depth. Positive clears. Static geometry excludes players and camera interpolation.",
  fields:["tick","nativeClear","xGapMm","staticFaces"],edges,
  blockedWithoutFace:samples.filter(([,clear,,faces])=>!clear&&!faces.length).length,
  clearWithFace:samples.filter(([,clear,,faces])=>clear&&faces.length).length};
writeFileSync(output,JSON.stringify(report)+"\n");
console.log(report.release,samples.length,"samples,",report.blockedWithoutFace,"blocked without face,",report.clearWithFace,"clear with face");
