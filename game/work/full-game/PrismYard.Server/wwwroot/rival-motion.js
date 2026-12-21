import {catalogUseFamily} from "./catalog-use-feedback.js";
import { LongHitReactions } from './long-hit-reaction.js';
import { DeviceImpactReactions } from './device-impact-reactions.js';

// Blend over one 50 ms server tick. Never project a rival beyond a received position.
const tickMs = 50;
const distanceAtFullSpeed = 6 * tickMs / 1000;
const strideLength = 2.4;
const fullTurn = 2 * Math.PI;
const walkTurnPerMs = 3 * fullTurn / 1000;
// Finish a reversal in at most 75 ms while the first step is still short.
const departureTurnPerMs = Math.PI / 75;

// Team rooms can contain several remote players, each with an independent spawn.
export class RemotePlayers {
  #roundId = null;
  #motions = new Map();
  #longHits = new LongHitReactions();
  #deviceHits = new DeviceImpactReactions();

  observe(players, selfId, now, acceptedDeviceImpacts, roundId) {
    if (this.#roundId !== roundId) {
      this.clear();
      this.#roundId = roundId;
    }
    this.#longHits.observe(players, now);
    this.#deviceHits.observe(players, now, acceptedDeviceImpacts, roundId);
    const present = new Set();
    for (const peer of players) {
      if (peer.id === selfId) continue;
      present.add(peer.id);
      let motion = this.#motions.get(peer.id);
      if (!motion) {
        motion = new RivalMotion();
        this.#motions.set(peer.id, motion);
      }
      motion.observe(peer, now);
    }
    for (const id of this.#motions.keys()) {
      if (!present.has(id)) this.#motions.delete(id);
    }
  }

  sample(players, now) {
    return players.map(peer => {
      const sampled = this.#motions.get(peer.id)?.sample(now) ?? peer;
      // Both kinds of impact drive the existing upper-body pose on this sampled actor.
      const strength = Math.max(this.#longHits.strength(peer.id, now), this.#deviceHits.strength(peer, now));
      return strength ? { ...sampled, longHitStrength: strength } : sampled;
    });
  }

  clear() {
    this.#roundId = null;
    this.#motions.clear();
    this.#longHits.clear();
    this.#deviceHits.clear();
  }
}

export class RivalMotion {
  #target = null;
  #lastUpdate = 0;
  #snapUntil = 0;
  #pulseAt = -Infinity;
  #pulseSequence = 0;
  #moveStart;
  #moveTime;
  #distance;
  #startYaw;
  #turnTime;
  #turnDuration = tickMs;
  #turn;
  #atRest = false;
  #leavingRest = false;

  observe(rival, now) {
    const previous = this.#target;
    if (!rival) {
      this.#target = null;
      return;
    }

    // Without a spawn counter an older server cannot distinguish a move from a respawn.
    const sameSpawn = previous?.id === rival.id && rival.spawnSequence != null
      && previous.spawnSequence === rival.spawnSequence;
    // After a long interruption the missing route may bend around a wall.
    // Use the received position for the first batch, then resume short blends.
    if (!sameSpawn) this.#snapUntil = 0;
    else if (now - this.#lastUpdate >= 500) this.#snapUntil = now + tickMs;
    this.#lastUpdate = now;
    const blendFromPrevious = sameSpawn && now >= this.#snapUntil;
    const pulse = rival.pulseSequence;
    if (!sameSpawn || catalogUseFamily(rival) !== "direct") {
      this.#pulseAt = -Infinity;
    } else if (Number.isSafeInteger(pulse) && pulse > this.#pulseSequence && rival.feedback > 0) {
      this.#pulseAt = now;
    } else if (previous.activeSlot !== rival.activeSlot) {
      this.#pulseAt = -Infinity;
    }
    if (Number.isSafeInteger(pulse)) this.#pulseSequence = sameSpawn ? Math.max(this.#pulseSequence, pulse) : pulse;
    const moved = !blendFromPrevious || previous.x !== rival.x || previous.z !== rival.z;
    const sameBot = blendFromPrevious && previous.isBot === true && rival.isBot === true;
    const walking = sameBot && rival.walkYaw === true;
    // Keep the first turn's deadline through rounding noise on straight paths.
    const sameDeparture = walking && this.#leavingRest && now < this.#turnTime + this.#turnDuration &&
      Math.abs(previous.yaw - rival.yaw) < 1e-10;
    const turned = !blendFromPrevious || (previous.yaw !== rival.yaw && !sameDeparture);
    if (moved || turned) {
      const from = blendFromPrevious ? this.sample(now) : { ...rival, walkPhase: 0, walkAmount: 0 };
      if (moved) {
        this.#moveStart = from;
        this.#moveTime = now;
        this.#distance = Math.hypot(rival.x - from.x, rival.z - from.z);
      }
      if (turned) {
        this.#startYaw = from.yaw;
        this.#turnTime = now;
        const turn = rival.yaw - from.yaw;
        this.#turn = Math.atan2(Math.sin(turn), Math.cos(turn));
      }
    }
    if (walking && this.#atRest && moved && turned && rival.snapYaw === false) {
      this.#turnDuration = Math.max(tickMs, Math.abs(this.#turn) / departureTurnPerMs);
      this.#leavingRest = this.#turnDuration > tickMs;
    } else if (!walking || previous.walkYaw !== true) {
      this.#turnDuration = tickMs;
      this.#leavingRest = false;
    } else if (turned) {
      // Queued walking packets may arrive only milliseconds apart.
      this.#turnDuration = Math.max(tickMs, Math.abs(this.#turn) / walkTurnPerMs);
      this.#leavingRest = false;
    }
    // Require two stationary poses in one life. The first packet after
    // spawn or a target release is insufficient evidence of rest.
    this.#atRest = sameBot && !moved && !turned && previous.walkYaw === false && rival.walkYaw === false &&
      previous.snapYaw === false && rival.snapYaw === false;
    // An aiming bot can acquire a target while still blending to this same
    // heading. Finish just the turn, including on a repeated yaw sample.
    if (rival.isBot === true && rival.snapYaw === true) this.#turnTime = -Infinity;
    this.#target = rival;
  }

  // x/z are world units, yaw and walkPhase are radians, walkAmount is 0 (idle) to 1.
  sample(now) {
    const target = this.#target;
    if (!target) return null;
    const start = this.#moveStart;
    const ticks = Math.max(0, now - this.#moveTime) / tickMs;
    const blend = Math.min(1, ticks);
    const stride = Math.min(1, this.#distance / distanceAtFullSpeed);
    const fade = Math.min(1, Math.max(0, 2 - ticks));
    const turnBlend = Math.min(1, Math.max(0, now - this.#turnTime) / this.#turnDuration);
    const yaw = this.#startYaw + this.#turn * turnBlend;
    return {
      ...target,
      catalogUsePulse: Math.max(0, 1 - (now - this.#pulseAt) / 220),
      x: blend === 1 ? target.x : start.x + (target.x - start.x) * blend,
      z: blend === 1 ? target.z : start.z + (target.z - start.z) * blend,
      yaw: turnBlend === 1 ? target.yaw : Math.atan2(Math.sin(yaw), Math.cos(yaw)),
      walkPhase: (start.walkPhase + this.#distance * blend * fullTurn / strideLength) % fullTurn,
      walkAmount: (start.walkAmount + (stride - start.walkAmount) * blend) * fade
    };
  }
}
