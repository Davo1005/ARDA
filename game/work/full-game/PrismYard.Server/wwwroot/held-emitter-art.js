import ember from './assets/economy/finishes/long-emitter-ember.js';
import tide from './assets/economy/finishes/compact-emitter-tide.js';
import aurora from './assets/economy/finishes/primary-aurora.js';
import { getDeviceProp } from './assets/devices/index.js';
import chimeFinishes from './assets/economy/finishes/chime-loom.js';
import { echoPrismFinishes } from './assets/economy/finishes/echo-prism.js';
import mosaicFinishes from './assets/economy/finishes/mosaic-halo.js';
import lunarFinishes from './assets/economy/finishes/lunar-shuttle.js';
import chorusFinishes from './assets/economy/finishes/chorus-knot.js';
import lanternFinishes from './assets/economy/finishes/lantern-fold.js';
import { studyPanelUV } from './held-study-pose.js';
import { bandUV } from './gear-look/mosaic-lunar/view.js';
import { heldStudies } from './assets/devices/held/studies.js';
import { heldStudies as mosaicLunarStudies } from './assets/devices/held/mosaic-lunar/studies.js';
import { heldStudies as chorusLanternStudies } from './assets/devices/held/chorus-lantern/studies.js';
import * as echoPixels from './gear-look/echo-preview-pixels.js';
import * as chimePixels from './gear-look/chime-preview-pixels.js';
import * as mosaicPixels from './gear-look/mosaic-preview-pixels.js';
import * as lunarPixels from './gear-look/lunar-preview-pixels.js';
import * as chorusPixels from './gear-look/chorus-preview-pixels.js';
import * as lanternPixels from './gear-look/lantern-preview-pixels.js';
import { longHeldContacts } from './long-hand-pose.js';

const finishes = { ember, tide, aurora };
const heldDirectory = new URL('./assets/devices/held/', import.meta.url);
const mosaicLunarDirectory = new URL('mosaic-lunar/', heldDirectory);
const chorusLanternDirectory = new URL('chorus-lantern/', heldDirectory);
const studies = new Map([
  [9, { finishes: echoPrismFinishes, directory: heldDirectory, study: heldStudies[9], preview: echoPixels }],
  [10, { finishes: chimeFinishes, directory: heldDirectory, study: heldStudies[10], preview: chimePixels }],
  [11, { finishes: mosaicFinishes, directory: mosaicLunarDirectory, study: mosaicLunarStudies[11], preview: mosaicPixels }],
  [12, { finishes: lunarFinishes, directory: mosaicLunarDirectory, study: mosaicLunarStudies[12], preview: lunarPixels }],
  [13, { finishes: chorusFinishes, directory: chorusLanternDirectory, study: chorusLanternStudies[13], preview: chorusPixels }],
  [14, { finishes: lanternFinishes, directory: chorusLanternDirectory, study: chorusLanternStudies[14], preview: lanternPixels }]
]);
const layouts = {
  1: { name: 'long', width: 1.05, grip: longHeldContacts.handR, panel: [265, 188, 295, 96, .44] },
  2: { name: 'compact', width: .98, grip: [500, 320], panel: [225, 132, 162, 53, .66] }
};
const artBySlot = new Map();
const litSprites = new Map();
const studyLoads = new Map();
let loading;
const previewsBySlot = new Map();

export function hasHeldEmitterArt(slot) {
  return slot === 1 || slot === 2 || studies.has(slot);
}

function canvas(width, height) {
  const surface = document.createElement('canvas');
  surface.width = width;
  surface.height = height;
  return surface;
}

async function readImage(file, directory) {
  const image = new Image();
  image.src = new URL(file, directory).href;
  await image.decode();
  return image;
}

async function loadPair(pictureFile, maskFile, size, directory = heldDirectory) {
  const [picture, mask] = await Promise.all([readImage(pictureFile, directory), readImage(maskFile, directory)]);
  if (picture.width !== mask.width || picture.height !== mask.height ||
      (size && (picture.width !== size[0] || picture.height !== size[1]))) {
    throw new Error('Held paint mask size: ' + pictureFile);
  }
  const sample = canvas(mask.width, mask.height).getContext('2d', { willReadFrequently: true });
  sample.drawImage(mask, 0, 0);
  const maskPixels = sample.getImageData(0, 0, mask.width, mask.height).data;
  sample.clearRect(0, 0, picture.width, picture.height);
  sample.drawImage(picture, 0, 0);
  const pixels = sample.getImageData(0, 0, picture.width, picture.height);
  return buildArt(picture, pixels, maskPixels, 4);
}

function buildArt(picture, pixels, maskPixels, maskChannels) {
  const painted = [];
  let totalLight = 0, totalWeight = 0;
  for (let p = 0, m = maskChannels - 1; p < pixels.data.length; p += 4, m += maskChannels) {
    const weight = maskPixels[m] / 255;
    if (!weight || !pixels.data[p + 3]) continue;
    const light = .2126 * pixels.data[p] + .7152 * pixels.data[p + 1] + .0722 * pixels.data[p + 2];
    painted.push({ p, weight, light });
    totalLight += weight * light;
    totalWeight += weight;
  }
  return { picture, pixels, painted, meanLight: totalLight / totalWeight, skins: new Map() };
}

function unpackPreview(encoded, pixelCount) {
  const packed = Uint8Array.from(atob(encoded), byte => byte.charCodeAt(0));
  const values = new Uint8Array(pixelCount);
  let cursor = 0, offset = 0;
  while (cursor < packed.length) {
    const token = packed[cursor++], count = (token & 127) + 1;
    if (token >= 128) {
      values.fill(packed[cursor++], offset, offset + count);
    } else {
      values.set(packed.subarray(cursor, cursor + count), offset);
      cursor += count;
    }
    offset += count;
  }
  return values;
}

function studyLayout(slot, study) {
  return {
    width: slot === 9 ? 1.03 : 1.05, grip: study.gripPx,
    uv: study.panelSectionsPx ? bandUV(study.panelSectionsPx) : studyPanelUV(study.panelQuadPx), study
  };
}

function getStudyPreview(slot) {
  const entry = studies.get(slot);
  if (!entry) return null;
  if (previewsBySlot.has(slot)) return previewsBySlot.get(slot);
  const source = entry.preview;
  layouts[slot] = studyLayout(slot, entry.study);
  const pixels = new ImageData(source.width, source.height);
  const rgba = new Uint32Array(pixels.data.buffer);
  const palette = Uint8Array.from(atob(source.palette), byte => byte.charCodeAt(0));
  const colors = new Uint32Array(palette.buffer);
  const indices = unpackPreview(source.indices, rgba.length);
  for (let i = 0; i < indices.length; i++) rgba[i] = colors[indices[i]];
  const preview = buildArt(null, pixels, unpackPreview(source.mask, rgba.length), 1);
  previewsBySlot.set(slot, preview);
  return preview;
}

export function prepareHeldEmitterArt() {
  if (!loading) {
    loading = Promise.allSettled([1, 2].map(async slot => {
      const name = layouts[slot].name;
      artBySlot.set(slot, await loadPair(name + '-held.webp', name + '-panel.png'));
    }));
    for (const slot of studies.keys()) prepareHeldStudy(slot);
  }
  return loading;
}

// Preloading and selection share one picture/mask decode.
export function prepareHeldStudy(slot) {
  if (!studyLoads.has(slot)) {
    const entry = studies.get(slot);
    if (!entry) return Promise.resolve(false);
    const { directory, study } = entry;
    const loadingStudy = loadPair(study.picture, study.mask, study.size, directory).then(art => {
      layouts[slot] = studyLayout(slot, study);
      artBySlot.set(slot, art);
      return true;
    }).catch(() => {
      // Keep drawing the embedded artwork while the selected study awaits a retry.
      setTimeout(() => studyLoads.delete(slot), 2000);
      return false;
    });
    studyLoads.set(slot, loadingStudy);
  }
  return studyLoads.get(slot);
}

// These are the contours of the visible glove in the compact study. Reuse
// its fingers on Long's separate grip, with the near housing in front.
function drawLongGloves(ctx, compactPicture) {
  const palm = 'M489 302 Q491 263 531 268 Q571 267 641 285 Q678 292 687 256 ' +
    'Q727 267 758 314 L815 405 Q850 406 884 444 L960 492 V540 H620 ' +
    'Q628 478 613 421 Q606 393 585 378 Q538 368 508 343 Q483 326 489 302 Z';
  const glove = new Path2D(palm +
    'M410 327 Q428 329 432 399 Q403 405 386 388 Q371 355 392 337 Z ' +
    'M435 401 Q453 402 465 468 Q442 483 419 463 Q395 440 406 416 Z ' +
    'M457 476 Q469 475 475 518 Q451 523 440 512 Q430 491 436 476 Z');
  ctx.save();
  ctx.clip(new Path2D('M0 0 H580 L570 410 Q565 480 531 536 L540 583 L601 619 L603 640 H960 V740 H0 Z'));
  ctx.translate(...longHeldContacts.handR);
  ctx.scale(.74, .74);
  ctx.translate(-477, -301);
  ctx.clip(glove);
  ctx.drawImage(compactPicture, 0, 0);
  ctx.restore();

  // Mirror the original textile palm behind the forward contact. Both arms
  // are baked into this sprite before scene lighting or transient movement.
  ctx.save();
  ctx.globalCompositeOperation = 'destination-over';
  ctx.translate(...longHeldContacts.handL);
  ctx.rotate(-.85);
  ctx.scale(-.64, .64);
  ctx.translate(-538, -298);
  ctx.save();
  ctx.clip(new Path2D('M489 302 Q491 263 531 268 Q571 267 641 285 ' +
    'Q700 272 755 315 L815 405 Q839 407 879 443 Q810 453 743 509 L708 542 ' +
    'H621 Q627 480 613 421 Q606 394 585 378 Q535 365 508 343 Q483 326 489 302Z'));
  ctx.drawImage(compactPicture, 0, 0);
  ctx.restore();
  ctx.save();
  ctx.clip(new Path2D('M628 525 Q688 435 814 405 Q1002 462 1440 792 L1280 1080 Q824 755 628 525Z'));
  const cuffLight = ctx.createLinearGradient(665,545,850,418);
  cuffLight.addColorStop(0,'#202229');
  cuffLight.addColorStop(.53,'#383c45');
  cuffLight.addColorStop(1,'#25282f');
  ctx.fillStyle = cuffLight;
  ctx.fillRect(620,395,840,700);
  ctx.restore();
  // Only the thumb pad comes in front of the device's lower rim.
  ctx.globalCompositeOperation = 'source-over';
  ctx.clip(new Path2D('M489 302 Q488 274 514 268 Q540 263 573 276 ' +
    'Q584 299 562 326 Q542 342 521 332 Q499 321 489 302Z'));
  ctx.drawImage(compactPicture, 0, 0);
  ctx.restore();
}

function panelPattern(slot, skinId) {
  const catalog = studies.get(slot)?.finishes ?? finishes;
  const finish = catalog[skinId];
  const tile = canvas(128, 128);
  const ctx = tile.getContext('2d', { willReadFrequently: true });
  ctx.scale(tile.width, tile.height);
  ctx.fillStyle = finish?.palette.ground ?? getDeviceProp(slot).materials.skinPanel.color;
  ctx.fillRect(0, 0, 1, 1);
  for (const { ink, uv } of finish?.patches ?? []) {
    ctx.fillStyle = finish.palette[ink];
    ctx.beginPath();
    ctx.moveTo(...uv[0]);
    for (const point of uv.slice(1)) ctx.lineTo(...point);
    ctx.closePath();
    ctx.fill();
  }
  return ctx.getImageData(0, 0, tile.width, tile.height);
}

function paintedSurface(art, slot, skinId) {
  if (art.skins.has(skinId)) return art.skins.get(skinId);
  const { pixels, painted, meanLight } = art;
  const result = new ImageData(new Uint8ClampedArray(pixels.data), pixels.width, pixels.height);
  const pattern = panelPattern(slot, skinId);
  const layout = layouts[slot];
  const sourceScale = layout.study ? layout.study.size[0] / pixels.width : 1;
  const panelUV = layout.uv ?? ((x, y) => {
    const [left, top, width, height, slope] = layout.panel;
    return [(x - left) / width, (y - top - (x - left) * slope) / height];
  });
  for (const { p, weight, light } of painted) {
    const x = (p / 4) % pixels.width, y = Math.floor(p / 4 / pixels.width);
    const [u, v] = panelUV((x + .5) * sourceScale - .5, (y + .5) * sourceScale - .5);
    const col = Math.floor((u - Math.floor(u)) * pattern.width);
    const row = Math.floor((v - Math.floor(v)) * pattern.height);
    const ink = (col + row * pattern.width) * 4;
    for (let channel = 0; channel < 3; channel++) {
      const color = pattern.data[ink + channel] * light / meanLight;
      result.data[p + channel] = pixels.data[p + channel] * (1 - weight) + color * weight;
    }
  }
  const surface = canvas(pixels.width, pixels.height);
  const ctx = surface.getContext('2d');
  ctx.putImageData(result, 0, 0);
  if (slot === 1) drawLongGloves(ctx, artBySlot.get(2).picture);
  art.skins.set(skinId, surface);
  return surface;
}

export function heldEmitterSprite(slot, skinId, exposure) {
  if (studies.has(slot) && !artBySlot.has(slot)) prepareHeldStudy(slot);
  const fullArt = artBySlot.get(slot);
  const art = fullArt ?? getStudyPreview(slot);
  if (!art || (slot === 1 && !artBySlot.has(2))) return null;
  const key = [slot, skinId, exposure, !fullArt].join('/');
  if (litSprites.has(key)) return litSprites.get(key);
  const painted = paintedSurface(art, slot, skinId);
  let surface = painted;
  if (exposure < 1) {
    surface = canvas(painted.width, painted.height);
    const ctx = surface.getContext('2d');
    const shaded = painted.getContext('2d').getImageData(0, 0, surface.width, surface.height);
    const gain = Uint8ClampedArray.from({ length: 256 }, (_, value) => value * exposure);
    for (let p = 0; p < shaded.data.length; p += 4) {
      shaded.data[p] = gain[shaded.data[p]];
      shaded.data[p + 1] = gain[shaded.data[p + 1]];
      shaded.data[p + 2] = gain[shaded.data[p + 2]];
    }
    ctx.putImageData(shaded, 0, 0);
  }
  const { width, grip } = layouts[slot];
  const scale = surface.width / width;
  // The common hand socket is 0.22 units above the bottom of the canvas.
  // Keep the cropped sleeve and rear edge below the viewport through recoil.
  const study = layouts[slot].study;
  const studyScale = study ? surface.width / study.size[0] : 1;
  const sprite = { surface, scale, left: -grip[0] * studyScale / scale,
    top: grip[1] * studyScale / scale - .06, study, studyScale };
  if (slot === 1) {
    sprite.longCell = [317, 192, 1];
    // Center of the front cap in the 960 × 640 authored cutout.
    sprite.longTip = [11, 53];
  }
  if (litSprites.size >= 8) litSprites.delete(litSprites.keys().next().value);
  litSprites.set(key, sprite);
  return sprite;
}
