// The bay plate covers the seaward view. Its sole Sugarloaf lies east of north.
const angularWidth = Math.PI;
const centerBearing = -0.18;
const waterlineFraction = 429 / 724;
const stripWidth = 12;

function wrapBay(image) {
  const width = image.naturalWidth, height = image.naturalHeight;
  const shore = height * waterlineFraction;
  const ring = document.createElement("canvas");
  ring.width = 2 * width;
  ring.height = height;
  const ctx = ring.getContext("2d");
  // Use only clear sky and water for the return half of the turn. Both ends
  // meet at the same colour and elevation without introducing another hill.
  for (let half = 0; half < 2; half++) {
    ctx.save();
    if (half) { ctx.translate(ring.width, 0); ctx.scale(-1, 1); }
    ctx.drawImage(image, width*.32, 0, width*.27, height*.37, 0, 0, width, shore);
    ctx.drawImage(image, 0, shore+2, width, height-shore-2, 0, shore, width, height-shore);
    ctx.restore();
  }
  const front = document.createElement("canvas");
  front.width = width;
  front.height = height;
  const paint = front.getContext("2d");
  paint.drawImage(image, 0, 0);
  const edges = paint.createLinearGradient(0, 0, width, 0);
  for (const [position, opacity] of [[0,0], [.065,1], [.935,1], [1,0]]) {
    edges.addColorStop(position, `rgba(0,0,0,${opacity})`);
  }
  paint.globalCompositeOperation = "destination-in";
  paint.fillStyle = edges;
  paint.fillRect(0, 0, width, height);
  ctx.drawImage(front, 0, 0);

  // The last metres of the modeled sea resolve to this shaded material.
  // Keep the photographed shoreline and bring its water into the same light.
  const sea = ctx.createLinearGradient(0, shore, 0, height);
  sea.addColorStop(0, "rgba(74,119,127,0)");
  sea.addColorStop(.025, "rgba(74,119,127,.95)");
  sea.addColorStop(1, "rgba(74,119,127,.55)");
  ctx.fillStyle = sea;
  ctx.fillRect(0, shore, ring.width, height-shore);
  return ring;
}

export async function loadBayBackground(url) {
  const image = new Image();
  image.src = url;
  try {
    await image.decode();
  } catch {
    return null;
  }

  const ring = wrapBay(image);
  const pixelsPerRadian = image.naturalWidth / angularWidth;

  return (ctx, width, horizon, focal, yaw) => {
    const relativeYaw = Math.atan2(Math.sin(yaw - centerBearing), Math.cos(yaw - centerBearing));
    // Project a cylindrical strip with the same focal length as the world.
    // Movement has no parallax at this distance; turning changes bearing.
    for (let x = 0; x < width; x += stripWidth) {
      const right = Math.min(x + stripWidth, width);
      const from = Math.atan((x - width / 2) / focal);
      const to = Math.atan((right - width / 2) / focal);
      const start = image.naturalWidth/2 + (relativeYaw + from) * pixelsPerRadian;
      const sourceX = (start % ring.width + ring.width) % ring.width;
      const sourceWidth = (to - from) * pixelsPerRadian;
      const height = ring.height * focal / (pixelsPerRadian * Math.cos((from + to) / 2));
      const top = horizon - waterlineFraction * height;
      const firstWidth = Math.min(sourceWidth, ring.width - sourceX);
      const screenWidth = (right - x) * firstWidth / sourceWidth;
      ctx.drawImage(ring, sourceX, 0, firstWidth, ring.height, x, top, screenWidth, height);
      if (firstWidth < sourceWidth) {
        ctx.drawImage(ring, 0, 0, sourceWidth-firstWidth, ring.height,
          x+screenWidth, top, right-x-screenWidth, height);
      }
    }
  };
}
