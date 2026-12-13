import { face, instance, mesh } from "../../depot/geometry.js";
import { worldScene as district } from "./hillside-quarter.js";

const hall = district.meshes.find(part => part.id === "lisbon-mercado-da-encosta");
const backing = mesh("lisbon-market-arch-backing");

// Each stone on the outer ring has a flat front and a soffit. Reuse that exact
// outline on the room side and fill the masonry up to the existing lintel.
function backArch(axis, wallCentre, outward, plaster) {
  const ringPlane = wallCentre + outward * .405;
  const rearPlane = ringPlane - outward * .65;
  const lintelBase = 4.78;
  function onPlane(point, plane, height = point[1]) {
    const copy = [...point];
    copy[axis] = plane;
    copy[1] = height;
    return copy;
  }

  for (const front of hall.faces) {
    const points = front.indices.map(index => hall.vertices[index]);
    if (points.length !== 4 || !points.every(p =>
      Math.abs(p[axis] - ringPlane) < .00001 && p[1] >= 2.65 - .00001 && p[1] < lintelBase)) continue;

    face(backing, front.material, points.map(p => onPlane(p, rearPlane)).reverse());
    const [a, b] = points; // Inner edge of this stone, in the artist's segment order.
    for (const side of [1, -1]) {
      const plane = wallCentre + side * outward * .21;
      const panel = [onPlane(a, plane), onPlane(b, plane),
        onPlane(b, plane, lintelBase), onPlane(a, plane, lintelBase)];
      face(backing, plaster, side === 1 ? panel : panel.reverse());
    }
  }
}

backArch(2, -20, -1, "ivory");
backArch(0, 6, 1, "ochre");
export const marketArchBacking = { mesh: backing, instance: instance(backing.id, 0, 0, 0) };
