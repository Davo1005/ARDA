// Node 24. Replay state updates and draw once after the swap, with no audio device or DOM.
import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';

const [pkg,output,mode]=process.argv.slice(2);
assert(pkg&&output&&['--before','--after'].includes(mode),'Supply a player directory, output JSON and --before or --after');
const baseline=mode==='--before';
const moduleAt=name=>import(pathToFileURL(resolve(pkg,'wwwroot',name)));
const {DeviceImpacts}=await moduleAt('device-impacts.js');
const {GameAudio}=await moduleAt('game-audio.js');
const {LongEmitterFeedback,isAcceptedLongUse}=await moduleAt('long-emitter-feedback.js');
const {acceptedLongUse}=await moduleAt('long-emitter-view.js');
const {longEmitterTip}=await moduleAt('world-renderer.js');
const {deviceTiles,isFirearm}=await moduleAt('assets/loadout/ui/device-tiles.js');
const {RemotePlayers}=await moduleAt('rival-motion.js');
const {MovementView}=await moduleAt('movement-view.js');
const {finishFamily}=await moduleAt('assets/arda/devices/finishes/registry.js');
const guns=deviceTiles.filter(t=>isFirearm(t.slot)).map(t=>t.slot);
const knives=deviceTiles.filter(t=>t.slot>=35).map(t=>t.slot);
const ground=()=>0;
const tip=(p,t)=>longEmitterTip(p,t,ground);

function equip(slot) {
  const key=deviceTiles[slot-1].key;
  return {activeSlot:slot,deviceKey:key,weaponId:key,activeSkinId:key+'-base',
    longAmmo:isFirearm(slot)?{emptySequence:0,reloadCompletedSequence:0}:null};
}
function player(id,team,slot,z){
  return {id,team,modelId:'signal',x:1,y:0,z,yaw:0,grounded:true,spawnSequence:3,pulseSequence:5,
    feedback:0,hp:100,armor:50,lastLongUse:null,...equip(slot)};
}
function test(gun=19,destination=35,team='cyan',local=false,hit=true,paint=false){
  const source=player('source',team,gun,2);
  if(paint)source.activeSkinId=finishFamily(source.deviceKey).finishes[0].id;
  const target=player('target',team==='cyan'?'amber':'cyan',19,12);
  const viewer=local?source.id:target.id;
  const use={sourceId:source.id,slot:gun,weaponId:source.deviceKey,skinId:source.activeSkinId,
    outcome:hit?'hit':'miss',targetId:hit?target.id:null,pulseSequence:6,x:1,y:1.25,z:hit?12:22};
  const fired={...source,feedback:1,pulseSequence:6,lastLongUse:use};
  const swapped={...fired,...equip(destination)};
  // Damage at ten metres in this build. These values feed impact and target-state parity checks.
  const damage=[46,50,78,71,51,64,36,40,42,98,37,46,48,47,33,54,34][gun-18];
  const impact={id:'r:8',sequence:8,sourceId:source.id,sourceSpawnSequence:3,targetId:target.id,targetSpawnSequence:3,
    pulseSequence:6,slot:gun,deviceKey:use.weaponId,skinId:use.skinId,outcome:'hit',
    x:1,y:1.25,z:12,shieldLost:0,armorLost:Math.min(50,damage),hpLost:Math.max(0,damage-50)};
  const audio=new GameAudio(),feed=new LongEmitterFeedback(tip),impacts=new DeviceImpacts();
  const motion=new RemotePlayers(),movement=new MovementView(),cues=[],accepted=[];
  movement.onPeers=(peers,t)=>feed.presentPeers(peers,t);
  // Keep audio event routing and deduplication. Intercept only final playback.
  audio.play=(cue,p,l)=>cues.push({cue,id:p.id,slot:p.activeSlot,key:p.deviceKey,skin:p.activeSkinId,
    sequence:p.pulseSequence,listener:l.id});
  function send(p,now,withImpact=false,extras={}){
    const packet={phase:'playing',roundId:'r',series:{round:1},scores:{cyan:0,amber:0},
      players:[p,withImpact?{...target,armor:50-impact.armorLost,hp:100-impact.hpLost}:target],deviceImpacts:withImpact?[impact]:[],...extras};
    const events=impacts.update(packet,viewer);
    accepted.push(...events);
    motion.observe(packet.players,viewer,now,events,packet.roundId);
    audio.update(packet,viewer,events);
    feed.update(packet,viewer,audio,now);
    return packet;
  }
  function draw(packet,now){
    movement.peers(motion.sample(packet.players,now),viewer,now);
    return feed.faces(now);
  }
  return {source,target,viewer,use,impact,fired,swapped,feed,cues,accepted,send,draw};
}

assert.equal(guns.length,17);
assert.deepEqual(knives,[35,36,37,38]);
const flags=[false,true],teams=['cyan','amber'];
const stats={mode,guns:guns.length,knives:knives.length,teams,views:['local','remote'],
  ordered:0,merged:0,gunGame:0,acceptedImpacts:0,suppressedRepeats:0,missingTraces:0,knifeInsteadOfMiss:0,
  genericInsteadOfHit:0,wrongGunCues:0,invalid:0,invalidTraces:0,dryAfterShot:0,empty:0,legacy:0,reset:0,knifeUses:0};
const names=r=>r.cues.map(c=>c.cue);
function confirm(r,packet,now,hit,kind){
  const {source,swapped,viewer,feed}=r;
  const oldMerged=baseline&&kind==='merged';
  const oldPromotion=baseline&&kind==='gunGame';
  const expected=oldMerged ? (hit?['swap','pulse','contact']:['swap','gleam-knife'])
    : ['swap','pulse',...(hit?['long-hit']:[])];
  assert.deepEqual(names(r).sort(),expected.sort(),kind);
  assert(r.cues.every(c=>c.listener===viewer));
  const expectedSlot=oldPromotion?swapped:source;
  for(const cue of r.cues.filter(c=>c.cue==='pulse'||c.cue==='long-hit')){
    if(cue.slot!==source.activeSlot)stats.wrongGunCues++;
    assert.deepEqual([cue.id,cue.slot,cue.key,cue.skin,cue.sequence],
      [source.id,expectedSlot.activeSlot,expectedSlot.deviceKey,expectedSlot.activeSkinId,6],kind+' '+cue.cue);
  }
  assert.equal(r.accepted.length,Number(hit&&kind!=='gunGame'));
  stats.acceptedImpacts+=r.accepted.length;
  // The gun's receipt may supply a world trace, but cannot launch a new held-knife animation.
  assert.equal(acceptedLongUse(swapped,source),null);
  assert.equal(feed.localHitAt,-Infinity);
  const faces=r.draw(packet,now);
  if(!faces.length)stats.missingTraces++;
  if(oldMerged){
    assert.equal(faces.length,0);
    if(hit)stats.genericInsteadOfHit++;else stats.knifeInsteadOfMiss++;
  }else{
    assert.equal(feed.shots.length,1);
    const shot=feed.shots[0];
    assert.deepEqual(faces[0].points[0],tip(source,shot.born));
    assert.equal(shot.slot,source.activeSlot);
    assert.equal(shot.hit,hit);
    assert.deepEqual(shot.to,[r.use.x,r.use.y,r.use.z]);
    assert(faces.every(f=>f.points.every(p=>p.every(Number.isFinite))));
  }
  assert.equal(r.draw(packet,now+240).length,0);
  stats[kind]++;
  stats.suppressedRepeats++;
}

// Ordered shot and equip before the first frame, versus a first-seen shot on the equip state.
for(const gun of guns)for(const knife of knives)for(const team of teams)
for(const local of flags)for(const hit of flags)for(const paint of flags)for(const merged of flags){
  const r=test(gun,knife,team,local,hit,paint);
  r.swapped.yaw=Math.PI/2;
  r.send(r.source,100);
  if(!merged)r.send(r.fired,150,hit);
  r.send(r.swapped,151,hit);
  const packet=r.send(r.swapped,153,hit);
  confirm(r,packet,160,hit,merged?'merged':'ordered');
  // An older, retained gun receipt does not consume a fresh blade action.
  const blade={...r.swapped,pulseSequence:7};
  const effect={sourceId:blade.id,weaponId:blade.deviceKey,slot:knife,skinId:blade.activeSkinId,
    pulseSequence:7,effectId:'r:knife',startMs:450,activateMs:450};
  const before=r.cues.length;
  for(const t of [450,460])r.send(blade,t,false,{deviceEffects:[effect]});
  assert.deepEqual(names(r).slice(before),['gleam-knife']);
  assert.equal(r.feed.shots.length,0);
  stats.knifeUses++;
}

// In Gun Game the server changes guns and respawns the opponent inside the scoring update.
// DeviceImpacts drops the old target life, but the shooter's own receipt is still valid.
for(const [gun,next] of [[19,18],[18,33]])for(const team of teams)for(const local of flags)for(const paint of flags){
  const r=test(gun,next,team,local,true,paint);
  // A player turns to fire, then the room promotes them without an intervening equip.
  const extra={roomConfig:{mode:'gun-game'},gunGame:{slots:[19,18,33]}};
  Object.assign(r.impact,{armorLost:0,hpLost:1});
  r.send(r.source,100,false,{...extra,players:[{...r.source,yaw:-Math.PI/2},{...r.target,hp:1,armor:0}]});
  const scored={...extra,players:[r.swapped,{...r.target,spawnSequence:4}],scores:{[team]:1}};
  r.send(r.swapped,150,true,scored);
  const packet=r.send(r.swapped,151,true,scored);
  confirm(r,packet,160,true,'gunGame');
}

// Reject untrusted receipt data. An increased player counter may still represent a distinct,
// ordinary action. Check that no long trace, hit cue or local hit marker comes from the receipt.
const invalid=[
  {sourceId:'other'},{pulseSequence:4},{outcome:'mark'},{slot:35},
  {slot:999},{weaponId:'ak-47'},{skinId:'ak-47-base'}
];
for(const active of [19,18,35])for(const local of flags){
  for(const fields of [...invalid,...(active===19?[]:[{weaponId:undefined},{skinId:undefined}])]){
    const r=test(19,active,'cyan',local);
    r.send(r.source,100);
    const bad={...r.swapped,lastLongUse:{...r.use,...fields}};
    const oldAccepted=baseline&&isFirearm(active)&&!('sourceId'in fields||'pulseSequence'in fields||'outcome'in fields);
    assert.equal(isAcceptedLongUse(bad),oldAccepted,JSON.stringify({active,fields}));
    r.send(bad,150);
    const count=r.cues.length;
    r.send(bad,158);
    assert.equal(r.cues.length,count);
    assert.equal(r.feed.shots.length,Number(oldAccepted));
    assert.equal(names(r).includes('long-hit'),oldAccepted);
    if(!oldAccepted)assert.equal(r.feed.localHitAt,-Infinity);
    stats.invalidTraces+=r.feed.shots.length;
    stats.invalid++;
  }
}
for(const gun of guns)for(const local of flags){
  const r=test(gun,35,'amber',local);
  r.send(r.source,50);
  const empty={...r.source,longAmmo:{loaded:0,emptySequence:1}};
  for(const [time,p] of [[90,empty],[100,empty],[120,{...empty,...equip(35)}],[138,empty]])r.send(p,time);
  assert.deepEqual(names(r),['long-empty','swap','swap']);
  assert.equal(r.feed.shots.length,0);
  stats.empty++;
  const old=test(gun,35,'cyan',local);
  delete old.use.weaponId;
  delete old.use.skinId;
  old.send(old.source,50);
  assert(isAcceptedLongUse(old.fired));
  for(const time of [90,100])old.send(old.fired,time);
  assert.deepEqual(names(old),['pulse','long-hit']);
  assert.equal(old.feed.shots.length,1);
  assert.equal(old.feed.localHitAt===90,local);
  stats.legacy++;
  // A dry trigger can still carry an accepted gun receipt from the last live shot.
  const stale={...old.fired,longAmmo:{loaded:0,emptySequence:1}};
  for(const t of [330,350])old.send(stale,t);
  old.send(old.source,370);
  old.send(stale,390);
  assert.deepEqual(names(old),['pulse','long-hit','long-empty']);
  assert.equal(old.feed.localHitAt,-Infinity);
  assert.equal(old.feed.shots.length,1);
  stats.dryAfterShot++;
}

for(const local of flags)for(const reason of ['join','life','round','waiting','rollback']){
  const r=test(19,35,'cyan',local,false);
  if(reason!=='join')r.send(r.source,10);
  if(reason==='waiting')r.send(r.source,25,false,{phase:'waiting'});
  if(reason==='life')r.swapped.spawnSequence++;
  if(reason==='rollback')r.swapped.pulseSequence=r.use.pulseSequence=4;
  const change=reason==='round'?{roundId:'s',series:{round:2}}:{};
  for(const t of [40,55])r.send(r.swapped,t,false,change);
  assert.equal(r.feed.shots.length,0);
  assert(names(r).every(name=>name==='swap'));
  stats.reset++;
}
assert.equal(stats.ordered,1088);
assert.equal(stats.merged,1088);
assert.equal(stats.gunGame,16);
assert.equal(stats.missingTraces,baseline?stats.merged:0);
assert.equal(stats.wrongGunCues,baseline?32:0);
assert.equal(stats.invalidTraces,baseline?20:0);
writeFileSync(output,JSON.stringify(stats,null,2)+'\n');
console.log(mode,stats.ordered,'ordered,',stats.merged,'merged,',stats.gunGame,'progressions,',stats.missingTraces,'missing traces');
