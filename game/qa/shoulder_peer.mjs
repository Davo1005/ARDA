// Node 24. Pass --before for the Sightline player, --after for the corrected build.
import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {registerHooks} from 'node:module';
import {pathToFileURL} from 'node:url';
import {resolve} from 'node:path';
const [directory,output,mode]=process.argv.slice(2);
assert(directory && output && ['--before','--after'].includes(mode),'Supply player directory, output.json and --before or --after');
const baseline=mode==='--before';
const pkg=pathToFileURL(resolve(directory,'wwwroot')+'/');
const path=key=>new URL(key,pkg).href;
const hook=registerHooks({load(url,c,next){
  const m=next(url,c);
  if(url!==path("world-renderer.js"))return m;
  return {...m,source:Buffer.from(m.source).toString()+'\nexport {baseRigs,poseMatrices,transformPoint,rigFor,pulseRig,supportHandForSlot,attachEmitterToPalm};'};
}});
const {baseRigs,poseMatrices,transformPoint,rigFor,pulseRig,supportHandForSlot,attachEmitterToPalm,longEmitterTip}=await import(path('world-renderer.js'));
hook.deregister();
const {RemotePlayers}=await import(path("rival-motion.js"));
const {longLeftPalm}=await import(path("long-hand-pose.js"));
const {deviceTiles,isFirearm}=await import(path('assets/loadout/ui/device-tiles.js'));
const {gripCenterForSlot}=await import(path('remote-emitter.js'));
const {selectedProp,skinForPlayerDevice}=await import(path('loadout-model.js'));
const slots=deviceTiles.filter(d=>d.slot>=18);
const ground=()=>0;
const dist=(a,b)=>Math.hypot(...a.map((v,i)=>v-b[i]));

const {LongEmitterFeedback}=await import(path('long-emitter-feedback.js'));
const models=['fitter','signal','wayfinder'],teams=['cyan','amber'];
const stats={mode,models,teams,slots:slots.length,poseSamples:0,gloveIntersections:0,supportSamples:0,
  maxPalmGapM:0,maxJointGapM:{L:0,R:0},jointFailures:{},reloadChecks:0,latePackets:0};
assert.equal(slots.length,21);
const epsilon=.00001;
const origin=[0,0,0];
function actor(modelId,team,slot){
  return {id:'peer',modelId,team,activeSlot:slot,deviceKey:slots.find(d=>d.slot===slot).key,
    x:1,y:0,z:2,yaw:0,spawnSequence:3,pulseSequence:6,feedback:0,grounded:true,
    longAmmo:isFirearm(slot)?{reloading:false,reloadDurationMs:1200,reloadRemainingMs:0}:null};
}
const self={...actor('fitter','cyan',19),id:'me'};
function sample(peer,now,checkMesh){
  const slot=peer.activeSlot,rig=rigFor(peer),m=poseMatrices(peer,now,rig,ground);
  const index=key=>rig.joints.findIndex(j=>j.id===key);
  stats.poseSamples++;
  assert(m.every(matrix=>matrix.every(Number.isFinite)));
  assert.equal(Boolean(rig.longHands),Boolean(supportHandForSlot(slot)));
  const hand=m[index('handR')],tip=longEmitterTip(peer,now,ground);
  if(isFirearm(slot))assert.deepEqual(tip,transformPoint(hand,rig.weaponTip));
  else assert.equal(tip,null);
  if(checkMesh){
    // Intersect the actual compiled glove and weapon faces, independently of the authored sockets.
    assert(testContact(peer,rig,m).every(Boolean),peer.modelId+' '+slot+' detached glove');
    stats.gloveIntersections+=rig.longHands?2:1;
  }
  if(rig.longHands){
    const anchor=attachEmitterToPalm(slot,[supportHandForSlot(slot)])[0];
    const gap=dist(transformPoint(hand,anchor),transformPoint(m[index('handL')],longLeftPalm));
    stats.maxPalmGapM=Math.max(stats.maxPalmGapM,gap);
    stats.supportSamples++;
    assert(gap<epsilon);
  }
  // Check each endpoint against the NEXT pivot, not a shared grip transform.
  for(const side of ['L','R'])for(const [parent,child] of [['upperArm','forearm'],['forearm','hand']]){
    const j=index(child+side);
    const gap=dist(transformPoint(m[index(parent+side)],rig.joints[j].pivot),transformPoint(m[j],origin));
    stats.maxJointGapM[side]=Math.max(stats.maxJointGapM[side],gap);
    if(gap>epsilon){
      const key=[peer.modelId,slot,child+side].join('/');
      stats.jointFailures[key]=Math.max(stats.jointFailures[key]??0,gap);
    }
  }
  // Pose-only feedback rigs must retain the same animated wrist even for off-screen actors.
  const hidden=pulseRig(peer),pm=poseMatrices(peer,now,hidden,ground);
  assert.deepEqual(m[index('handR')],pm[hidden.joints.findIndex(j=>j.id==='handR')]);
  return m;
}
const sub=(a,b)=>a.map((v,i)=>v-b[i]);
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const cross=([x,y,z],[u,v,w])=>[y*w-z*v,z*u-x*w,x*v-y*u];
function pierces(a,b,[origin,v,w]){
  const edge=sub(v,origin),axis=sub(w,origin),dir=sub(b,a);
  const h=cross(dir,axis),det=dot(edge,h);
  if(Math.abs(det)<1e-14)return false;
  const s=sub(a,origin),u=dot(s,h)/det;
  if(u<0||u>1)return false;
  const q=cross(s,edge),z=dot(dir,q)/det,t=dot(axis,q)/det;
  return z>=0&&u+z<=1&&t>=0&&t<=1;
}
const cut=(tri,other)=>tri.some((p,i)=>pierces(p,tri[(i+1)%3],other));
function triangles(joint,m,faces){
 const vertices=joint.vertices.map(v=>transformPoint(m,v));
 return faces.flatMap(({indices})=>indices.slice(2).map((v,i)=>[vertices[indices[0]],vertices[indices[i+1]],vertices[v]]));
}
function contact(glove,weapon){
 const box=[0,1,2].map(i=>{const coords=glove.flat().map(v=>v[i]);return [Math.min(...coords),Math.max(...coords)]});
 const candidates=weapon.filter(tri=>box.every(([lo,hi],i)=>tri.some(v=>v[i]>=lo)&&tri.some(v=>v[i]<=hi)));
 return glove.some(t=>candidates.some(u=>cut(t,u)||cut(u,t)));
}
function testContact(p,rig,m){
 const count=selectedProp(p.activeSlot,skinForPlayerDevice(p)).mesh.faces.length;
 const index=key=>rig.joints.findIndex(j=>j.id===key),r=index('handR'),l=index('handL');
 const right=rig.joints[r],left=rig.joints[l];
 const mesh=triangles(right,m[r],right.faces.slice(-count));
 return [contact(triangles(right,m[r],right.faces.slice(0,-count)),mesh),
   !rig.longHands||contact(triangles(left,m[l],left.faces),mesh)];
}

for(const model of models)for(const team of teams){
  baseRigs.clear();
  for(const {slot} of slots){
    const motion=new RemotePlayers();
    const p=actor(model,team,slot),swap=actor(model,team,isFirearm(slot)?35:27);
    const reload={reloading:true,reloadDurationMs:1200,reloadRemainingMs:600};
    const updates=[
      [0,p],
      [50,{...p,x:1.42,isMoving:true,sprinting:true,yaw:.6}],
      [100,{...p,x:1.6,y:.48,grounded:false,yaw:1.2,isMoving:true}],
      [150,{...p,x:1.7,crouching:true,yaw:1.3,longAmmo:reload}],
      [158,{...swap,x:1.7,crouching:true,yaw:1.35}],
      [166,{...p,x:1.7,yaw:1.4}],
      [710,{...p,x:12,yaw:-3,activeSkinId:'mismatched-skin',deviceKey:swap.deviceKey}],
      [760,{...p,x:-9,yaw:3,spawnSequence:4}]
    ];
    for(const [i,[offset,state]] of updates.entries()){
      const time=1000+offset;
      motion.observe([self,state],self.id,time,[],'r');
      for(const dt of [0,7,25,49]){
        if(offset+dt>=updates[i+1]?.[0])continue;
        const now=time+dt,[peer]=motion.sample([state],now);
        assert.equal(peer.activeSlot,state.activeSlot);
        assert.deepEqual(peer.longAmmo,state.longAmmo);
        if(i>=6){
          assert.equal(peer.x,state.x);
          assert.equal(peer.catalogUsePulse,0);
          stats.latePackets++;
        }
        const m=sample(peer,now,i===0&&dt===0);
        if(i>=3&&i<=5){
          const neutral=poseMatrices({...peer,longAmmo:null},now,rigFor(peer),ground);
          if(i===3&&isFirearm(slot))assert.notDeepEqual(m,neutral);
          else assert.deepEqual(m,neutral);
          stats.reloadChecks++;
        }
      }
    }
  }
}

// Feed ordered packet pairs into the actual observer and tracer. Compare the first drawn
// tail vertex with the wrist rendered on that frame, then turn and swap without moving the tail.
const {MovementView}=await import(path('movement-view.js'));
const picture=()=>({camera:{x:0,z:-3},eye:1.5,yaw:0,width:640,height:360,focal:400});
stats.fire={samples:0,launchErrors:0,maxGapM:0,byAction:{},fallbacks:0,interruptions:0};
function shoot(model,team,slot,action,delay,changed=null){
  const motion=new RemotePlayers(),cues=[],movement=new MovementView();
  const feed=new LongEmitterFeedback((p,t)=>longEmitterTip(p,t,ground));
  movement.onPeers=(peers,t)=>feed.presentPeers(peers,t);
  function observe(peer,time){
    const state={phase:'playing',players:[self,peer],roundId:'r'};
    motion.observe(state.players,self.id,time,[],'r');
    feed.update(state,self.id,{play:name=>cues.push(name)},time);
  }
  const base=actor(model,team,slot);
  const fired={...base,pulseSequence:7,feedback:1,x:1.3,isMoving:true,
    lastLongUse:{sourceId:base.id,pulseSequence:7,slot,weaponId:base.deviceKey,
      outcome:'miss',x:3,y:1.2,z:23}};
  if(action==='turn')fired.yaw=Math.PI/2;
  if(action==='jump')Object.assign(fired,{grounded:false,y:.6,yaw:-1.2});
  if(action==='sprint')Object.assign(fired,{x:1.42,sprinting:true,yaw:.4});
  if(action==='crouch')Object.assign(fired,{x:1.1,crouching:true,yaw:1.1});
  if(action==='snap')Object.assign(fired,{x:7,yaw:-2});
  const now=5000;
  const prior=now-(action==='snap'?550:50);
  observe(base,prior);
  movement.peers(motion.sample([self,base],prior),self.id,prior);
  observe(fired,now);
  const time=now+delay;
  let peers=motion.sample([self,fired],time);
  const raw=longEmitterTip(fired,now,ground);
  assert.equal(feed.shots.length,1);
  const view=picture();
  if(changed){
    const replacement={...peers[1],x:-6};
    if(changed==='swap')replacement.activeSlot=slot===27?19:27;
    if(changed==='life')replacement.spawnSequence++;
    if(changed==='pulse')replacement.pulseSequence++;
    if(changed==='id')replacement.id='other';
    if(changed==='radio')replacement.radioInHand=true;
    peers=changed==='absent'?[self]:[self,replacement];
    stats.fire.fallbacks++;
  }
  const [,pose]=movement.peers(peers,self.id,time);
  const faces=feed.faces(time,null,view);
  assert(faces.length && faces.every(f=>f.points.every(v=>v.every(Number.isFinite))));
  const from=faces[0].points[0];
  assert.deepEqual(from,feed.shots[0].from);
  if(changed)assert.deepEqual(from,raw,changed);
  else {
    const error=dist(from,longEmitterTip(pose,time,ground));
    const f=stats.fire;
    f.samples++;
    if(error>epsilon)f.launchErrors++;
    f.maxGapM=Math.max(f.maxGapM,error);
    f.byAction[action]=Math.max(f.byAction[action]??0,error);
    if(!baseline)assert(error<epsilon,action+' '+slot+' launch gap '+error);
  }
  const next=actor(model,team,slot===27?19:27);
  // The server retains the last use through an equip. The same sequence must stay silent.
  observe({...next,x:-7,pulseSequence:7,lastLongUse:fired.lastLongUse},time+4);
  assert.deepEqual(cues,['pulse']);
  movement.peers([self,{...fired,x:4,yaw:-2}],self.id,time+9);
  const moved=feed.faces(time+9,null,view);
  assert.deepEqual(moved[0].points[0],from,'launch shifted on second draw');
  assert.equal(feed.faces(now+230,null,view).length,0);
}
for(const model of models)for(const team of teams)for(const {slot} of slots.filter(d=>isFirearm(d.slot))){
  for(const [action,delay] of [['move',0],['turn',0],['jump',12],['sprint',17],['crouch',25],['snap',10]])
    shoot(model,team,slot,action,delay);
}
for(const changed of ['swap','life','pulse','id','absent','radio','late'])shoot('signal','amber',27,'turn',changed==='late'?85:16,changed);
for(const interruption of ['respawn','rollback','rejoin','staleUse']){
  const feed=new LongEmitterFeedback((peer,t)=>longEmitterTip(peer,t,ground));
  const p=actor('signal','amber',27),audio={play(){assert.fail('replayed '+interruption)}};
  const next={...p,pulseSequence:7,feedback:1,lastLongUse:{sourceId:p.id,pulseSequence:7,
    slot:27,weaponId:p.deviceKey,outcome:'miss',x:1,y:1,z:20}};
  if(interruption==='respawn')next.spawnSequence++;
  if(interruption==='rollback')p.pulseSequence=8;
  if(interruption==='staleUse')next.lastLongUse.pulseSequence--;
  feed.update({phase:'playing',roundId:'a',players:[self,p]},self.id,audio,5);
  feed.update({phase:'playing',roundId:interruption==='rejoin'?'b':'a',players:[self,next]},self.id,audio,55);
  assert.equal(feed.shots.length,0);
  stats.fire.interruptions++;
}
// A coalesced packet carries shot A and gun B. Cue it once and retain A's launch model.
{
  const cues=[],feed=new LongEmitterFeedback((p,t)=>longEmitterTip(p,t,ground));
  const movement=new MovementView();
  movement.onPeers=(peers,t)=>feed.presentPeers(peers,t);
  const a=actor('signal','amber',19), b={...actor('signal','amber',27),pulseSequence:7,
    lastLongUse:{sourceId:a.id,pulseSequence:7,slot:19,weaponId:a.deviceKey,skinId:'m4a4-base',outcome:'miss',x:3,y:1,z:20}};
  for(const [now,p] of [[300,a],[350,b],[355,b]]){
    feed.update({phase:'playing',roundId:'r',players:[self,p]},self.id,{play:n=>cues.push(n)},now);
  }
  movement.peers([self,{...b,x:4}],self.id,359);
  const from=feed.faces(359,null,picture())[0].points[0];
  assert.deepEqual(cues,['pulse']);
  assert.deepEqual(from,longEmitterTip(baseline?b:a,350,ground));
  stats.fire.coalescedSlotGapM=dist(from,longEmitterTip(a,350,ground));
}
const expected=baseline?['signal/21/forearmL','signal/21/handL','signal/27/forearmL','signal/27/handL']:[];
assert.deepEqual(Object.keys(stats.jointFailures).sort(),expected);
if(baseline){
  assert(stats.fire.maxGapM>1 && stats.fire.byAction.move>.29);
  assert(stats.maxJointGapM.L>.0018 && stats.maxJointGapM.L<.0019);
}else{
  assert.equal(stats.fire.launchErrors,0);
  assert(Object.values(stats.maxJointGapM).every(gap=>gap<epsilon));
}
writeFileSync(output,JSON.stringify(stats,null,2)+'\n');
console.log(mode,stats.poseSamples,'poses',stats.fire.samples,'launches',stats.fire.launchErrors,'launch gaps');
