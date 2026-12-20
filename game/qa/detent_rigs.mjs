// Node 24. No server, browser, renderer patch on disk or graphics context.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {registerHooks} from 'node:module';
import {resolve,join} from 'node:path';
import {pathToFileURL} from 'node:url';

const [prior,current,dest,flag]=process.argv.slice(2);
assert(prior&&current&&dest&&(!flag||flag==='--smoke'),
  'Expected OLD_WWWROOT NEW_WWWROOT OUTPUT_DIRECTORY [--smoke]');
const sha=value=>createHash('sha256').update(value).digest('hex');
const byteView=a=>Buffer.from(a.buffer,a.byteOffset,a.byteLength);
const digest=createHash('sha256');

async function load(dir,tag){
  // Give each test run its own renderer module and shadow clock. Imports are
  // resolved by Node against the publication. Original source stays untouched.
  const base=pathToFileURL(resolve(dir)+'/');
  const path=suffix=>new URL(suffix,base).href;
  const id=path('world-renderer.js?rig-test='+tag);
  const hash=sha(readFileSync(new URL('world-renderer.js',base)));
  const hook=registerHooks({load(url,context,next){
    const mod=next(url,context);
    if(url!==id)return mod;
    const source=Buffer.from(mod.source).toString('utf8');
    assert.equal(sha(source),hash);
    return {...mod,source:source.replaceAll('Date.now()','qaNow')+
      '\nlet qaNow=0; export const rigTest={rigFor,rigs,pulseRig,poseMatrices,compileRig,'+
      'at(n){qaNow=n}, pose(p){return echoPoseForPlayer(p,qaNow)},skinForPlayerDevice,'+
      'getAvatarModel,equipAvatar,isFirearm};\n'};
  }});
  try{
    const {rigTest:rigs,longEmitterTip,catalogReleaseFaces}=await import(id);
    const {deviceTiles}=await import(path('assets/loadout/ui/device-tiles.js'));
    const {finishFamily}=await import(path('assets/arda/devices/finishes/registry.js'));
    const catalog=[{slot:0,key:'bare',finishes:[null]},...deviceTiles.map(t=>({
      slot:t.slot,key:t.key,finishes:[null,...(finishFamily(t.key)?.finishes.map(f=>f.id)??
        (t.supportsLegacyFinishes?['ember','tide','aurora']:[]))]
    }))];
    return {...rigs,longEmitterTip,catalogReleaseFaces,catalog,hash};
  }finally{hook.deregister()}
}

function poses(slot){
  if(slot===9)return Array.from({length:12},(_,i)=>[{echoMarked:i>=6},i%6*240]);
  if(slot===10)return [0,1,2,3].map(chimeBeat=>[{chimeBeat},0]);
  if(slot===11||slot===12)return (slot===11?[0,1]:[0,1,2]).map(catalogEffectPose=>[{catalogEffectPose},0]);
  if(slot===13)return [0,1,2].map(chorusPose=>[{chorusPose},0]);
  if(slot===14)return [null,'moving','still'].map(lanternHitType=>[{lanternHitType},0]);
  if(slot===15)return [undefined,.15,.7].map(expansionActionProgress=>[{expansionActionProgress},0]);
  if(slot===16||slot===17)return [[{},0],[{expansionActionProgress:.54},0]];
  return [[{},0]];
}

function cases(api){
  const all=[];
  for(const modelId of ['fitter','signal','wayfinder'])for(const team of ['cyan','amber']){
    api.getAvatarModel(modelId,team);
    for(const {slot:activeSlot,key:deviceKey,finishes} of api.catalog)
    for(const activeSkinId of finishes)
    for(const [state,ms] of poses(activeSlot))
    for(const echoTarget of [false,true]){
      const peer={modelId,team,activeSlot,deviceKey,activeSkinId,echoTarget,...state,
                  x:-.75,z:2.625,y:0,yaw:.694,grounded:true,walkAmount:.84,walkPhase:2.19};
      api.at(ms);
      const pose=api.pose(peer);
      assert.equal(api.skinForPlayerDevice(peer),activeSkinId);
      const key=[modelId,team,activeSlot,activeSkinId,pose,echoTarget].join('/');
      all.push({peer,key,ms,pose});
    }
  }
  assert.equal(new Set(all.map(c=>c.key)).size,all.length);
  return all;
}
const A=await load(prior,'baseline'),B=await load(current,'candidate');
assert.deepEqual(A.catalog,B.catalog);
const matrix=cases(A);
assert.deepEqual(matrix,cases(B));
const smoke=matrix.filter(row=>row.peer.team==='cyan'&&row.peer.modelId==='fitter'&&
 [0,1,3,9,10,15,16,18,19,35].includes(row.peer.activeSlot)&&!row.peer.activeSkinId&&!row.pose&&!row.peer.echoTarget);
const selected=flag ? smoke : matrix;
console.log('Keys:',matrix.length,'testing',selected.length);

const grainPairs=new WeakMap();
const counts={keys:0,joints:0,canvasFaces:0,canvasVertices:0,grainFaces:0,grainUVs:0,
  soleBounds:0,packedBytes:0,weaponTips:0,handBindings:0,poseOnly:0,transforms:0,ringSamples:0,warmKeys:0};
function numbers(a,b){
  if(a===b)return true;
  if(!a||!b||a.length!==b.length)return false;
  for(let i=0;i<a.length;i++)if(!Object.is(a[i],b[i]))return false;
  return true;
}
function vectors(a,b){
  if(a===b)return true;
  if(!a||!b||a.length!==b.length)return false;
  for(let i=0;i<a.length;i++)if(!numbers(a[i],b[i]))return false;
  return true;
}
function compareFace(a,b){
  if(!numbers(a.indices,b.indices)||!numbers(a.color,b.color)||!numbers(a.normal,b.normal)||
     !numbers(a.emitterLight,b.emitterLight))return false;
  const x=a.grainMaterial,y=b.grainMaterial;
  if(x===y)return true;
  if(!x||!y)return false;
  if(grainPairs.get(x)!==y){
    assert.deepStrictEqual(x,y,'Emitter level textures and surface data');
    grainPairs.set(x,y);
  }
  return true;
}
function compareJoints(a,b,key,record){
  assert(a.data instanceof Float32Array && b.data instanceof Float32Array);
  const packed=byteView(a.data),fresh=byteView(b.data);
  if(!packed.equals(fresh)){
    const i=packed.findIndex((v,n)=>v!==fresh[n]);
    throw new Error(key+' Float32Array mismatch at byte '+i);
  }
  assert.equal(a.joints.length,b.joints.length,key);
  assert.deepStrictEqual(a.weaponTip,b.weaponTip,key+' local tip');
  assert.deepStrictEqual(a.longHands,b.longHands,key+' forearm binding');
  let vertices=0;
  for(let j=0;j<a.joints.length;j++){
    const x=a.joints[j],y=b.joints[j];
    if(x.id!==y.id||x.first!==vertices||x.first!==y.first||x.count!==y.count||x.parent!==y.parent||
       !numbers(x.pivot,y.pivot)||!vectors(x.vertices,y.vertices)||!vectors(x.grainUVs,y.grainUVs)||
       x.faces.length!==y.faces.length)throw new Error(key+' joint '+x.id);
    assert.deepStrictEqual(x.sole,y.sole,key+' sole '+x.id);
    vertices+=x.count;
    for(let f=0;f<x.faces.length;f++){
      if(!compareFace(x.faces[f],y.faces[f]))throw new Error(key+' '+x.id+' face '+f);
      if(record&&x.faces[f].grainMaterial)counts.grainFaces++;
    }
    if(record){
      counts.canvasFaces+=x.faces.length;
      counts.canvasVertices+=x.vertices.length;
      if(x.sole)counts.soleBounds++;
      if(x.grainUVs)counts.grainUVs+=x.grainUVs.length;
    }
  }
  assert.equal(vertices*13,a.data.length,key+' packed span');
  if(record){
    counts.keys++;
    counts.joints+=a.joints.length;
    counts.packedBytes+=packed.length;
    if(a.weaponTip)counts.weaponTips++;
    if(a.longHands)counts.handBindings++;
    digest.update(key+'\n').update(packed);
  }
}

const ramp=(x,z)=>.34+.08*(x+.75)-.1*(z-2.625);
ramp.supportAt=ramp;
const rest=()=>0;
const states=[
  [4500,{walkAmount:0,walkPhase:0},rest],
  [4763,{crouching:true,longHitStrength:.62},rest],
  [4918,{sprinting:true,y:.34,yaw:-2.11},ramp],
  [5390,{grounded:false,y:1.1},ramp],
  [5552,{radioInHand:true,radioWrist:[-.61,1.4,2.98]},rest]
];
function comparePoses(peer,key,a,b){
  const p=A.pulseRig(peer),q=B.pulseRig(peer);
  assert.deepStrictEqual(p,q,key+' pose-only rig');
  assert.equal(p.data.length,0);
  counts.poseOnly++;
  for(const [now,variant,heightAt] of states){
    const actor={...peer,...variant,catalogUsePulse:.65};
    for(const [x,y] of [[a,b],[p,q]]){
      const left=A.poseMatrices(actor,now,x,heightAt),right=B.poseMatrices(actor,now,y,heightAt);
      assert.equal(left.length,right.length);
      for(let i=0;i<left.length;i++){
        assert(byteView(left[i]).equals(byteView(right[i])),key+' joint transform '+i);
        counts.transforms++;
      }
    }
    if(A.isFirearm(peer.activeSlot)){
      const left=A.longEmitterTip(actor,now,heightAt);
      assert.deepStrictEqual(left,B.longEmitterTip(actor,now,heightAt),key+' muzzle');
      assert(left.every(Number.isFinite));
    }
    if(now===4763){
      const faces=A.catalogReleaseFaces([actor],now,heightAt);
      assert(faces.length>0);
      assert.deepStrictEqual(faces,B.catalogReleaseFaces([actor],now,heightAt),key+' release ring');
      counts.ringSamples++;
    }
  }
}

function acquire(engine,row){
  engine.at(row.ms);
  const rig=engine.rigFor(row.peer);
  assert.equal(engine.rigs.get(row.key),rig,row.key+' production cache key');
  return rig;
}
const bySlot=new Map();
const checked=[];
function run(batch,record){
  // Opposite cold orders, then reverse the reads. Preserve the renderer's
  // internal part caches while bounding the two outer maps to a small batch.
  A.rigs.clear();B.rigs.clear();
  const refs=new Map();
  for(const row of batch)refs.set(row,acquire(A,row));
  const test=new Map();
  for(const row of [...batch].reverse())test.set(row,acquire(B,row));
  for(const row of batch){
    const {peer,key}=row;
    const a=acquire(A,row),b=acquire(B,row);
    assert.equal(a,refs.get(row));assert.equal(b,test.get(row));
    compareJoints(a,b,key,record);
    if(record){
      comparePoses(peer,key,a,b);
      let stat=bySlot.get(peer.activeSlot);
      if(!stat){
        stat={device:peer.deviceKey,skins:new Set(),poses:new Set(),keys:0,bytes:0};
        bySlot.set(peer.activeSlot,stat);
      }
      stat.skins.add(peer.activeSkinId);stat.poses.add(row.pose);
      stat.keys++;stat.bytes+=a.data.byteLength;
      checked.push(key);
    }else counts.warmKeys++;
  }
  A.rigs.clear();B.rigs.clear();
}

const batchSize=8;
for(let i=0;i<selected.length;i+=batchSize){
  run(selected.slice(i,i+batchSize),true);
  if(i&&i%800===0)console.log('Checked',i);
}
// Switch teams, devices and marked/unmarked borders on hot shared objects.
// Revisit after intervening skins, with the marked version compiled first.
const sentinels=selected.filter(({peer:p,pose})=>[0,1,3,9,16,18,19,27,33,35].includes(p.activeSlot)
   &&p.activeSkinId===null&&(p.activeSlot===9?pose===9:p.activeSlot===16?pose===3:pose===0));
for(let i=0;i<sentinels.length;i+=batchSize)run(sentinels.slice(i,i+batchSize).reverse(),false);

if(!flag){
  assert.equal(counts.keys,4548);
  assert.equal(counts.soleBounds,counts.keys*2);
  assert(counts.handBindings&&counts.weaponTips&&counts.grainFaces&&counts.grainUVs);
  assert.equal(bySlot.size,39);
}
const report={
  node:process.version,smoke:Boolean(flag),rendererSha256:{baseline:A.hash,candidate:B.hash},
  keysSha256:sha(checked.join('\n')),packedSequenceSha256:digest.digest('hex'),
  models:['fitter','signal','wayfinder'],teams:['cyan','amber'],echoTarget:[false,true],batchSize,
  scenarios:['standing','crouched impact','sprint on slope','airborne','station radio'],
  counts,slots:Object.fromEntries(Array.from(bySlot,([id,s])=>[id,
    {...s,skins:Array.from(s.skins),poses:Array.from(s.poses)}]))
};
mkdirSync(dest,{recursive:true});
writeFileSync(join(dest,flag?'smoke.json':'comparison.json'),JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify(counts));
