import { getSurfaceResponse } from './assets/devices/surface-response.js';

// Adjacent paint faces share this projection, including across a printed stripe.
export const textureSize = 128;
const textures = new Map();
const wornTextures = new Map();
const emitterTextures = new Map();

// Scene exposure already includes the world's ambient light under cover.
export function quantizeEmitterExposure(exposure = 1) {
  if (!Number.isFinite(exposure)) return 1;
  return Math.round(Math.max(0, Math.min(1, exposure)) * 6) / 6;
}

function grain(x, y) {
  let bits = Math.imul(x + 1, 374761393) ^ Math.imul(y + 1, 668265263);
  bits = Math.imul(bits ^ (bits >>> 13), 1274126177);
  return ((bits ^ (bits >>> 16)) >>> 0) / 4294967296 - 0.5;
}

function buildTexture(response, worn) {
  const offsets = new Int8Array(textureSize * textureSize);
  for (let y = 0; y < textureSize; y++) {
    for (let x = 0; x < textureSize; x++) {
      const speckle = grain(x, y) + 2 * grain(x >> 1, y >> 1);
      const stroke = grain(x >> 3, y);
      const band = Math.cos((x + 2 * y) * 2 * Math.PI / textureSize);
      const glint = response.kind === 'metal' ? Math.max(0, band) ** 3 : band;
      const light = response.grain * 9 * speckle + response.brush * 13 * stroke
        + response.sheen * 16 * glint + (worn ? response.wear * (8 + 6 * stroke) : 0);
      offsets[y * textureSize + x] = Math.min(15, Math.max(-16, Math.round(light)));
    }
  }
  return offsets;
}

// Both views light the same authored albedo. Cast metal catches a broad rim
// on the bevels, while the grip stays matte and painted faces retain their hue.
export function emitterSurfaceLight(material, incidence, facing) {
  const response = getSurfaceResponse(material);
  if (!response) return null;
  const diffuse = .5 + .5 * Math.max(-1, Math.min(1, incidence));
  const rim = (1 - Math.min(1, Math.abs(facing))) ** 2;
  if (response.kind === 'metal') return .60 + .49 * diffuse + .16 * rim;
  if (response.kind === 'polymer') return .71 + .25 * diffuse;
  return .77 + .31 * diffuse + .06 * rim;
}

function emitterTexture(response, worn) {
  const key = response.kind + (worn ? '-worn' : '');
  if (emitterTextures.has(key)) return emitterTextures.get(key);
  const offsets = new Int8Array(textureSize * textureSize);
  for (let y = 0; y < textureSize; y++) {
    for (let x = 0; x < textureSize; x++) {
      const fine = grain(x, y);
      const fleck = grain(x >> 1, y >> 1);
      const cast = grain(x >> 2, y >> 2);
      let tone;
      if (response.kind === 'metal') tone = 4 * fine + 6 * fleck + 4 * cast;
      else if (response.kind === 'polymer') tone = 7 * fine + 9 * fleck;
      else tone = 5 * fine + 3 * fleck + 4 * cast;
      if (worn) tone += 4;
      offsets[y * textureSize + x] = Math.max(-16, Math.min(15, Math.round(tone)));
    }
  }
  emitterTextures.set(key, offsets);
  return offsets;
}

export function heldTexture(material, emitter = false) {
  const response = getSurfaceResponse(material);
  if (!response) return null;
  const worn = material === 'worn' || material.includes('patinaRub');
  if (emitter) return emitterTexture(response, worn);
  const cache = worn ? wornTextures : textures;
  if (!cache.has(response)) cache.set(response, buildTexture(response, worn));
  return cache.get(response);
}

export function colorRamp(color) {
  const channels = new Uint8ClampedArray(32 * 4);
  for (let i = 0; i < 32; i++) {
    const offset = i - 16;
    channels[i*4] = color[0] + offset;
    channels[i*4+1] = color[1] + offset;
    channels[i*4+2] = color[2] + offset;
    channels[i*4+3] = 255;
  }
  return new Uint32Array(channels.buffer);
}
