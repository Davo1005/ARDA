import { emitterSurfaceLight, heldTexture, textureSize } from './loadout-material.js';
import { getSurfaceResponse } from './assets/devices/surface-response.js';
import { getDeviceProp } from './assets/devices/index.js';
import { deviceFamily } from './device-ui.js';

// Points inside each authored grip, expressed in its unposed mesh coordinates.
const gripCenters = { 1: [0, -.024, -.028], 2: [0, -.035, -.055] };
const palm = [-.016, -.062, .011];
const gripAngle = .95;
const cosGrip = Math.cos(gripAngle);
const sinGrip = Math.sin(gripAngle);

// New artwork declares its own socket. The original pair predates that field.
export function gripCenterForSlot(slot) {
  if (deviceFamily(slot) !== 'Weapons') return null;
  return getDeviceProp(slot).gripCenter ?? gripCenters[slot] ?? null;
}

export function attachEmitterToPalm(slot, vertices) {
  const [gx, gy, gz] = gripCenterForSlot(slot);
  return vertices.map(([x, y, z]) => [
    palm[0] + x - gx,
    palm[1] + cosGrip * (y - gy) - sinGrip * (z - gz),
    palm[2] + sinGrip * (y - gy) + cosGrip * (z - gz)
  ]);
}

// Lift the carrying forearm and let the shoulder follow a small part of the
// stride. The closed glove and prop inherit exactly the same wrist transform.
export function carryingPose(pose, slot) {
  if (!gripCenterForSlot(slot)) return pose;
  const [swing, turn, spread] = pose.upperArmR;
  return {
    ...pose,
    upperArmR: [-.38 + .18 * swing, turn, spread + .06],
    forearmR: [-.94 + .12 * pose.forearmR[0], 0, 0],
    handR: [.25, 0, -.045]
  };
}

// The held view uses wrapped diffuse light and a squared rim. Sample the
// shared material function at its endpoints once, when building the rig.
export function emitterLightCoefficients(materialName) {
  const unlit = emitterSurfaceLight(materialName, -1, 1);
  if (unlit === null) return null;
  return [
    unlit,
    emitterSurfaceLight(materialName, 1, 1) - unlit,
    emitterSurfaceLight(materialName, -1, 0) - unlit,
    grainChannels[getSurfaceResponse(materialName).kind]
  ];
}

// Software rendering uses the same three terms as the rig vertex shader.
export function remoteEmitterLight([ambient, diffuse, rim], incidence, facing) {
  const wrap = .5 + .5 * Math.max(-1, Math.min(1, incidence));
  const edge = 1 - Math.min(1, Math.abs(facing));
  return ambient + diffuse * wrap + rim * edge * edge;
}

const grainChannels = { metal: 1, polymer: 2, paint: 3 };
const grainKeys = ['metal', 'polymer', 'skinPanel'];
const grainMaterials = new Map();

// Project in wrist space to keep the finish fixed to the prop through a stride.
// Both axes cross the casing flank, the rounded crown, and the end caps.
export const emitterGrainAxes = [[1.4, -2.8, 2.0], [-2.2, 2.0, 2.8]];
export function emitterGrainUV([x, y, z]) {
  return emitterGrainAxes.map(([a, b, c]) => a*x + b*y + c*z);
}

export function emitterGrainMaterial(channel) {
  if (grainMaterials.has(channel)) return grainMaterials.get(channel);
  const materialName = grainKeys[channel - 1];
  if (!materialName) return null;
  const offsets = heldTexture(materialName, true);
  let values = Uint8Array.from(offsets, offset => 128 + 3 * offset);
  const tile = [];
  for (let size = textureSize; ; size /= 2) {
    tile.push({size, values});
    if (size === 1) break;
    const half = size / 2;
    const next = new Uint8Array(half * half);
    for (let y = 0; y < half; y++) {
      for (let x = 0; x < half; x++) {
        const p = 2 * (y * size + x);
        next[y * half + x] = Math.round((values[p] + values[p+1] + values[p+size] + values[p+size+1]) / 4);
      }
    }
    values = next;
  }
  const finish = {strength: 1, metres: .29, specular: 0, roughness: 1};
  const material = {tile, finish, normal: [0,0,0], reflection: [0,0,0]};
  grainMaterials.set(channel, material);
  return material;
}

export function bindEmitterGrain(gl, program) {
  const uniform = gl.getUniformLocation(program, 'emitterGrainMap');
  if (uniform === null) return;
  const channels = grainKeys.map((_, i) => emitterGrainMaterial(i + 1).tile[0].values);
  const rgb = new Uint8Array(textureSize * textureSize * 3);
  for (let i = 0; i < channels[0].length; i++) {
    for (let c = 0; c < channels.length; c++) rgb[3*i+c] = channels[c][i];
  }
  gl.activeTexture(gl.TEXTURE1);
  gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, textureSize, textureSize, 0, gl.RGB, gl.UNSIGNED_BYTE, rgb);
  gl.generateMipmap(gl.TEXTURE_2D);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
  gl.uniform1i(uniform, 1);
  gl.activeTexture(gl.TEXTURE0);
}
