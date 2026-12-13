// The plate makes one complete turn. Its bridge and tiled waterfront face the
// game's south bank, on the same bearing as the original three sailboats.
const fullTurn = 2 * Math.PI;
const riverCentre = 725 / 4096;
const horizonRow = 568 / 724;
const verticalSlope = 0.57;
const stripSize = 10;
const plateUrl = new URL("./opposite-bank.webp", import.meta.url);

async function loadBank() {
  const image = new Image();
  image.src = plateUrl.href;
  await image.decode();
  return image;
}

function bankPainter(image) {
  let projection = [];
  let lastWidth, lastFocal, lastHorizon;
  return function drawBank(ctx, width, horizon, focal, yaw) {
    if (width !== lastWidth || focal !== lastFocal || horizon !== lastHorizon) {
      projection = [];
      for (let x = 0; x < width; x += stripSize) {
        const right = Math.min(width, x + stripSize);
        const leftAngle = Math.atan((x - width / 2) / focal);
        const rightAngle = Math.atan((right - width / 2) / focal);
        const scale = focal * verticalSlope / Math.cos((leftAngle + rightAngle) / 2);
        projection.push({
          x, width: right - x, top: horizon - horizonRow * scale, height: scale,
          offset: leftAngle / fullTurn * image.width,
          span: (rightAngle - leftAngle) / fullTurn * image.width
        });
      }
      lastWidth = width;
      lastFocal = focal;
      lastHorizon = horizon;
    }
    const centre = (riverCentre + (yaw - Math.PI) / fullTurn) * image.width;
    for (const strip of projection) {
      const u = ((centre + strip.offset) % image.width + image.width) % image.width;
      const first = Math.min(strip.span, image.width - u);
      const firstWidth = strip.width * first / strip.span;
      drawStrip(u, first, strip.x, firstWidth);
      if (first < strip.span) drawStrip(0, strip.span - first, strip.x + firstWidth, strip.width - firstWidth);

      function drawStrip(from, span, x, w) {
        if (strip.top > 0) ctx.drawImage(image, from, 0, span, 1, x, 0, w, strip.top);
        ctx.drawImage(image, from, 0, span, image.height, x, strip.top, w, strip.height);
        const bottom = strip.top + strip.height;
        if (bottom < ctx.canvas.height) {
          ctx.drawImage(image, from, image.height - 1, span, 1, x, bottom, w, ctx.canvas.height - bottom);
        }
      }
    }
  };
}

// Keep the entire previous scene available during loading. Only the old flat
// land silhouette in the river mesh overlaps the new distant shoreline.
export function withOppositeBank(scene) {
  let ready;
  return {...scene, async prepareBackground() {
    ready ??= loadBank().then(image => ({
      ...scene,
      meshes: scene.meshes.map(mesh => mesh.id === "lisbon-tejo-horizon"
        ? {...mesh, faces: mesh.faces.filter(face => face.material !== "farHill")}
        : mesh),
      drawBackground: bankPainter(image)
    })).catch(() => {
      ready = undefined;
      return scene;
    });
    return ready;
  }};
}
