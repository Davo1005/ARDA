// North is the centre of the authored cylindrical painting. The horizon and
// its vertical pixel scale come from paint_horizon.py.
const turn = 2 * Math.PI;
const horizonRow = 582;
const artUrl = new URL("./market-horizon.webp", import.meta.url).href;

function projection(image) {
  const pixelsPerRadian = image.naturalWidth / turn;
  return (ctx, width, horizon, focal, yaw) => {
    ctx.save();
    // Only the sky is painted. The renderer owns the ground below eye level.
    ctx.beginPath();
    ctx.rect(0, 0, width, horizon + 1);
    ctx.clip();
    for (let left = 0; left < width; left += 6) {
      const right = Math.min(width, left + 6);
      const a = Math.atan((left - width / 2) / focal);
      const b = Math.atan((right - width / 2) / focal);
      const start = image.naturalWidth / 2 + (yaw + a) * pixelsPerRadian;
      const u = (start % image.naturalWidth + image.naturalWidth) % image.naturalWidth;
      const span = (b - a) * pixelsPerRadian;
      const scale = focal / (pixelsPerRadian * Math.cos((a + b) / 2));
      const top = horizon - horizonRow * scale;
      const beforeSeam = Math.min(span, image.naturalWidth - u);
      // Two fractional destination edges would both blend with the background.
      // Put their shared edge between pixels, as it is for every ordinary strip.
      const split = Math.round(left + (right - left) * beforeSeam / span);
      function paint(source, length, x, screenWidth) {
        if (top > 0) ctx.drawImage(image, source, 0, length, 1, x, 0, screenWidth, top);
        ctx.drawImage(image, source, 0, length, horizonRow + 2, x, top, screenWidth, (horizonRow + 2) * scale);
      }
      if (split > left) paint(u, beforeSeam, left, split - left);
      if (split < right) paint(0, span - beforeSeam, split, right - split);
    }
    ctx.restore();
  };
}

export function applyMarketHorizon(scene) {
  let decoded;
  return {
    ...scene,
    async prepareBackground() {
      const base = scene.prepareBackground ? await scene.prepareBackground() : scene;
      if (!decoded) {
        const image = new Image();
        image.src = artUrl;
        decoded = image.decode().then(() => projection(image)).catch(() => {
          decoded = undefined;
          return null;
        });
      }
      const drawBackground = await decoded;
      return drawBackground ? { ...base, drawBackground } : base;
    }
  };
}
