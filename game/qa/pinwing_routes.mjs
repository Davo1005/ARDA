/** Native 60 Hz and displayed 20 Hz-root interpolation. No browser or runtime writes. */
import assert from 'node:assert/strict';
import {registerHooks} from 'node:module';
import {readFileSync,writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
const [web,dir,output]=process.argv.slice(2);
const file=p=>pathToFileURL(resolve(web,p));
const render=file("world-renderer.js");
const outfit=file("assets/worlds/tokyo/pinwing.js");
const hook=registerHooks({load(url,ctx,next) {
  const result=next(url,ctx);
  if (url!==render.href) return result;
  return {...result,source:Buffer.from(result.source).toString()+
    '\nexport const harness={rigFor,poseMatrices,transformPoint,getAvatarModel};\n'};
}});
const {harness:a}=await import(render);
hook.deregister();
const {marketMantle}=await import(outfit);
const {RivalMotion}=await import(file("rival-motion.js"));
const load=n=>JSON.parse(readFileSync(resolve(dir,n+".json")));
const doors=load('doors'),sprint=load('sprint');
assert.equal(doors.server,sprint.server);
assert.equal(doors.mapRevision,sprint.mapRevision);
const result={server:doors.server,mapRevision:doors.mapRevision,inputs:{},cases:{}};
for (const name of ["world-renderer.js","rival-motion.js","assets/worlds/tokyo/pinwing.js"]) {
  result.inputs[name]=createHash("sha256").update(readFileSync(file(name))).digest("hex");
}
function nearest(x,z){
  let best=Infinity,block=-1;
  const close=[];
  for (const [i,b] of sprint.blocks.entries()){
    const gap=Math.hypot(Math.max(0,Math.abs(b.x-x)-b.w/2),Math.max(0,Math.abs(b.z-z)-b.d/2));
    if(gap<best){best=gap;block=i}
    if(gap<1.5)close.push([i,b]);
  }
  return {best,block,close};
}
const cases=result.cases;
let lo=0,hi=.5;
for(let k=0;k<60;k++){
  const t=(lo+hi)/2;
  if(Math.PI*Math.cos(t*Math.PI)*(1-t)>Math.sin(t*Math.PI))lo=t;
  else hi=t;
}
const peak=result.peak=(1-lo)*Math.sin(Math.PI*lo);
const when=result.ageMs=240*lo;
const {LongHitReactions}=await import(file('long-hit-reaction.js'));
const {DeviceImpactReactions}=await import(file('device-impact-reactions.js'));
const guests=[{id:1,spawnSequence:1},{id:2,spawnSequence:1}];
const aHit=new LongHitReactions(),bHit=new DeviceImpactReactions();
aHit.observe(guests,-50);bHit.observe(guests,-50,[],1);
const hit={id:'1:1',sequence:1,pulseSequence:1,sourceId:1,targetId:2,sourceSpawnSequence:1,targetSpawnSequence:1,deviceKey:'compact-emitter',outcome:'hit'};
guests[0].lastLongUse=hit;
aHit.observe(guests,0);bHit.observe(guests,0,[hit],1);
assert(Math.abs(aHit.strength(2,when)-peak)<1e-12&&Math.abs(bHit.strength(guests[1],when)-peak)<1e-12);
// Narrow phase on a candidate overlap. Clip each fan triangle against the
// physical block, retaining contacts even if all vertices are outside.
function clip(pts,axis,edge,sign){
  const out=[];
  for(let i=0;i<pts.length;i++){
    const p=pts[i],q=pts[(i+1)%pts.length];
    const u=sign*(p[axis]-edge),v=sign*(q[axis]-edge);
    if(u>=0)out.push(p);
    if((u>=0)!==(v>=0))out.push(p.map((x,j)=>x+(q[j]-x)*u/(u-v)));
  }
  return out;
}
function intersect(mesh,matrix,block){
  let hits=0,inside=0;
  const points=mesh.vertices.map(p=>a.transformPoint(matrix,p));
  for(const face of mesh.faces){
    const ix=face.indices;
    for(let i=1;i+1<ix.length;i++){
      let t=[points[ix[0]],points[ix[i]],points[ix[i+1]]];
      for(const [axis,x,s] of [[0,block.x-block.w/2,1],[0,block.x+block.w/2,-1],
        [2,block.z-block.d/2,1],[2,block.z+block.d/2,-1],[1,0,1],[1,block.h,-1]]){
        t=clip(t,axis,x,s);
        if(!t.length)break;
      }
      if(t.length){
        hits++;
        for(const p of t)inside=Math.max(inside,Math.min(block.w/2-Math.abs(p[0]-block.x),
          block.d/2-Math.abs(p[2]-block.z),p[1],block.h-p[1]));
      }
    }
  }
  return {hits,inside};
}
for(const group of [doors,sprint])for(const h of group.human){
  const sprinting=group===sprint,kind=sprinting?'sprint':h.crouch?'crouch':'walk';
  for(const modelId of ['fitter','wayfinder','signal']){
    const player={id:1,spawnSequence:1,modelId,team:h.team,activeSlot:19,grounded:true,crouching:h.crouch,sprinting};
    const avatar=a.getAvatarModel(modelId,h.team);
    const torso=m=>m.parts.find(p=>p.id==='torso').mesh.vertices;
    const grown=marketMantle(avatar).parts.find(p=>p.id==='torso').mesh;
    const base=avatar.parts.find(p=>p.id==='torso').mesh;
    const mantle={vertices:grown.vertices,faces:grown.faces.slice(base.faces.length)};
    const local=torso(marketMantle(avatar)).slice(torso(avatar).length);
    const vertices=[...new Map(local.map(v=>[v.join(','),v])).values()];
    assert(vertices.length>0);
    const rig=a.rigFor(player,marketMantle);
    const joint=rig.joints.findIndex(j=>j.id==='torso');
    for(const leg of h.legs){
      let travel=0,prev=null;
      const motion=new RivalMotion();
      for(const frame of leg.frames){
        const time=frame.tick*1000/60;
        const step=prev?Math.hypot(frame.x-prev.x,frame.z-prev.z):0;
        travel+=step;
        const root={...player,...frame};
        if((frame.tick-1)%3===0)motion.observe(root,time);
        const native={...root,walkPhase:travel*2*Math.PI/2.4,walkAmount:Math.min(1,step*60/6)};
        for(const peer of [native,motion.sample(time)]){
          const sampling=peer===native?'native':'presented';
          const {best,block,close}=nearest(peer.x,peer.z);
          for(const hit of [0,peak,1]){
            const key=[kind,sampling,hit===1?'stressOnly':hit?'peakHit':'ordinary'].join('/');
            const c=cases[key]??={poses:0,vertices:0,overRadius:0,withinWallBound:0,maxR:0,minimum:Infinity,
                                    wallBoxMinimum:Infinity,overlap:0,intersections:[]};
            const matrix=a.poseMatrices({...peer,longHitStrength:hit},time,rig,()=>0)[joint];
            let r=0,x0=Infinity,x1=-Infinity,z0=Infinity,z1=-Infinity,y0=Infinity;
            for(const point of vertices){
              const [x,y,z]=a.transformPoint(matrix,point);
              x0=Math.min(x,x0);x1=Math.max(x,x1);
              z0=Math.min(z,z0);z1=Math.max(z,z1);y0=Math.min(y,y0);
              r=Math.max(r,Math.hypot(x-peer.x,z-peer.z));
            }
            const info={modelId,team:h.team,reverse:leg.reverse,tick:frame.tick,x:peer.x,z:peer.z};
            for (const [i,b] of close) {
              const gap=Math.max(b.x-b.w/2-x1,x0-b.x-b.w/2,b.z-b.d/2-z1,z0-b.z-b.d/2,y0-b.h);
              if(gap<=0){
                c.overlap++;
                const contact=intersect(mantle,matrix,b);
                if(contact.hits)c.intersections.push({...info,block:i,...contact});
              }
              if(gap<c.wallBoxMinimum){c.wallBoxMinimum=gap;c.box={...info,block:i,x0,x1,z0,z1,y0}}
            }
            c.poses++; c.vertices+=vertices.length;
            if(r>.45)c.overRadius++;
            if(best<=r)c.withinWallBound++;
            if(r>c.maxR){c.maxR=r;c.widest=info}
            if(best-r<c.minimum){c.minimum=best-r;c.nearest={...info,block}}
          }
        }
        prev=frame;
      }
    }
  }
}
for(const [key,c] of Object.entries(cases)){
  console.log(key,c.poses,c.overRadius,c.maxR.toFixed(5),c.minimum.toFixed(5));
  console.log(c.overlap,c.wallBoxMinimum,c.box.block,c.intersections.length,Math.max(0,...c.intersections.map(r=>r.inside)));
  assert(c.poses>0 && c.maxR>.3 && c.maxR<1);
  if(key.endsWith('ordinary')) assert(c.minimum>0 && c.overlap===0 && c.maxR<.45);
  if(key.endsWith('peakHit')) assert(c.overlap===0);
}
writeFileSync(output,JSON.stringify(result,null,2)+'\n');
