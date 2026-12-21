import { RivalMotion } from "./rival-motion.js";

const tickMs = 50;
const radius = 0.45;
const contactTolerance = 0.001;

// This reports contact at the received position, using the same expanded
// axis-aligned boundaries as the server's sweep. It never moves a player.
export function contactAt(layout, x, z, feetY = -Infinity) {
  const limit = layout.halfSize - radius;
  if (Math.max(Math.abs(x),Math.abs(z)) >= limit - contactTolerance) return "boundary";
  for (const block of layout.blocks) {
    if (layout.walkSurfaces?.length && feetY >= block.h) continue;
    const dx = Math.abs(x-block.x) - (block.w/2 + radius);
    const dz = Math.abs(z-block.z) - (block.d/2 + radius);
    if (Math.abs(dx) < contactTolerance && dz <= 0 ||
        Math.abs(dz) < contactTolerance && dx <= 0) return "wall";
  }
  return null;
}

// A straight blend around a corner can briefly cut across the solid block.
// Take the received, clear coordinate on that axis when this happens.
function keepOutsideWalls(view, target, blocks, feetY) {
  for (const block of blocks) {
    if (feetY >= block.h) continue;
    const halfX=block.w/2+radius, halfZ=block.d/2+radius;
    if (Math.abs(view.x-block.x)>=halfX || Math.abs(view.z-block.z)>=halfZ) continue;
    if (Math.abs(target.x-block.x)>=halfX) view.x=target.x;
    else view.z=target.z;
  }
  return view;
}

// Blend only the local camera. Server hit volumes and the stance flag stay authoritative.
class StanceTrack {
  constructor(crouching, now) {
    this.from = this.to = Number(Boolean(crouching));
    this.at = now;
  }

  sample(crouching, now) {
    const progress = Math.min(1, Math.max(0, (now - this.at) / 100));
    const eased = progress * progress * (3 - 2 * progress);
    const value = this.from + (this.to - this.from) * eased;
    const target = Number(Boolean(crouching));
    if (target !== this.to) {
      this.from = value;
      this.to = target;
      this.at = now;
    }
    return value;
  }
}

class HeightTrack {
  constructor(player, now) {
    this.spawn = player.spawnSequence;
    this.from = this.to = player.y ?? 0;
    this.at = now;
  }

  sample(player, now) {
    const target = player.y ?? 0;
    const blend = Math.min(1,Math.max(0,(now-this.at)/tickMs));
    const y = blend === 1 ? this.to : this.from+(this.to-this.from)*blend;
    if (target !== this.to) {
      this.from = y;
      this.to = target;
      this.at = now;
    }
    return y;
  }
}

// Use the same one-tick blend for the camera as the other players' rigs.
// The client continues to supply the local look angle directly.
export class MovementView {
  #motion = new RivalMotion();
  #last = null;
  #heights = new Map();
  #observedAt = 0;
  #stance = null;

  constructor(onPosition) {
    this.onPosition = onPosition;
  }

  reset() {
    this.#last = null;
    this.#motion.observe(null, 0);
    this.#heights.clear();
    this.#stance = null;
  }

  #height(player, now) {
    let track = this.#heights.get(player.id);
    if (!track || track.spawn !== player.spawnSequence) {
      track = new HeightTrack(player,now);
      this.#heights.set(player.id,track);
    }
    return track.sample(player,now);
  }

  peers(players, selfId, now) {
    if (this.#heights.size > 1) {
      for (const id of this.#heights.keys()) {
        if (!players.some(player=>player.id===id)) this.#heights.delete(id);
      }
    }
    const peers = players.map(peer => {
      if (peer.id === selfId) return peer;
      const y = this.#height(peer,now);
      return y === (peer.y ?? 0) ? peer : {...peer,y};
    });
    this.onPeers?.(peers,now);
    return peers;
  }

  sample(player, now, active, blocks = [], feetY = -Infinity) {
    if (!active) {
      if (this.#last) this.reset();
      return player;
    }
    if (player !== this.#last) {
      const previous = this.#last;
      const sameSpawn = previous && previous.id === player.id && previous.spawnSequence === player.spawnSequence;
      // After a suspended tab, start at the newest sample without an accumulated stride.
      const continuous = sameSpawn && now-this.#observedAt <= 5*tickMs;
      if (!continuous) this.reset();
      this.#motion.observe(player, now);
      this.#last = player;
      this.#observedAt = now;
      const distance = continuous ? Math.hypot(player.x-previous.x,player.z-previous.z) : 0;
      this.onPosition?.(player,distance,!continuous);
    }
    const view = this.#motion.sample(now);
    view.y = this.#height(player,now);
    this.#stance ??= new StanceTrack(player.crouching, now);
    view.crouchFraction = this.#stance.sample(player.crouching, now);
    return keepOutsideWalls(view,player,blocks,feetY);
  }
}
