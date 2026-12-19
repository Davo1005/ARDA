// Run RosevaultArrivals/run.py before PUB OUT Rivet first.
// node rosevault_relay.mjs PUB OUT/sealed/before-rosevault OUT/sealed/rosevault-relay.json
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {readFileSync,writeFileSync} from "node:fs";
import {pathToFileURL} from "node:url";
import {gunzipSync} from "node:zlib";

const [pub,prefix,output]=process.argv.slice(2),waymark=process.argv.includes("--waymark");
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
const y=1.21, triangles=[], decoration=[], full=[];
for(const {mesh,position:[tx,ty,tz],rotationY,scale:[sx,sy,sz]} of scene.instances){
  const shape=scene.meshes.find(m=>m.id===mesh), c=Math.cos(rotationY),s=Math.sin(rotationY);
  const points=shape.vertices.map(([x,h,z])=>[tx+c*x*sx+s*z*sz,ty+sy*h,tz-s*x*sx+c*z*sz]);
  shape.faces.forEach(({indices},face)=>{
    for(let i=2;i<indices.length;i++){
      const [a,b,c]=[indices[0],indices[i-1],indices[i]].map(k=>points[k]);
      const added=mesh==="rosevault-bellflower"||mesh==="rosevault-calls"||mesh==="rosevault-waymark";
      const level=y>=Math.min(a[1],b[1],c[1])&&y<=Math.max(a[1],b[1],c[1]);

      const tri={a,e:sub(b,a),f:sub(c,a),id:mesh+"#"+face,mesh};
      if(added)decoration.push({...tri,vertices:[a,b,c]});
      if(level)triangles.push(tri);
      full.push(tri);
    }
  });
}
function hit(p,v,{a,e,f}){
  const h=cross(v,f),det=dot(e,h);
  if(Math.abs(det)<1e-12)return null;
  const s=sub(p,a),u=dot(s,h)/det;
  if(u<0||u>1)return null;
  const r=cross(s,e),w=dot(v,r)/det,t=dot(f,r)/det;
  return w>=0&&u+w<=1&&t>0&&t<1?t:null;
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
    const faces=[...new Set(triangles.filter(tri=>hit(p,v,tri)!==null).map(tri=>tri.id))];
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

function sweep(){
  const {trials,tracks:long,mapRevision,serverSha256}=JSON.parse(gunzipSync(readFileSync(prefix+"-extended.json.gz")));
  assert.equal(run.mapRevision,mapRevision);
  assert.equal(run.serverSha256,serverSha256);
  assert.equal(trials.length,128);
  const next=process.argv.indexOf("--next"), indices=next<0&&!waymark?[89,90]:[89,90,86,87,88,91,92,93];
  const boxes=indices.map(i=>{
    const {x,z,w,d,h}=blocks[i];
    return [[x-w/2,x+w/2],[0,h],[z-d/2,z+d/2]];
  });
  const repairs=["rosevault-bellflower","rosevault-calls"], strips=indices.map(()=>[]);
  const bodies=indices.map(ix=>full.filter(t=>t.mesh==="frontline-screen-"+(ix-86)));
  // Each new triangle must fit inside its native solid, including
  // non-level faces. A segment missing those solids cannot touch any new surface.
  for(const tri of decoration){
    const ix=boxes.findIndex(box=>box.every(([lo,hi],k)=>tri.vertices.every(p=>p[k]>=lo-1e-9&&p[k]<=hi+1e-9)));
    const valid=repairs.includes(tri.mesh)?[89,90]:[86,88,92,93];
    assert(valid.includes(indices[ix]),"New geometry outside original panels on "+tri.id);
    strips[ix].push(tri);
  }
  const prev=triangles.filter(t=>!repairs.includes(t.mesh)&&t.mesh!=="rosevault-waymark");
  const prior=full.filter(t=>t.mesh!=="rosevault-waymark");
  const level=triangles.filter(t=>t.mesh!=="rosevault-waymark");
  function clip(p,v,box){
    let from=0,to=1;
    for(let k=0;k<3;k++){
      const [lo,hi]=box[k];
      if(!v[k]){
        if(p[k]<lo||p[k]>hi)return;
        continue;
      }
      const a=(lo-p[k])/v[k],b=(hi-p[k])/v[k];
      from=Math.max(from,Math.min(a,b));
      to=Math.min(to,Math.max(a,b));
      if(from>to)return;
    }
    return [from,to];
  }
  function policy(held){
    let rays=0,clear=0,splits=0,changed=0;
    const panels=boxes.map((_,i)=>({index:indices[i],crossings:0,bodyHits:0,otherGeometry:0,gaps:0,aligned:0,remaining:0}));
    const residuals=indices.map(index=>({index,crossings:0,gaps:0,noStaticFace:0,maxInsetMm:0,maxY:0})),endpoints=[];
    for(const [idx,row] of opening.contacts.entries()){
      const trial=trials[idx];
      for(const key of ["cyan","amber","cyanMark","amberMark"])assert.equal(trial[key],row[key]);
      assert.deepEqual(trial.moving,row.cyanToAmber);
      assert.deepEqual(trial.moving,row.amberToCyan);
      const windows=held?trial.held:trial.moving;
      if(windows.length>1)splits++;
      if(JSON.stringify(windows)!==JSON.stringify(row.cyanToAmber))changed++;
      const c=long["c"+row.cyan+"-"+row.cyanMark],a=long["a"+row.amber+"-"+row.amberMark];
      const ray=([x,,z,torso])=>[x,torso,z];
      for(let t=0;t<=row.throughTick;t++){
        const p=ray(c[held?Math.min(t,row.cyanDeckTick):t]),q=ray(a[held?Math.min(t,row.amberDeckTick):t]),v=sub(q,p);
        const visible=windows.some(([s,e])=>s<=t&&t<=e);
        rays++;
        if(visible)clear++;
        for(const [i,box] of boxes.entries()){
          const chord=clip(p,v,box);
          if(!chord)continue;
          assert(!visible,"Clear centre line crosses cover");
          if(i>=2&&!waymark){
            const residual=residuals[i];
            residual.crossings++;
            if(bodies[i].some(tri=>hit(p,v,tri)!==null))continue;
            const ends=chord.map(k=>p.map((n,axis)=>n+k*v[axis]));
            const inset=Math.max(...ends.map(([x])=>Math.min(x-box[0][0],box[0][1]-x)));
            const other=(p[1]===y&&q[1]===y?triangles:full).some(tri=>hit(p,v,tri)!==null);
            residual.gaps++;
            if(!other)residual.noStaticFace++;
            residual.maxInsetMm=Math.max(residual.maxInsetMm,Number((inset*1000).toFixed(6)));
            residual.maxY=Math.max(residual.maxY,...ends.map(e=>e[1]));
            if(indices[i]===93&&((row.cyan===5&&row.amber===3&&t===109)||(row.cyan===1&&row.amber===4&&t===130))){
              endpoints.push({cyan:row.cyan,amber:row.amber,marks:row.cyanMark+row.amberMark,tick:t,
                ends,throughMm:Number(((chord[1]-chord[0])*Math.hypot(...v)*1000).toFixed(6)),other});
            }
            continue;
          }
          const panel=panels[i];
          panel.crossings++;
          if(bodies[i].some(tri=>hit(p,v,tri)!==null)){
            panel.bodyHits++;
            continue;
          }
          const flat=p[1]===y&&q[1]===y;
          assert(i>=2||flat,"Unexpected non-level original gap");
          panel.gaps++;
          if((i<2?prev:flat?level:prior).some(tri=>hit(p,v,tri)!==null))panel.otherGeometry++;
          const sides=strips[i].map(tri=>hit(p,v,tri)).filter(h=>h!==null);
          if(!sides.length)panel.remaining++;
          else{
            assert(chord.every(k=>sides.some(h=>Math.abs(k-h)*Math.hypot(...v)<1e-8)),"Edge contact differs");
            panel.aligned++;
          }
        }
      }
    }
    return {rays,clear,splits,changed,panels:waymark?panels:panels.slice(0,2),residual:residuals.slice(2),endpoints};
  }
  const moving=policy(false),held=policy(true);
  if(next>=0){
    assert.equal(moving.endpoints.length,4);
    assert.deepEqual(held.endpoints,moving.endpoints);
    const focus=opening.contacts.filter(row=>row.cyanMark==="A"&&
      ((row.cyan===5&&row.amber===3)||(row.cyan===1&&row.amber===4)));
    const detail={release:run.release,mapRevision,serverSha256,focusIndex:93,block:blocks[93],samplesPerPolicy:moving.rays,
      note:"Remaining platform screens, counted separately. Gaps are own-panel misses. NoStaticFace excludes segments touching any other static triangle. MaxInsetMm measures the deepest missed endpoint from its nearest X face.",
      moving:moving.residual,held:held.residual,examples:moving.endpoints,
      edges:focus.map(row=>measure(row,93,row.cyan===5?[108,109,110]:[129,130,131]))};
    writeFileSync(process.argv[next+1],JSON.stringify(detail)+"\n");
  }
  for(const row of [moving,held]){
    delete row.residual;
    delete row.endpoints;
  }
  return {triangles:(waymark?strips:strips.slice(0,2)).map(r=>r.length),moving,held};
}

// Record real three-dimensional segment ends, including the first deck entrant's
// raised torso. A panel can be behind a different blocker in either direction.
function panelEdges(){
  const cases={
    "c5-a3":[93,[108,109,110]],"c1-a4":[93,[129,130,131]],
    "c2-a8":[86,[276,277,278,279,292,293,294,295]],"c1-a2":[86,[106,107,108,109]],
    "c3-a5":[88,[30,31,32]],"c3-a6":[88,[34,35,36]],"c1-a7":[92,[0,1]],"c5-a7":[92,[0,1]]
  };
  const rows=[];
  for(const hold of [false,true]){
    const poses=read(prefix+(hold?"-panels-held.json":"-panels.json"));
    assert.equal(poses.mapRevision,run.mapRevision);
    assert.equal(poses.assignments.length,hold?2:16);
    for(const row of poses.assignments){
      const [index,ticks]=cases[row.pair], {x,z,w,d}=blocks[index];
      const samples=ticks.map(t=>{
        const {cyan:c,amber:a,cyanToAmber:ca,amberToCyan:ac}=row.samples[t];
        const p=[c.x,c.torsoY,c.z],q=[a.x,a.torsoY,a.z],v=sub(q,p);
        assert(p[2]<z-d/2&&q[2]>z+d/2);
        const along=edge=>p[0]+(edge-p[2])*v[0]/v[2];
        const ends=[along(z-d/2),along(z+d/2)];
        const margin=Math.max(x-w/2-Math.max(...ends),Math.min(...ends)-x-w/2);
        const checks=p[1]===y&&q[1]===y?triangles:full;
        const faces=checks.filter(tri=>hit(p,v,tri)!==null);
        const panel=faces.some(r=>r.mesh==="frontline-screen-"+(index-86));
        const trim=faces.some(r=>r.mesh==="rosevault-waymark");
        const first=dir=>dir.pulseHit?.faces[0]?.index??null;
        assert.equal(ca.torsoSight,ac.torsoSight);
        return [t,Number((margin*1000).toFixed(6)),first(ca),first(ac),panel,trim,faces.length>0];
      });
      rows.push({pair:row.pair,marks:row.cyanMark+row.amberMark,hold,index,samples});
    }
  }
  return rows;
}
if(process.argv.includes("--sweep"))report.sweep=sweep();
if(waymark)report.panelEdges=panelEdges();
writeFileSync(output,JSON.stringify(report)+"\n");
console.log(report.release,samples.length,"samples,",report.blockedWithoutFace,"blocked without face,",report.clearWithFace,"clear with face");
