import {indexScene} from './ParallaxArrivals/scene_segments.mjs';
import {registerHooks} from 'node:module';
import {createHash} from 'node:crypto';
import {readFileSync,writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {gunzipSync} from 'node:zlib';
import assert from 'node:assert/strict';
const [game,out]=process.argv.slice(2);
const file=p=>pathToFileURL(resolve(game,'wwwroot',p));
const renderer=file('world-renderer.js');
const hook=registerHooks({load(url,ctx,next){
 const r=next(url,ctx);
 if(url!==renderer.href)return r;
 return {...r,source:Buffer.from(r.source).toString()+'\nexport {rigFor,poseMatrices,transformPoint,getAvatarModel};\n'};
}});
const {rigFor,poseMatrices,transformPoint,getAvatarModel}=await import(renderer);
hook.deregister();
const {worldScene}=await import(file('assets/worlds/tokyo/scene.js'));
const {dressSector}=await import(file('assets/frontline-art.js'));
const json=p=>JSON.parse(readFileSync(file('assets/'+p)));
const map=json('maps/tokyo.json'),sector=json('frontlines.json').tokyo;
const scene=dressSector(worldScene,{...map,world:'tokyo',blocks:[...map.blocks,...sector.cover],
  walkSurfaces:[...(map.walkSurfaces??[]),...sector.walkSurfaces]});
const idx=indexScene(scene);
const digest=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
const counter=scene.meshes.find(m=>m.id==='shutterfin-counter');
const physical=map.blocks.find(b=>b.id==='lantern-court-counter');
const end=Math.max(...counter.vertices.map(v=>v[0]));
const gap=physical.x+physical.w/2-end;
assert(Math.abs(gap-.31)<1e-8);
const market={end,gap,physical,shape:digest(counter),source:digest(map),east:map.blocks[88]};
const sites=JSON.parse(gunzipSync(readFileSync(new URL('../verification/arda-worlds/nutfall/checks/coil.json.gz',import.meta.url)))).traces;
const controls={},open={direct:0,gapOffset:0,doorOffset:0},blocked=[],counterControls={};
for(const [k,{group,native:n}] of Object.entries(sites)){
 if(group==='counter'){
   const contact=idx.cast(n.source,n.source.map((v,i)=>v+n.entry*n.ray[i]))[0];
   counterControls[k]=contact?[contact[0],contact[2],...contact.slice(3)]:null;
 }
 if(!Object.hasOwn(open,group))continue;
 open[group]++;
 const ray=(p,d,length)=>idx.cast(p,p.map((v,i)=>v+length*d[i]))[0];
 const hit=ray(n.source,n.ray,n.entry);
 if(hit||n.recipient!==n.target)blocked.push([k,hit??null]);
 if(group==='doorOffset'){
    const eye=n.source.slice();eye[1]+=.08;
    controls[k]={shot:ray(n.source,n.ray,8),eye:ray(eye,[n.ray[0],0,n.ray[2]],8)};
 }
}
console.log(idx.count,open,blocked.length);
const edges=[];
for(const team of ['amber','cyan'])for(const modelId of ['wayfinder','signal','fitter']){
 const base=getAvatarModel(modelId,team);
 const joint=m=>m.parts.find(x=>x.id==='torso').mesh;
 const start=joint(base).vertices.length;
 const mantle=joint(worldScene.crewOutfit(base)).vertices.slice(start);
 const player={id:1,team,modelId,spawnSequence:1,activeSlot:19,x:53.075,y:0,z:-5.05,
     yaw:Math.PI*1.5,crouching:true,grounded:true,sprinting:false};
 const rig=rigFor(player,worldScene.crewOutfit);
 const j=rig.joints.findIndex(p=>p.id==='torso');
 for(let phase=-1;phase<8;phase++){
  const pose={...player,walkPhase:Math.max(0,phase)*Math.PI/4,walkAmount:phase<0?0:1};
  const matrix=poseMatrices(pose,4500,rig,()=>0)[j];
  const points=mantle.map(p=>transformPoint(matrix,p));
  const leading=points.sort((a,b)=>(b[2]+5.05)/(b[0]-48.75)-(a[2]+5.05)/(a[0]-48.75))[0];
  const zAt=(x)=>-5.05+(leading[2]+5.05)*(x-48.75)/(leading[0]-48.75);
  const [sc,cc]=[1.33,.95].map(y=>idx.cast([48.75,y,-5.05],leading));
  const axialMm=1000*(.34*(leading[0]-48.75)/(leading[2]+5.05)+48.75-52.01);
  const row={phase,team,modelId,leading,axialMm,wallInsetMm:1000*(-4.71-zAt(52.01)),
     capInsetMm:1000*(-4.695-zAt(51.955)),sc,cc};
  edges.push(row);
 }
}
console.log('Blocked leading vertices SC, CC',edges.filter(r=>r.sc.length).length,edges.filter(r=>r.cc.length).length);
// Use the recorded native entry when available. The wider controls store
// direction offsets and shot outcomes, so reconstruct the cylinder crossing.
const room=JSON.parse(gunzipSync(readFileSync(new URL('../verification/arda-worlds/pinwing/motion/room.json.gz',import.meta.url))));
const states={};
for(const [key,row] of Object.entries(room.rows))states[key.slice(0,key.lastIndexOf('/'))]=row;
const sweep={},totals={native:0,rebuilt:0,edge:0,hits:0,hitMesh:0,stopped:0,openGap:0};
// Analytical controls before the iron is built. Origins are at the west/north
// lip of the original jamb. Distances and strap heights here are in metres.
function overlap(point,ray,end,x0,x1,y0,y1,z0,z1){
 let near=0,far=end;
 const bottom=[x0,y0,z0],top=[x1,y1,z1];
 for(let k=0;k<3;k++){
   if(!ray[k]){
     if(point[k]<bottom[k]||point[k]>top[k])return null;
     continue;
   }
   const a=(bottom[k]-point[k])/ray[k],b=(top[k]-point[k])/ray[k];
   near=Math.max(near,Math.min(a,b));far=Math.min(far,Math.max(a,b));
   if(near>far)return null;
 }
 return point[1]+near*ray[1];
}
const options=[
 [[.859,.881],[.944,.966],[1.152,1.174],[1.239,1.261]],
 [[.859,.881],[.944,.966],[1.152,1.174],[1.239,1.261]],
 [[.862,.878],[.952,.968],[1.152,1.168],[1.242,1.258]],
 [[.86,.88],[.95,.97],[1.15,1.17],[1.24,1.26]],
 [[.868,.872],[.959,.966],[1.154,1.162],[1.248,1.252]],
 [[.869,.871],[.9593,.9657],[1.1544,1.1607],[1.249,1.251]]
].map((heights,i)=>({heights,end:i===0?52.19:52.02,newStops:0,gapsClosed:0,eyes:0,SC:0,CC:0,miss:{}}));
function strap(option,p,ray,limit){
 return option.heights.some(([min,max])=>overlap(p,ray,limit,52.01,option.end,min,max,-4.764,-4.71)!==null);
}
for(const o of options)for(const row of edges)for(const [stance,eye] of [['SC',1.33],['CC',.95]]){
 const p=[48.75,eye,-5.05];
 if(strap(o,p,row.leading.map((x,i)=>x-p[i]),1)){o.eyes++;o[stance]++;}
}
const heights={SS:[],SC:[],CS:[],CC:[]};
for(const [state,codes] of Object.entries(room.sweeps)){
 const {source,goal}=states[state];
 const dx=goal[0]-source[0],dz=goal[2]-source[2],span=Math.hypot(dx,dz);
 let sequence='';
 for(let i=0;i<room.offsets.length;i++){
   const direct=room.rows[state+'/'+i],side=room.offsets[i];
   // At a floating-point tangent some nominal projections have no entry.
   if(Math.abs(side)===room.radius&&!direct&&codes[i]!== '*'){totals.edge++;sequence+='?';continue;}
   const angle=Math.atan2(dx,dz)+(i<17?Math.atan2(side,span):Math.asin(side/span));
   const x=Math.sin(angle),z=Math.cos(angle),along=dx*x+dz*z,off=dx*z-dz*x;
   const entry=direct?.entry??(along-Math.sqrt(Math.max(0,room.radius**2-off**2)));
   const ray=direct?.ray??[x,(goal[1]-source[1])/along,z];
   totals[direct?'native':'rebuilt']++;
   const contact=idx.cast(source,source.map((v,k)=>v+ray[k]*entry))[0];
   if(!contact){
      const stance=state.split('/')[3];
      const y=overlap(source,ray,entry,52.01,52.19,0,1.28,-9.85,-4.71);
      if(codes[i]!=='*')heights[stance].push(y);
      for(const o of options){
        if(strap(o,source,ray,entry)){
          if(codes[i]==='*')o.newStops++;
          else o.gapsClosed++;
        }else if(codes[i]!=='*')o.miss[stance]=(o.miss[stance]??0)+1;
      }
   }
   if(codes[i]==='*'){
     totals.hits++;
     if(contact)totals.hitMesh++;
     sequence+=contact?'X':'+';
   }else{
     totals.stopped++;
     if(!contact)totals.openGap++;
     sequence+=contact?'#':'-';
   }
 }
 sweep[state]=sequence;
}
console.log(totals);
const bounds=Object.fromEntries(Object.entries(heights).map(([k,h])=>[k,h.length?[Math.min(...h),Math.max(...h)]:[]]));
console.log(bounds,JSON.stringify(options));
assert.equal(blocked.length,0);
assert.equal(open.direct+open.gapOffset,508);
assert.equal(open.doorOffset,38);
writeFileSync(out,JSON.stringify({open,blocked,controls,edges,triangles:idx.count,counterControls,market,sweep,totals,options,bounds}));
