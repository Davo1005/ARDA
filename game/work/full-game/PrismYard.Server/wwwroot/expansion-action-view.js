import {catalogUseFamily, usesGleamFeedback} from './catalog-use-feedback.js';
import { getDeviceProp } from './assets/devices/index.js';
import { getAirborneOrb } from './assets/devices/expansion-pose.js';

// Tint's endpoint is the floor contact, so its lower face meets that point.
const tintFloorClearance = -Math.min(...getAirborneOrb(getDeviceProp(16)).mesh.vertices.map(point => point[1]));

function flightProgress(effect, ageMs) {
  const duration = effect.activateMs - effect.startMs;
  if (effect.phase !== 'flight' || !(duration > 0)) return null;
  const elapsed = effect.serverMs + ageMs - effect.startMs;
  return elapsed >= 0 && elapsed < duration ? elapsed / duration : null;
}

// Derive both views from the same accepted use, including on late snapshots.
export function expansionActorView(player, effects, ageMs) {
  if ((player.activeSlot < 15 || player.activeSlot > 17) && catalogUseFamily(player) !== 'gleam') return player;
  const effect = effects?.find(entry => entry.sourceId === player.id &&
    entry.weaponId === player.deviceKey && entry.pulseSequence === player.pulseSequence &&
    (entry.slot == null || entry.slot === player.activeSlot) &&
    (entry.skinId == null || entry.skinId === player.activeSkinId));
  if (!effect) return player;
  let progress;
  if (usesGleamFeedback(player.deviceKey)) {
    const elapsed = effect.serverMs + ageMs - effect.startMs;
    progress = elapsed >= 0 && elapsed < 300 ? elapsed / 300 : null;
  } else {
    progress = flightProgress(effect, ageMs);
  }
  return progress === null ? player : { ...player, expansionActionProgress: progress };
}

export function projectHeldPoint([x, y, z]) {
  return [.77*x - .64*z, .94*y + .22*x + .26*z, .60*x - .34*y + .72*z];
}

// The held sprite uses an orthographic camera. Start at its exact screen
// silhouette, then blend into the shared world projection over the first 240 ms.
function ownerReleasePoints(art, view, worldPoints, progress) {
  const {camera, yaw, width, height, focal, eye} = view;
  const unit = Math.min(width * .48, height * .76);
  const t = Math.min(1, progress / .4);
  const worldWeight = t * t * (3 - 2 * t);
  const sin = Math.sin(yaw), cos = Math.cos(yaw);
  return art.mesh.vertices.map((vertex, index) => {
    const [u, v, depth] = projectHeldPoint(vertex);
    const forward = .7 + depth * .12;
    const right = (width * .25 + unit * u) * forward / focal;
    const up = (unit * (.22 + v) - height * .5) * forward / focal;
    const start = [camera.x + cos*right + sin*forward, eye + up, camera.z - sin*right + cos*forward];
    return start.map((value, axis) => value + (worldPoints[index][axis] - value) * worldWeight);
  });
}

export function expansionFlightFaces(effect, ageMs, view) {
  const slot = effect.weaponId === 'tint-orb' ? 16 : effect.weaponId === 'aegis-orb' ? 17 : 0;
  if (!slot) return [];
  const progress = flightProgress(effect, ageMs);
  if (progress === null) return [];
  const from = [effect.fromX, effect.fromY, effect.fromZ];
  const to = [effect.toX, effect.toY, effect.toZ];
  if (!from.every(Number.isFinite) || !to.every(Number.isFinite)) return [];
  const center = from.map((value, axis) => value + (to[axis] - value) * progress);
  center[1] += .35 * Math.sin(Math.PI * progress);
  if (slot === 16) center[1] += tintFloorClearance * progress;
  const art = getDeviceProp(slot);
  const {mesh, materials} = getAirborneOrb(art);
  const worldPoints = mesh.vertices.map(vertex => vertex.map((value, axis) => value + center[axis]));
  const viewerId = view?.playerId ?? view?.player?.id;
  const points = view && viewerId === effect.sourceId && progress < .4
    ? ownerReleasePoints(art, view, worldPoints, progress) : worldPoints;
  return mesh.faces.map(({indices, material}) => {
    const rgb = parseInt(materials[material].color.slice(1), 16);
    return {color: [rgb >> 16, (rgb >> 8) & 255, rgb & 255], points: indices.map(i => points[i])};
  });
}

// The cached hand and its prop move together, then return to their rest pose.
export function expansionHandPose(deviceKey, progress) {
  if (!(progress > 0 && progress < 1)) return null;
  const isKnife = usesGleamFeedback(deviceKey);
  if (!isKnife && deviceKey !== 'tint-orb' && deviceKey !== 'aegis-orb') return null;

  const lift = Math.sin(progress * Math.PI) ** 2;
  return isKnife
    ? { x: -.075 * lift, y: -.025 * lift, angle: -.17 * lift }
    : { x: -.02 * lift, y: -.06 * lift, angle: -.07 * lift };
}

// The world renderer supplies progress from the same action as the held view.
// Only the three right-arm joints change; the avatar retains its walking pose.
export function applyExpansionArmPose(pose, player) {
  const hand = expansionHandPose(player.deviceKey, player.expansionActionProgress);
  if (!hand) return pose;
  return {
    ...pose,
    upperArmR: [pose.upperArmR[0] + hand.y * 12, pose.upperArmR[1], pose.upperArmR[2] + hand.angle],
    forearmR: [pose.forearmR[0] + hand.angle * 2, pose.forearmR[1], pose.forearmR[2]],
    handR: [pose.handR[0], pose.handR[1] + hand.x * 2, pose.handR[2]]
  };
}
