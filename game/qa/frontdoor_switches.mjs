import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {registerHooks} from 'node:module';
import {pathToFileURL} from 'node:url';
import {resolve} from 'node:path';
// Node 24. The loader exposes private pose helpers only inside this test process.
assert.equal(process.argv.length,4,'Supply a player extraction and a JSON output path');
const pkg=pathToFileURL(resolve(process.argv[2],'wwwroot')+'/');
const path=key=>new URL(key,pkg).href;
const id=path("world-renderer.js");
const hook=registerHooks({load(url,c,next){
  const m=next(url,c);
  if(url!==id)return m;
  return {...m,source:Buffer.from(m.source).toString()+'\nexport {baseRigs,poseMatrices,transformPoint,rigFor,supportHandForSlot,attachEmitterToPalm};'};
}});
const {baseRigs,poseMatrices,transformPoint,rigFor,supportHandForSlot,attachEmitterToPalm,longEmitterTip}=await import(id);
hook.deregister();
const {RivalMotion}=await import(path("rival-motion.js"));
const {longLeftPalm}=await import(path("long-hand-pose.js"));
const {deviceTiles}=await import(path('assets/loadout/ui/device-tiles.js'));
const slots=deviceTiles.filter(d=>d.slot>=18);
assert.equal(slots.length,21);
const result={models:['fitter','signal','wayfinder'],teams:['cyan','amber'],slots:slots.map(d=>d.slot),orderedRoundTrips:0,interpolatedSamples:0,firearmSamples:0,knifeSamples:0,supportSamples:0,maxSupportGap:0};
const h=()=>0;
for(const team of result.teams) for(const modelId of result.models){
  baseRigs.clear();
  for(const a of slots)for(const b of slots){
    if(a===b)continue;
    const motion=new RivalMotion();
    const now=6100;
    const sample=(weapon,time,step)=>{
      const slot=weapon.slot;
      const reloading=step===0&&slot<=34;
      const actor={id:"peer",team,modelId,x:1+.17*step,y:0,z:2,yaw:step*.45,activeSlot:slot,
        deviceKey:weapon.key,activeSkinId:null,spawnSequence:3,grounded:true,isMoving:true,crouching:step===1,
        sprinting:step===2, longAmmo:slot<=34?{reloading,reloadRemainingMs:reloading?635:0,reloadDurationMs:1270}:null};
      motion.observe(actor,time);
      let ref;
      for(const t of [time,time+16,time+40]){
        const p=motion.sample(t),rig=rigFor(p),m=poseMatrices(p,t,rig,h);
        result.interpolatedSamples++;
        assert.equal(p.activeSlot,slot);
        assert.deepEqual(p.longAmmo,actor.longAmmo);
        assert(m.every(v=>v.every(Number.isFinite)));
        assert.equal(Boolean(rig.longHands),Boolean(supportHandForSlot(slot)));
        const tip=longEmitterTip(p,t,h);
        const ix=k=>rig.joints.findIndex(j=>j.id===k);
        if(slot<=34){
          assert.deepEqual(tip,transformPoint(m[ix('handR')],rig.weaponTip));
          assert(tip.every(Number.isFinite));
          result.firearmSamples++;
        }else{
          assert.equal(tip,null);
          assert(!rig.weaponTip);
          result.knifeSamples++;
        }
        if(rig.longHands){
          const anchor=attachEmitterToPalm(slot,[supportHandForSlot(slot)])[0];
          const wanted=transformPoint(m[ix('handR')],anchor),actual=transformPoint(m[ix('handL')],longLeftPalm);
          const gap=Math.hypot(...wanted.map((v,i)=>actual[i]-v));
          assert(gap<1e-5,slot+' contact '+gap);
          result.maxSupportGap=Math.max(result.maxSupportGap,gap);
          result.supportSamples++;
        }
        if(step===2)assert.deepEqual(m,poseMatrices({...p,longAmmo:null},t,rig,h));
        if(ref)assert.equal(ref,rig);
        ref=rig;
      }
      return ref;
    };
    const first=sample(a,now,0),second=sample(b,now+50,1),again=sample(a,now+100,2);
    assert(first!==second && again===first);
    result.orderedRoundTrips++;
  }
}
assert.equal(result.orderedRoundTrips,2520);
writeFileSync(process.argv[3],JSON.stringify(result,null,2)+"\n");
console.log(result);
