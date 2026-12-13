import { face } from "../depot/geometry.js";

// Closed bands about a vertical axis. Cap vertices also define the visible
// shoulder of each orb. Distances and centers are in the avatar's local space.
export function orbBands(mesh, center, segments, levels, colors, caps, angleOffset = 0) {
  const loops = levels.map(([height, xRadius, zRadius]) =>
    Array.from({length:segments}, (_, i) => {
      const angle = angleOffset + 2 * Math.PI * i / segments;
      return [center[0] + xRadius * Math.cos(angle), center[1] + height,
        center[2] + zRadius * Math.sin(angle)];
    }));
  face(mesh, caps[0], loops[0]);
  for (let band = 0; band < loops.length - 1; band++) {
    const low = loops[band], high = loops[band + 1];
    for (let i = 0; i < segments; i++) {
      const next = (i + 1) % segments;
      face(mesh, colors(band,i), [low[i],high[i],high[next],low[next]]);
    }
  }
  face(mesh, caps[1], [...loops.at(-1)].reverse());
}
