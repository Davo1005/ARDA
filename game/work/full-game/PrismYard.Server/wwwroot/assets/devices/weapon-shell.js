import { face } from "../depot/geometry.js";

// Cross-sections of a sealed exterior shell, ordered from the hand toward +Z.
// Each entry gives its position, lower and upper edges, half-width and chamfer.
export function shell(mesh, sections, side, edge, front = edge) {
  const loops = sections.map(([z, bottom, top, halfWidth, cut]) => [
    [-halfWidth + cut, bottom, z], [halfWidth - cut, bottom, z],
    [halfWidth, bottom + cut, z], [halfWidth, top - cut, z],
    [halfWidth - cut, top, z], [-halfWidth + cut, top, z],
    [-halfWidth, top - cut, z], [-halfWidth, bottom + cut, z]
  ]);
  face(mesh, edge, [...loops[0]].reverse());
  for (let section = 1; section < loops.length; section++) {
    const back = loops[section - 1], nose = loops[section];
    for (let i = 0; i < back.length; i++) {
      const next = (i + 1) % back.length;
      const bevel = side === "skinPanel" && i % 2 === 1 ? "skinTrim" : edge;
      face(mesh, i === 2 || i === 6 ? side : bevel,
        [back[i], back[next], nose[next], nose[i]]);
    }
  }
  face(mesh, front, loops.at(-1));
}

// Shallow contrasting flecks sit on the two flat faces of a molded grip.
// Alternating lengths leave most of the matte surface uninterrupted.
export function gripGrain(mesh, sideX, bottom, top, halfSpan) {
  for (const side of [-1, 1]) {
    for (let row = 0; row < 7; row++) {
      const t = (row + 0.5) / 7;
      const z = bottom[0] + (top[0] - bottom[0]) * t;
      const y = bottom[1] + (top[1] - bottom[1]) * t;
      for (let column = 0; column < 3; column++) {
        const offset = ((column - 1) + (row % 2 ? 0.16 : -0.16)) * halfSpan;
        const start = z + offset;
        const length = 0.0025 + 0.0014 * ((row + column) % 3);
        const x = side * sideX;
        const points = [[x,y,start],[x,y+0.0017,start+0.001],
          [x,y+0.0027,start+length],[x,y+0.0009,start+length]];
        face(mesh, (row + column) % 3 ? "grainShade" : "grainLight",
          side > 0 ? points : points.reverse());
      }
    }
  }
}
