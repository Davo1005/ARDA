import { getLoadoutVest } from './assets/loadout/equipment.js';
import { getEconomyProp } from './assets/economy/skins.js';
import { poseEchoPrism } from './assets/devices/echo-prism.js';
import { poseChimeLoom } from './assets/devices/chime-loom.js';
import { poseMosaicHalo } from './assets/devices/mosaic-halo.js';
import { poseLunarShuttle } from './assets/devices/lunar-shuttle.js';
import { poseChorusKnot } from './assets/devices/chorus-knot.js';
import { poseLanternFold } from './assets/devices/lantern-fold.js';
import { poseExpansionDevice } from './assets/devices/expansion-pose.js';
import { deviceForSlot, deviceSkin } from './device-ui.js';
import { attachEmitterToPalm, emitterLightCoefficients, gripCenterForSlot } from './remote-emitter.js';
import { shieldGrip } from './shield-grip.js';

export function skinForPlayerDevice(player, slot = player.activeSlot) {
  const value = slot === player.activeSlot
    ? player.activeSkinId ?? player.equippedSkinId
    : player.equippedSkinIdsBySlot?.[slot];
  return deviceSkin(slot, value);
}

// Only visual states enter the sprite and avatar caches. Repeat visits to a
// beat or rotor position reuse the same geometry.
const rotorSteps = 6;
const lanternHitTypes = [null, 'moving', 'still'];
export function devicePoseForPlayer(player, time = Date.now()) {
  if (player.activeSlot >= 15 && player.activeSlot <= 17) {
    const progress = player.expansionActionProgress;
    if (!Number.isFinite(progress) || progress < 0 || progress >= 1) return 0;
    if (player.activeSlot !== 15) return 3; // The released orb is in the world.
    return progress < .3 ? 1 : 2;
  }
  if (player.activeSlot === 10) {
    const beat = player.chimeBeat;
    return Number.isInteger(beat) && beat >= 1 && beat <= 3 ? beat : 0;
  }
  if (player.activeSlot === 11 || player.activeSlot === 12) return player.catalogEffectPose ?? 0;
  if (player.activeSlot === 13) return player.chorusPose ?? 0;
  if (player.activeSlot === 14) {
    return Math.max(0, lanternHitTypes.indexOf(player.lanternHitType));
  }
  if (player.activeSlot !== 9) return 0;
  const step = Math.floor(time / 240) % rotorSteps;
  return step + (player.echoMarked ? rotorSteps : 0);
}

export { devicePoseForPlayer as echoPoseForPlayer };

export function selectedProp(slot, equippedSkinId, pose = 0) {
  if (!deviceForSlot(slot)) return null;
  const art = getEconomyProp(slot, deviceSkin(slot, equippedSkinId));
  if (slot >= 15 && slot <= 17) {
    if (slot !== 15 && pose === 3) return { ...art, mesh: { ...art.mesh, vertices: [], faces: [] } };
    return poseExpansionDevice(art, pose);
  }
  if (slot === 9) {
    return poseEchoPrism(art, (pose % rotorSteps) * 2 * Math.PI / rotorSteps, pose >= rotorSteps);
  }
  if (slot === 10) return poseChimeLoom(art, pose);
  if (slot === 11) return poseMosaicHalo(art, pose === 1);
  if (slot === 12) return poseLunarShuttle(art, pose);
  if (slot === 13) return poseChorusKnot(art, pose);
  if (slot === 14) return poseLanternFold(art, lanternHitTypes[pose] ?? null);
  return art;
}

// Attach each mesh to its animated parent joint on both rendering paths.
export function equipAvatar(model, slot, equippedSkinId, pose = 0) {
  const prop = selectedProp(slot, equippedSkinId, pose);
  if (!prop) return model;
  const materials = { ...model.materials };
  const attachments = [prop, getLoadoutVest(model.modelId, model.team)];
  const parts = model.parts.map(part => {
    const item = attachments.find(asset => asset.parent === part.id);
    if (!item) return part;
    const prefix = 'equipment-' + part.id + '-';
    const isEmitter = item === prop && gripCenterForSlot(slot) !== null;
    for (const [key, material] of Object.entries(item.materials)) {
      const light = isEmitter && emitterLightCoefficients(key);
      materials[prefix + key] = light ? { ...material, emitterLight: light } : material;
    }
    const shield = item === prop && slot === 3 ? shieldGrip(part.mesh, prop) : null;
    const base = shield?.hand ?? part.mesh;
    const offset = base.vertices.length;
    const points = shield?.points ?? (isEmitter
      ? attachEmitterToPalm(slot, item.mesh.vertices)
      : item.mesh.vertices.map(point => point.map((value, axis) => value + item.pivot[axis])));
    const faces = item.mesh.faces.map(face => ({
      indices: face.indices.map(index => index + offset), material: prefix + face.material
    }));
    return { ...part, mesh: { ...base, vertices: base.vertices.concat(points), faces: base.faces.concat(faces) } };
  });
  return { ...model, materials, parts };
}
