import { selectedProp } from './loadout-model.js';

// Split the authored four-corner panel along its diagonal. Each half maps
// the same UV corners as the printed mesh, including on a foreshortened side.
export function studyPanelUV([a, b, c, d]) {
  function triangle(start, second, third) {
    const bx = second[0] - start[0], by = second[1] - start[1];
    const cx = third[0] - start[0], cy = third[1] - start[1];
    const determinant = bx * cy - by * cx;
    return (x, y) => {
      x -= start[0];
      y -= start[1];
      return [(x * cy - y * cx) / determinant, (bx * y - by * x) / determinant];
    };
  }
  const upper = triangle(a, b, c), lower = triangle(a, c, d);
  return (x, y) => {
    const [ab, ac] = upper(x, y);
    if (ab >= 0) return [ab + ac, ac];
    const [diagonal, ad] = lower(x, y);
    return [diagonal, diagonal + ad];
  };
}

const overlays = new Map();

function lightBeat(ctx, indicator, color, active) {
  const [x, y] = indicator.centerPx;
  const [rx, ry] = indicator.radiiPx;
  ctx.save();
  ctx.translate(x, y);
  ctx.rotate(indicator.angle ?? 0);
  ctx.scale(rx, ry);
  const glow = ctx.createRadialGradient(-.15, -.20, .02, 0, 0, 1);
  glow.addColorStop(0, active ? '#fff9dc' : color);
  glow.addColorStop(.6, color);
  glow.addColorStop(1, active ? color : '#45494a');
  ctx.fillStyle = glow;
  ctx.beginPath();
  ctx.arc(0, 0, 1, 0, 2 * Math.PI);
  ctx.fill();
  ctx.restore();
}

function lightPrism(ctx, indicator, pose, materials) {
  const [x, y] = indicator.centerPx;
  const vertices = indicator.trianglePx;
  const marked = pose >= 6;
  const phase = (pose % 6 + Number(marked)) * Math.PI / 3;
  const dx = Math.cos(phase) * .18;
  const dy = Math.sin(phase) * .18;
  // Keep the outside of the window stationary. The three internal facets
  // revolve around its off-center reflection, tinted by the actor's mark.
  const hub = [
    x + dx * (vertices[1][0] - vertices[0][0]) + dy * (vertices[2][0] - vertices[0][0]),
    y + dx * (vertices[1][1] - vertices[0][1]) + dy * (vertices[2][1] - vertices[0][1])
  ];
  const colors = [materials.glass.color, materials.glassLight.color, materials.glassShade.color];
  ctx.globalAlpha = marked ? .82 : .63;
  for (let i = 0; i < 3; i++) {
    const next = (i + 1) % 3;
    ctx.fillStyle = colors[(i + Math.floor(pose % 6 / 2)) % 3];
    ctx.beginPath();
    ctx.moveTo(...vertices[i]);
    ctx.lineTo(...vertices[next]);
    ctx.lineTo(...hub);
    ctx.closePath();
    ctx.fill();
  }
}

export function studyPoseOverlay(slot, skinId, pose, study) {
  if (!study.indicators?.length || (slot !== 9 && !pose)) return null;
  const key = [slot, skinId, pose].join('/');
  if (overlays.has(key)) return overlays.get(key);
  const corners = study.indicators.flatMap(indicator => {
    if (indicator.polygonPx) return indicator.polygonPx;
    if (indicator.trianglePx) return indicator.trianglePx;
    const [x, y] = indicator.centerPx, [rx, ry] = indicator.radiiPx;
    const angle = indicator.angle ?? 0;
    const halfWidth = Math.hypot(rx * Math.cos(angle), ry * Math.sin(angle));
    const halfHeight = Math.hypot(rx * Math.sin(angle), ry * Math.cos(angle));
    return [[x - halfWidth, y - halfHeight], [x + halfWidth, y + halfHeight]];
  });
  const x = Math.floor(Math.min(...corners.map(p => p[0]))) - 1;
  const y = Math.floor(Math.min(...corners.map(p => p[1]))) - 1;
  const surface = document.createElement('canvas');
  surface.width = Math.ceil(Math.max(...corners.map(p => p[0]))) - x + 1;
  surface.height = Math.ceil(Math.max(...corners.map(p => p[1]))) - y + 1;
  const ctx = surface.getContext('2d');
  ctx.translate(-x, -y);
  const { materials } = selectedProp(slot, skinId, pose);
  if (slot === 10) {
    study.indicators.forEach((indicator, i) => lightBeat(ctx, indicator, materials[indicator.material].color, i + 1 === pose));
  } else if (slot === 9) {
    lightPrism(ctx, study.indicators[0], pose, materials);
  } else {
    const base = selectedProp(slot, skinId).materials;
    ctx.globalAlpha = .74;
    for (const { material, polygonPx } of study.indicators) {
      if (materials[material].color === base[material].color) continue;
      ctx.fillStyle = materials[material].color;
      ctx.beginPath();
      ctx.moveTo(...polygonPx[0]);
      for (const point of polygonPx.slice(1)) ctx.lineTo(...point);
      ctx.closePath();
      ctx.fill();
    }
  }
  const overlay = { surface, x, y };
  overlays.set(key, overlay);
  return overlay;
}
