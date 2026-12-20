import {paintValley} from "./valley-signals.js";

// The station faces +Z. The central plateau in the original photograph sits
// straight ahead at yaw 0, with the warmer foothills to the player's right.
const horizonRow = 688 / 724;
const verticalSlope = .74;
const stripWidth = 8;
const gutter = 32;
const turn = 2 * Math.PI;

function makeRing(image) {
  const overlap = Math.round(image.naturalWidth * .12);
  const ring = document.createElement("canvas");
  ring.width = image.naturalWidth - overlap;
  ring.height = image.naturalHeight;
  const paint = ring.getContext("2d");
  paint.drawImage(image, 0, 0);

  // Join the two ends behind the station. The sunlit and shaded ends blend
  // across a short azimuth, leaving the centre of the source untouched.
  const blend = document.createElement("canvas");
  blend.width = overlap;
  blend.height = ring.height;
  const edge = blend.getContext("2d");
  edge.drawImage(image, ring.width, 0, overlap, ring.height, 0, 0, overlap, ring.height);
  const fade = edge.createLinearGradient(0, 0, overlap, 0);
  fade.addColorStop(0, "#000");
  fade.addColorStop(1, "transparent");
  edge.globalCompositeOperation = "destination-in";
  edge.fillStyle = fade;
  edge.fillRect(0, 0, overlap, ring.height);
  paint.drawImage(blend, 0, 0);
  paintValley(paint, ring.width, ring.height, verticalSlope);

  // Continue both edges from the opposite side. Splitting a strip across
  // two fractional destination rectangles let the underlying sky show.
  const padded = document.createElement("canvas");
  padded.width = ring.width + gutter * 2;
  padded.height = ring.height;
  const wrap = padded.getContext("2d");
  wrap.drawImage(ring, gutter, 0);
  wrap.drawImage(ring, gutter - ring.width, 0);
  wrap.drawImage(ring, gutter + ring.width, 0);
  return padded;
}

// Each strip samples the same finished image. Once the destination canvas
// switches to software, sampling a GPU canvas can read the whole ring back
// for every strip. Snapshot the joined pixels once while loading the scene.
async function prepareRing(image) {
  const ring = makeRing(image);
  if (typeof createImageBitmap !== "function") return ring;
  try {
    const pixels = ring.getContext("2d").getImageData(0, 0, ring.width, ring.height);
    return await createImageBitmap(pixels);
  } catch {
    // A cross-origin image can still be drawn when pixel access is denied.
    return ring;
  }
}

export async function loadStationPanorama(url) {
  const image = new Image();
  image.src = url;
  try {
    await image.decode();
  } catch {
    return null;
  }
  const ring = await prepareRing(image);
  const centre = image.naturalWidth / 2;
  const period = ring.width - gutter * 2;

  return function drawStationPanorama(ctx, width, horizon, focal, yaw) {
    // Keep narrow previews inside the padded source too.
    const step = Math.max(1, Math.min(stripWidth, Math.floor(focal * turn * gutter / period)));
    for (let x = 0; x < width; x += step) {
      const right = Math.min(width, x + step);
      const leftAngle = Math.atan((x - width / 2) / focal);
      const rightAngle = Math.atan((right - width / 2) / focal);
      const start = centre + (yaw + leftAngle) * period / turn;
      const u = (start % period + period) % period + gutter;
      const span = (rightAngle - leftAngle) * period / turn;
      const imageHeight = verticalSlope * focal / Math.cos((rightAngle + leftAngle) / 2);
      const top = horizon - horizonRow * imageHeight;
      if (top > 0) ctx.drawImage(ring, u, 0, span, 1, x, 0, right - x, top + 1);
      ctx.drawImage(ring, u, 0, span, ring.height, x, top, right - x, imageHeight);
    }
  };
}
