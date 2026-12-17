import {stanceKeys, crouchHeld, sprintHeld} from "./movement-stance.js";

const radius = 0.45;
const speed = 6;
const turnSpeed = 2.3;
const jumpSpeed = 3;
const gravity = 12;
const controls = new Set(["KeyW", "KeyS", "KeyA", "KeyD", "ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", ...stanceKeys]);

// A direction samples the limit on that side of an edge, including at a shared seam.
function inside(value, center, size, direction) {
  const min = center - size / 2, max = center + size / 2;
  return (value > min || (value === min && direction >= 0)) &&
    (value < max || (value === max && direction <= 0));
}

export function walkSurfaceHeight(surfaces, x, z, sideX = 0, sideZ = 0) {
  for (const surface of surfaces ?? []) {
    if (!inside(x, surface.x, surface.width, sideX) || !inside(z, surface.z, surface.depth, sideZ)) continue;
    const t = surface.axis === "x" ? (x - surface.x) / surface.width : (z - surface.z) / surface.depth;
    const fraction = Math.max(0, Math.min(1, t + .5));
    return (1 - fraction) * surface.startY + fraction * surface.endY;
  }
  return undefined;
}

// After the wall sweep, use the same leading-radius clearance and exposed drops as WorldDefinition.SweepGround.
function sweepGround(surfaces, start, end, across, alongX, feetY) {
  const direction = Math.sign(end - start);
  if (!direction || !surfaces.length) return { end, drop: false };
  const height = (edge, side) => (alongX
    ? walkSurfaceHeight(surfaces, edge, across, side, 0)
    : walkSurfaceHeight(surfaces, across, edge, 0, side)) ?? 0;
  let firstDrop = Infinity;
  for (const surface of surfaces) {
    const crossCenter = alongX ? surface.z : surface.x;
    const crossSize = alongX ? surface.depth : surface.width;
    if (Math.abs(across - crossCenter) > crossSize / 2) continue;
    const center = alongX ? surface.x : surface.z;
    const half = (alongX ? surface.width : surface.depth) / 2;
    for (const edge of [center - half, center + half]) {
      const distance = direction * (edge - start);
      const travel = direction * (end - start);
      if (distance < 0 || distance > travel + radius) continue;
      const before = height(edge, -direction), after = height(edge, direction);
      if (after > Math.max(before, feetY) + 1e-8) {
        end = start + direction * Math.min(travel, Math.max(0, distance - radius));
      } else if (before > after + 1e-8) {
        firstDrop = Math.min(firstDrop, distance);
      }
    }
  }
  return { end, drop: firstDrop <= direction * (end - start) };
}

// Sweep one horizontal axis at a time so the camera can slide along a blocked wall.
function moveAxis(start, delta, cross, limit, obstacles, axis, other, feetY) {
  let end = Math.max(-limit, Math.min(limit, start + delta));
  for (const bounds of obstacles) {
    if (feetY >= bounds.top) continue;
    if (cross <= bounds[other][0] || cross >= bounds[other][1]) continue;
    const [low, high] = bounds[axis];
    if (delta > 0 && start <= low) end = Math.min(end, low);
    if (delta < 0 && start >= high) end = Math.max(end, high);
  }
  return end;
}

export class SoloCamera {
  #keys = new Set();
  #limit;
  #obstacles;
  #surfaces;
  #grounded = true;
  #verticalSpeed = 0;

  constructor(layout, { x = 0, z = -8, yaw = 0 } = {}) {
    this.#limit = layout.halfSize - radius;
    this.#obstacles = layout.blocks.map(block => ({
      x: [block.x - block.w / 2 - radius, block.x + block.w / 2 + radius],
      z: [block.z - block.d / 2 - radius, block.z + block.d / 2 + radius],
      top: block.h
    }));
    this.x = x;
    this.z = z;
    this.#surfaces = layout.walkSurfaces ?? [];
    this.y = walkSurfaceHeight(this.#surfaces, x, z) ?? 0;
    this.yaw = yaw;
  }

  setKey(code, pressed) {
    if (code === "KeyJ" && this.#surfaces.length) {
      if (pressed && this.#grounded) {
        this.#grounded = false;
        this.#verticalSpeed = jumpSpeed;
      }
      return true;
    }
    if (!controls.has(code)) return false;
    if (pressed) this.#keys.add(code);
    else this.#keys.delete(code);
    return true;
  }

  clear() {
    this.#keys.clear();
  }

  turn(deltaRadians) {
    const heading = this.yaw + deltaRadians;
    this.yaw = Math.atan2(Math.sin(heading), Math.cos(heading));
  }

  step(seconds, touch) {
    const elapsed = Math.max(0, Math.min(seconds, 0.1));
    const keys = this.#keys;
    const down = code => keys.has(code) || !!touch?.has(code);
    this.turn((Number(down("ArrowRight")) - Number(down("ArrowLeft"))) * turnSpeed * elapsed);
    const forward = Number(keys.has("KeyW") || down("ArrowUp")) - Number(keys.has("KeyS") || down("ArrowDown"));
    const strafe = Number(keys.has("KeyD")) - Number(keys.has("KeyA"));
    const crouching = crouchHeld(keys) || touch?.pace === "crouch";
    const sprinting = !crouching && (sprintHeld(keys) || touch?.pace === "run") && (forward !== 0 || strafe !== 0);
    const stanceSpeed = crouching ? speed * .5 : sprinting ? speed * 1.4 : speed;
    const distance = stanceSpeed * elapsed / Math.max(1, Math.hypot(forward, strafe));
    const sin = Math.sin(this.yaw), cos = Math.cos(this.yaw);
    const feetY = this.#surfaces.length ? this.y : -Infinity;
    const previousGround = walkSurfaceHeight(this.#surfaces, this.x, this.z) ?? 0;
    const wallX = moveAxis(this.x, (forward * sin + strafe * cos) * distance, this.z, this.#limit, this.#obstacles, "x", "z", feetY);
    const nextX = sweepGround(this.#surfaces, this.x, wallX, this.z, true, this.y);
    const wallZ = moveAxis(this.z, (forward * cos - strafe * sin) * distance, nextX.end, this.#limit, this.#obstacles, "z", "x", feetY);
    const nextZ = sweepGround(this.#surfaces, this.z, wallZ, nextX.end, false, this.y);
    this.x = nextX.end;
    this.z = nextZ.end;
    this.#followGround(previousGround, nextX.drop || nextZ.drop, elapsed);
    return { x: this.x, y: this.y, z: this.z, yaw: this.yaw, crouching, sprinting };
  }

  #followGround(previousGround, crossedDrop, elapsed) {
    let ground = walkSurfaceHeight(this.#surfaces, this.x, this.z) ?? 0;
    if (this.#surfaces.length) {
      for (const obstacle of this.#obstacles) {
        if (obstacle.top > ground && obstacle.top <= this.y &&
            this.x > obstacle.x[0] && this.x < obstacle.x[1] &&
            this.z > obstacle.z[0] && this.z < obstacle.z[1]) ground = obstacle.top;
      }
      crossedDrop ||= this.y > previousGround + 1e-8;
    }
    if (this.#grounded && crossedDrop && ground < this.y) this.#grounded = false;
    if (this.#grounded) {
      this.y = ground;
    } else {
      this.y += elapsed * (this.#verticalSpeed - gravity * elapsed / 2);
      this.#verticalSpeed -= gravity * elapsed;
      if (this.y < ground || (this.#verticalSpeed <= 0 && this.y <= ground + 1e-12)) {
        this.y = ground;
        this.#grounded = true;
        this.#verticalSpeed = 0;
      }
    }
  }
}
