import assert from 'node:assert/strict';
import {readFileSync, writeFileSync} from 'node:fs';
import {join, resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {gzipSync} from 'node:zlib';

const [publication, nativePath, originalPath, output] = process.argv.slice(2);
const {RemotePlayers} = await import(pathToFileURL(join(resolve(publication), 'wwwroot/rival-motion.js')));
const input = JSON.parse(readFileSync(nativePath));
const original = JSON.parse(readFileSync(originalPath));
assert.equal(input.revision, original.revision);
assert.equal(input.serverSha256, original.serverSha256);
const group = row => row.side + '/' + row.posture;
const originals = Map.groupBy(original.frames, group);
const frames = [];
const modes = {ideal:'renderActors', delayed:'delayedActors', omitted:'omittedActors'};
const wireKeys = ['x','y','z','yaw','grounded','crouching','sprinting','modelId','activeSlot',
  'spawnSequence','pulseSequence','wallContactSequence'];

function nativeRoster(row, prior) {
  return row.packet.players.map(peer => {
    const base = prior.actors.find(a => a.id === peer.name);
    if (peer.name !== 'c3') {
      for (const field of wireKeys) assert.equal(peer[field], base[field], peer.name+'/'+field);
      return base;
    }
    assert.equal(peer.yaw, base.yaw);
    return {...base, x:peer.x, y:peer.y, z:peer.z, isMoving:row.c3Speed > 0,
      walkSpeedMps:row.c3Speed, horizontalTravelM:row.c3Travel,
      walkAmount:Math.min(1, row.c3Speed / 6), walkPhase:row.c3Travel * Math.PI * 2 / 2.4 % (Math.PI * 2)};
  });
}

function receiveTick(name, tick, selected) {
  if (name !== 'ideal' && tick === selected) return null;
  if (name === 'delayed' && tick === selected + 2) return selected;
  return tick % 3 === 0 ? tick : null;
}

for (const [id, series] of Map.groupBy(input.frames, group)) {
  const prior = originals.get(id);
  const rows = new Map(series.map(row => [row.tick, row]));
  const states = Object.fromEntries(Object.keys(modes).map(k => [k, {client:new RemotePlayers()}]));
  const selected = prior[0].c1Schedule.selectedSourceTick;
  for (const row of series) {
    const {tick, timeMs} = row;
    const reference = prior[Math.max(0,tick)];
    row.actors = nativeRoster(row, reference);
    const camera = row.actors.find(p => p.id === 'c5');
    const {occupied, ...controls} = row.shots;
    const frame = {tick,timeMs,side:row.side,posture:row.posture,sc:reference.sc,tc:reference.tc,
      sh:'c5',aim:'a7',hit:occupied?.recipient,shot:occupied,controls,
      camera,actors:row.actors,schedule:{selectedSourceTick:selected}};
    for (const [mode, field] of Object.entries(modes)) {
      const state = states[mode];
      const source = receiveTick(mode, tick, selected);
      if (source !== null) {
        const captured = rows.get(source);
        const packet = captured.packet;
        const local = packet.players.find(p => p.name === 'c5');
        assert.equal(packet.players.length,16);
        assert.equal(packet.deviceImpacts.length,0);
        state.client.observe(packet.players, local.id, timeMs, packet.deviceImpacts, packet.roundId);
        Object.assign(state,{last:captured,arrivalTick:tick});
      }
      const latest = state.last;
      frame.schedule[mode] = {sourceTick:latest.tick, arrivalTick:state.arrivalTick,
        captureMs:latest.timeMs, receiveMs:rows.get(state.arrivalTick).timeMs,
        receivedNow:source !== null, sourceAgeTicks:tick-latest.tick, ticksSinceArrival:tick-state.arrivalTick};
      const sampled = state.client.sample(latest.packet.players,timeMs);
      frame[field] = sampled.map((peer,i) => {
        if (peer.name === 'c5') return camera;
        const presented = {...latest.actors[i]};
        assert.equal(presented.id, peer.name);
        for (const key of [...wireKeys,'walkAmount','walkPhase','catalogUsePulse']) presented[key] = peer[key];
        return presented;
      });
    }
    if (tick < 0) continue;
    assert.deepEqual(frame.shot,reference.shot);
    assert.deepEqual(controls,reference.controls);
    // Lastpost delivers only C1 late. Replace that single sampled actor in the shared two-mover ideal.
    for (const [oldKey,newKey] of [['delayedActors','isolatedDelayedActors'],['omittedActors','isolatedOmittedActors']]) {
      const oldC1 = reference[oldKey].find(a=>a.id==='c1');
      assert.deepEqual(frame[oldKey].find(a=>a.id==='c1'),oldC1);
      frame[newKey] = frame.renderActors.map(actor=>actor.id==='c1' ? oldC1 : actor);
    }
    frames.push(frame);
  }
}
assert.equal(frames.length,248);
const result = {release:original.release,revision:input.revision,serverSha256:input.serverSha256,world:'yerevan',
  delivery:{nativeHz:60,displayHz:60,snapshotHz:20,firstDisplayedTick:0,lastDisplayedTick:30,
    leadInTicks:12,secondMover:'c3',remotePlayerCount:15,modes:{...modes,
      isolatedDelayed:'isolatedDelayedActors',isolatedOmitted:'isolatedOmittedActors'},
    clock:'Times in ms on a deterministic client arrival clock. Whole-room variants pass every field of the selected real state.players roster and its device impacts to RemotePlayers.observe at receiveMs. Every rendered actor samples at timeMs. The local C5 camera always uses the true current tick.'},frames};
const bytes = JSON.stringify(result)+'\n';
writeFileSync(output,output.endsWith('.gz') ? gzipSync(bytes) : bytes);
