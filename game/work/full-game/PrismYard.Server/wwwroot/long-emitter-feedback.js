import { deviceTiles, finishNameForTile, isFirearm } from "./assets/loadout/ui/device-tiles.js";
import { drawLongHit } from "./long-emitter-view.js";

const at = (a, b, t) => a.map((n, i) => n + (b[i] - n) * t);
const pearl = [243, 255, 230];
const colors = {cyan: [54, 239, 211], amber: [255, 169, 78]};
const travelMs = 85, lifetimeMs = 230;

// The trace has a cross-section, so it also reads when looking along its axis.
function ring(center, direction, radius) {
  const horizontal = Math.hypot(direction[0], direction[2]);
  const right = horizontal > .0001 ? [direction[2] / horizontal, 0, -direction[0] / horizontal] : [1, 0, 0];
  const up = [direction[1] * right[2], direction[2] * right[0] - direction[0] * right[2], -direction[1] * right[0]];
  return Array.from({length: 8}, (_, i) => {
    const angle = i * Math.PI / 4;
    return center.map((v, axis) => v + radius * (right[axis] * Math.cos(angle) + up[axis] * Math.sin(angle)));
  });
}

function cameraDepth(point, view) {
  return (point[0] - view.camera.x) * view.sin + (point[2] - view.camera.z) * view.cos;
}

function projectedRadius(radius, center, maxPixels, view) {
  if (!view) return radius;
  const depth = Math.max(.06, cameraDepth(center, view));
  const side = (center[0] - view.camera.x) * view.cos - (center[2] - view.camera.z) * view.sin;
  const offAxis = Math.hypot(side, center[1] - view.eye) / depth;
  const limit = depth * maxPixels / (view.focal * (1 + offAxis) + maxPixels);
  // Ease into the screen-space limit. Distant marks keep their world-space size.
  const knee = .7 * limit;
  return radius <= knee ? radius : limit - (limit - knee) * Math.exp((knee - radius) / (limit - knee));
}

function appendImpact(faces, center, direction, radius, innerRadius, color, hit) {
  const outer = ring(center, direction, radius);
  const inner = ring(center, direction, innerRadius);
  for (let i = 0; i < 8; i++) {
    const next = (i + 1) % 8;
    faces.push({color: hit && i % 2 ? pearl : color,
      points: [inner[i], outer[i], outer[next], inner[next]]});
  }
}

function appendTrace(faces, shot, age, view, selfId) {
  const {from, to, direction, color} = shot;
  const progress = Math.min(1, age / travelMs);
  // A point-blank shot leaves only a short spark.
  const tailProgress = Math.max(0, (age - 120) / 110, progress - (shot.trail ?? 1));
  const head = at(from, to, progress), tail = at(from, to, tailProgress);
  if (age < 220) {
    // The carrier sees the launch point close to the camera. Grow its width during flight.
    const launchScale = shot.carrierAnchored ? .05 + .95 * progress * progress : 1;
    const center = at(tail, head, .85);
    // The carrier also needs the screen-space limit, especially against nearby cover at 3×.
    const radius = projectedRadius(.075 * launchScale * Math.min(1, (220 - age) / 65), center, 3 + 3 * (shot.trail ?? 1), view);
    const middle = ring(center, direction, radius);
    for (let i = 0; i < 8; i++) {
      const next = (i + 1) % 8;
      faces.push({color: i % 3 === 0 ? pearl : color, points: [tail, middle[i], middle[next]]});
      faces.push({color: i % 4 === 0 ? pearl : color, points: [head, middle[next], middle[i]]});
    }
  }
  if (age < travelMs) return;
  const fade = (age - travelMs) / (lifetimeMs - travelMs);
  // Move the impact towards the observer-facing side of the contacted surface.
  const lift = .045 * (shot.trail ?? 1);
  const center = to.map((v, i) => v - direction[i] * lift);
  if (view && shot.hit && shot.targetId === selfId && cameraDepth(center, view) < .25 &&
      Math.hypot(to[0] - view.camera.x, to[1] - view.eye, to[2] - view.camera.z) < 1) {
    // The torso contact can be behind the near plane of the struck player's own camera.
    const depth = .4, pixel = depth / view.focal;
    const marker = [view.camera.x + view.sin * depth, view.eye - 15 * pixel, view.camera.z + view.cos * depth];
    const radius = (4 + 3 * fade) * pixel;
    appendImpact(faces, marker, [view.sin, 0, view.cos], radius, radius - (2 - fade) * pixel, color, true);
    return;
  }
  const worldRadius = .10 + fade * (shot.hit ? .55 : .32);
  const radius = projectedRadius(worldRadius, center, 8, view);
  const innerRadius = Math.max(.01, worldRadius - .09 * (1 - fade));
  appendImpact(faces, center, direction, radius, innerRadius * (radius / worldRadius), color, shot.hit);
}

export function isAcceptedLongUse(player) {
  const use = player.lastLongUse;
  if (!use || use.sourceId !== player.id || use.pulseSequence !== player.pulseSequence ||
      !Number.isSafeInteger(use.pulseSequence) || use.pulseSequence <= 0 ||
      (use.outcome !== "hit" && use.outcome !== "miss")) return false;
  // A kill can advance Gun Game in the very snapshot that confirms the shot.
  // Only a complete firearm receipt may override the currently held item.
  const slot = use.slot ?? player.activeSlot;
  if (!isFirearm(slot)) return false;
  const tile = deviceTiles[slot - 1];
  const switched = slot !== player.activeSlot;
  if ((switched || use.weaponId != null) && use.weaponId !== tile.key) return false;
  return (!switched && use.skinId == null) || use.skinId === tile.key + "-base" ||
    !!finishNameForTile(tile, use.skinId);
}

function coordinates(point) {
  if (point && [point.x, point.y, point.z].every(Number.isFinite)) return [point.x, point.y, point.z];
  return null;
}

function setTraceOrigin(shot, from) {
  if (!Array.isArray(from) || from.length !== 3 || !from.every(Number.isFinite)) return false;
  const delta = shot.to.map((value, i) => value - from[i]);
  const distance = Math.hypot(...delta);
  if (distance < .001 || !Number.isFinite(distance)) return false;
  shot.from = [...from];
  shot.direction = delta.map(value => value / distance);
  return true;
}

export class LongEmitterFeedback {
  constructor(tipAt) { this.tipAt = tipAt; this.reset(); }

  reset() {
    this.roundId = null;
    this.selfId = null;
    this.players = new Map();
    this.shots = [];
    this.localHitAt = -Infinity;
  }

  update(state, selfId, audio, now, skipShot = false) {
    const listener = state?.players.find(player => player.id === selfId);
    if (!listener || (state.phase !== "playing" && state.phase !== "finished")) {
      this.reset();
      return;
    }
    if (state.roundId !== this.roundId || selfId !== this.selfId) this.reset();
    this.roundId = state.roundId;
    this.selfId = selfId;
    const next = new Map();
    for (const player of state.players) {
      const previous = this.players.get(player.id);
      const sameSpawn = previous && previous.spawn === player.spawnSequence;
      // Pulse IDs span the whole player. Empty/reload counters belong to
      // individual magazines, so switching slots establishes a new baseline.
      const sameMagazine = sameSpawn && previous.slot === player.activeSlot;
      const ammo = player.longAmmo;
      const pulse = player.pulseSequence;
      const empty = ammo?.emptySequence ?? 0;
      const reload = ammo?.reloadCompletedSequence ?? 0;
      // Keep a single clock for the local HUD. A new pulse supersedes the
      // previous hit even if the next snapshot contains a miss or a stale use.
      if (player.id === selfId && (state.phase !== "playing" || !sameSpawn ||
          previous.slot !== player.activeSlot || previous.pulse !== pulse ||
          empty > previous.empty || player.lastLongUse?.outcome !== "hit")) {
        this.localHitAt = -Infinity;
      }
      if (sameSpawn) {
        const cue = (name, sequence, position = player) => {
          const effectId = [state.roundId, player.id, player.spawnSequence, name, sequence].join("/");
          audio.play(name, {...player, ...position, effectId}, listener);
        };
        if (!skipShot && pulse > previous.pulse && isAcceptedLongUse(player)) {
          this.acceptShot(player, state.roomConfig?.mode === "gun-game" ? null : previous, now, cue);
          const use = player.lastLongUse;
          if (player.id === selfId && state.phase === "playing" && previous.slot === player.activeSlot &&
              use.slot === player.activeSlot && use.outcome === "hit" && use.targetId && use.targetId !== selfId) {
            this.localHitAt = now;
          }
        }
        if (sameMagazine && empty > previous.empty) cue("long-empty", empty);
        if (sameMagazine && reload > previous.reload) cue("long-reload-complete", reload);
      }
      next.set(player.id, {spawn: player.spawnSequence, slot: player.activeSlot, yaw: player.yaw,
        pulse: sameSpawn ? Math.max(pulse, previous.pulse) : pulse,
        empty: sameMagazine ? Math.max(empty, previous.empty) : empty,
        reload: sameMagazine ? Math.max(reload, previous.reload) : reload});
    }
    this.players = next;
  }

  drawHit(ctx, now, player) {
    if (this.localHitAt === -Infinity || player.id !== this.selfId) return;
    const self = this.players.get(this.selfId);
    if (!self || self.spawn !== player.spawnSequence || self.slot !== player.activeSlot ||
        self.pulse !== player.pulseSequence) return;
    drawLongHit(ctx, now - this.localHitAt);
  }

  acceptShot(player, previous, now, cue) {
    const use = player.lastLongUse;
    const slot = use.slot ?? player.activeSlot;
    const switched = slot !== player.activeSlot;
    // A turn after drawing the knife must not rotate the discarded gun.
    // Gun Game advances on the shot itself, so keep its current aim.
    const source = {...player, activeSlot: slot, activeSkinId: use.skinId ?? player.activeSkinId,
      deviceKey: use.weaponId ?? player.deviceKey, weaponId: use.weaponId ?? player.weaponId,
      yaw: switched && previous?.slot === slot && Number.isFinite(previous.yaw) ? previous.yaw : player.yaw,
      longAmmo: switched ? null : player.longAmmo};
    cue("pulse", use.pulseSequence, source);
    if (use.outcome === "hit") cue("long-hit", use.pulseSequence, {...source, x: use.x, y: use.y, z: use.z});
    const to = coordinates(use);
    if (!to) return;
    const shot = {sourceId: player.id, pulseSequence: use.pulseSequence, targetId: use.targetId, to, born: now,
      slot, spawn:player.spawnSequence, pendingPeer:player.id !== this.selfId && slot === player.activeSlot,
      hit: use.outcome === "hit", color: colors[player.team] ?? pearl, carrierAnchored: false};
    if (setTraceOrigin(shot, this.tipAt(source, now))) this.shots.push(shot);
  }

  presentPeers(peers, now) {
    // The packet contains the next position. Start at the visible muzzle
    // on the first frame only. Keep the receipt endpoint and the original
    // launch point if that life, gun or shot has already been superseded.
    for (const shot of this.shots) {
      if (!shot.pendingPeer) continue;
      shot.pendingPeer = false;
      if (now - shot.born >= travelMs) continue;
      const peer = peers.find(p => p.id === shot.sourceId);
      if (peer && !peer.radioInHand && peer.spawnSequence === shot.spawn &&
          peer.activeSlot === shot.slot && peer.pulseSequence === shot.pulseSequence) {
        setTraceOrigin(shot, this.tipAt(peer, now));
      }
    }
  }

  faces(now, carrierOrigin = null, view = null) {
    if (!this.shots.length) return [];
    this.shots = this.shots.filter(shot => now - shot.born < lifetimeMs);
    const faces = [];
    const observer = view ? {...view, sin: Math.sin(view.yaw), cos: Math.cos(view.yaw)} : null;
    for (const shot of this.shots) {
      if (!shot.carrierAnchored && shot.sourceId === this.selfId && carrierOrigin?.sourceId === shot.sourceId &&
          carrierOrigin.pulseSequence === shot.pulseSequence) {
        // Freeze the launch point before later frames move the held device.
        shot.carrierAnchored = setTraceOrigin(shot, carrierOrigin.from);
      }
      if (observer && shot.carrierAnchored && !shot.hit && shot.trail === undefined) {
        // Against close cover the muzzle can start behind the impact. Move it
        // toward the eye along its projection ray, preserving its screen pixel.
        // Freeze this adjustment even if the player turns during the trace.
        const distance = Math.hypot(shot.to[0] - observer.camera.x, shot.to[2] - observer.camera.z);
        shot.trail = Math.min(1, Math.max(.1, (distance - .4) / .6));
        const limit = cameraDepth(shot.to, observer) * .72;
        const depth = cameraDepth(shot.from, observer);
        if (shot.trail < 1 && limit > .06 && depth > limit) {
          const eye = [observer.camera.x, observer.eye, observer.camera.z];
          setTraceOrigin(shot, at(eye, shot.from, limit / depth));
        }
      }
      const start = faces.length;
      appendTrace(faces, shot, Math.max(0, now - shot.born), observer, this.selfId);
      if (observer && shot.trail < 1) {
        // At arm's length, facade trim can sit in front of the collision
        // plane. Bias the local effect in depth without changing its pixels.
        const eye = [observer.camera.x, observer.eye, observer.camera.z];
        const scale = .25 + .75 * shot.trail;
        for (let i = start; i < faces.length; i++) {
          faces[i].points = faces[i].points.map(p => at(eye, p, scale));
        }
      }
    }
    return faces;
  }
}

// The arena owns the magnified projection, mask and fine crosshair.
// This cosmetic layer leaves the central sight and hit confirmation clear.
export function drawScopeGlass(ctx) {
  const {width,height} = ctx.canvas;
  const radius = Math.min(width, height) * .47;
  const x = width / 2, y = height / 2;
  ctx.save();
  // A clear optical axis, a shaded edge and two narrow retaining rings.
  // The outer mask stays opaque so it never leaks peripheral information.
  const lens = ctx.createRadialGradient(x, y, 0, x, y, radius * 1.06);
  lens.addColorStop(0, "rgba(7,21,27,0)");
  lens.addColorStop(.64, "rgba(7,21,27,0)");
  lens.addColorStop(.84, "rgba(7,21,27,.16)");
  lens.addColorStop(.917, "rgba(8,17,22,.50)");
  lens.addColorStop(.939, "rgba(9,19,23,.82)");
  lens.addColorStop(.943, "rgba(5,10,12,1)");
  lens.addColorStop(.953, "#090d10");
  lens.addColorStop(.957, "#41494b");
  lens.addColorStop(.961, "#1b2226");
  lens.addColorStop(.977, "#090b0d");
  lens.addColorStop(.981, "#2a3134");
  lens.addColorStop(.985, "#111619");
  lens.addColorStop(1, "#07090b");
  ctx.fillStyle = lens;
  ctx.fillRect(0, 0, width, height);
  const edge = ctx.createLinearGradient(x - radius, y - radius, x + radius, y + radius);
  edge.addColorStop(0, "#9bccce");
  edge.addColorStop(.38, "#25343b");
  edge.addColorStop(.68, "#0d1318");
  edge.addColorStop(1, "#9b7853");
  ctx.beginPath();
  ctx.arc(x, y, radius * .996, 0, Math.PI * 2);
  ctx.strokeStyle = edge;
  ctx.lineWidth = Math.max(1, radius * .007);
  ctx.stroke();

  // Tapered outer posts frame a fine, uninterrupted central cross.
  // Keep the markings outside the center so a distant target stays visible.
  const step = radius / 12;
  ctx.save();
  ctx.translate(x,y);
  for (let i=0; i<4; i++) {
    ctx.fillStyle = "#101316";
    const half = Math.max(1.6, step * .17);
    ctx.beginPath();
    ctx.moveTo(6 * step,0);
    ctx.lineTo(6.8 * step,-half);
    ctx.lineTo(radius,-half);
    ctx.lineTo(radius,half);
    ctx.lineTo(6.8 * step,half);
    ctx.closePath();
    ctx.fill();
    for (let j=1; j<=5; j++) {
      const length = Math.max(2,step * (j%2 ? .19 : .35));
      ctx.fillRect(j * step - .65,-length,1.3,2 * length);
    }
    ctx.rotate(Math.PI/2);
  }
  ctx.restore();
  ctx.restore();
}
