import { box, face, mesh } from "../../depot/geometry.js";

// UX/UI 06 · Yerevan Station. The same shell moves from the belt to the glass.
const body = mesh("belt-radio");
const colors = {
  enamel: "#426c6c", enamelShade: "#314e52", enamelEdge: "#668b83",
  rubber: "#283437", rubberEdge: "#425053", recess: "#1d292c",
  brass: "#c3aa78", brassShade: "#8f7957", key: "#e4a454",
  keyEdge: "#bf7844", pilot: "#b9e3c3", clip: "#758383"
};
const materials = Object.fromEntries(Object.entries(colors).map(([id, color]) => [id, { color }]));

// Sections run back to front. Narrower end sections catch light on each bevel.
function casing(x, y, sections, corner, frontMaterial, backMaterial) {
  const loops = sections.map(([z, w, h]) => [
    [-w + corner, -h], [w - corner, -h], [w, -h + corner], [w, h - corner],
    [w - corner, h], [-w + corner, h], [-w, h - corner], [-w, -h + corner]
  ].map(([dx, dy]) => [x + dx, y + dy, z]));
  face(body, backMaterial, [...loops[0]].reverse());
  for (let s = 1; s < loops.length; s++) {
    const back = loops[s - 1], front = loops[s];
    for (let i = 0; i < back.length; i++) {
      const j = (i + 1) % back.length;
      face(body, sections[s][3], [back[i], back[j], front[j], front[i]]);
    }
  }
  face(body, frontMaterial, loops.at(-1));
}

casing(0, 0, [
  [-0.032, 0.053, 0.101], [-0.027, 0.060, 0.108, "rubberEdge"],
  [0.018, 0.060, 0.108, "enamelShade"], [0.026, 0.057, 0.104, "enamelEdge"]
], 0.010, "enamel", "rubber");

// A single inset brass grille has a staggered field of dark vents.
casing(0, -0.025, [[0.026, 0.047, 0.060], [0.030, 0.044, 0.057, "brassShade"]],
  0.008, "brass", "enamel");
for (const [row, width] of [0.046, 0.060, 0.068, 0.068, 0.060, 0.046].entries()) {
  const y = 0.012 - row * 0.014;
  const gap = row % 2 === 0 ? 0.008 : -0.009;
  for (const [left, right] of [[-width / 2, gap - 0.0025], [gap + 0.0025, width / 2]]) {
    box(body, "recess", (left + right) / 2, y, 0.0306, right - left, 0.0048, 0.0012);
  }
}
casing(-0.017, 0.068, [[0.026, 0.021, 0.009], [0.030, 0.019, 0.007, "rubberEdge"]],
  0.003, "recess", "enamel");
box(body, "pilot", -0.023, 0.068, 0.0307, 0.019, 0.0035, 0.0014);

// Soft aerial and its short ferrule give the upper edge an asymmetric silhouette.
casing(0.031, 0.113, [[-0.015, 0.012, 0.010], [0.011, 0.012, 0.010, "rubberEdge"]],
  0.003, "rubber", "rubber");
casing(0.031, 0.149, [[-0.010, 0.007, 0.031], [0.006, 0.007, 0.031, "rubber"]],
  0.004, "rubberEdge", "rubber");

// Rear spring clip leaves a visible gap for the belt.
box(body, "clip", 0, 0.064, -0.041, 0.038, 0.015, 0.020);
casing(0, 0.012, [[-0.055, 0.019, 0.060], [-0.049, 0.021, 0.061, "rubberEdge"]],
  0.007, "clip", "clip");
box(body, "rubber", 0, -0.042, -0.046, 0.030, 0.008, 0.008);

// The thumb key projects around the front corner. Only its cap travels.
box(body, "rubber", -0.059, 0.037, 0.008, 0.014, 0.061, 0.035);
const firstKeyVertex = body.vertices.length;
casing(-0.063, 0.037, [[-0.007, 0.011, 0.025], [0.027, 0.011, 0.025, "keyEdge"],
  [0.031, 0.009, 0.022, "key"]], 0.004, "key", "keyEdge");
for (const y of [0.029, 0.038, 0.047]) {
  box(body, "brassShade", -0.074, y, 0.008, 0.002, 0.002, 0.018);
}

export const beltRadio = {
  mesh: body, materials,
  anchors: { beltClip: [0, 0.058, -0.041], handR: [0, -0.027, -0.005],
    button: [-0.075, 0.037, 0.008], speaker: [0, -0.025, 0.030] }
};

export function poseBeltRadio(press = 0) {
  const travel = 0.006 * Math.max(0, Math.min(1, Number.isFinite(press) ? press : 0));
  if (travel === 0) return beltRadio;
  const vertices = body.vertices.map((point, index) =>
    index < firstKeyVertex ? point : [point[0] + travel, point[1], point[2]]);
  const [x, y, z] = beltRadio.anchors.button;
  return { ...beltRadio, anchors: { ...beltRadio.anchors, button: [x + travel, y, z] },
    mesh: { ...body, vertices } };
}

export default beltRadio;
