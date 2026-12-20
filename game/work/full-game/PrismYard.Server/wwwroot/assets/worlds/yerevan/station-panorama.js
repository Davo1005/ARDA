// The station faces +Z. The central plateau in the original photograph sits
// straight ahead at yaw 0, with the warmer foothills to the player's right.
const horizonRow = 688 / 724;
const verticalSlope = .74;
const stripWidth = 8;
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
  return ring;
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

  return function drawStationPanorama(ctx, width, horizon, focal, yaw) {
    for (let x = 0; x < width; x += stripWidth) {
      const right = Math.min(width, x + stripWidth);
      const leftAngle = Math.atan((x - width / 2) / focal);
      const rightAngle = Math.atan((right - width / 2) / focal);
      const start = centre + (yaw + leftAngle) * ring.width / turn;
      const u = (start % ring.width + ring.width) % ring.width;
      const span = (rightAngle - leftAngle) * ring.width / turn;
      const imageHeight = verticalSlope * focal / Math.cos((rightAngle + leftAngle) / 2);
      const top = horizon - horizonRow * imageHeight;
      const first = Math.min(span, ring.width - u);
      const split = x + (right - x) * first / span;
      drawStrip(u, first, x, split - x);
      if (first < span) drawStrip(0, span - first, split, right - split);

      function drawStrip(sourceX, sourceWidth, left, screenWidth) {
        if (top > 0) ctx.drawImage(ring, sourceX, 0, sourceWidth, 1, left, 0, screenWidth, top);
        ctx.drawImage(ring, sourceX, 0, sourceWidth, ring.height, left, top, screenWidth, imageHeight);
      }
    }
  };
}
