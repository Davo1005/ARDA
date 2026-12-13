import { face, instance, mesh } from "../../depot/geometry.js";

// Sections of a resurfaced utility cut beside the potter's shop. Coordinates in metres.
const sections = [
  [7.05, -4.86, -3.64],
  [7.19, -4.98, -3.30],
  [8.07, -4.94, -3.35],
  [8.61, -5.00, -3.22],
  [9.76, -4.97, -3.28],
  [10.38, -4.90, -3.34],
  [11.63, -4.96, -3.32],
  [12.22, -4.93, -3.43],
  [12.88, -4.81, -3.45],
  [13.03, -4.54, -3.58]
];

function makeRepair() {
  const repair = mesh("tokyo-west-road-repair");
  const rows = sections.map(([z, left, right], index) => {
    // The feathered shoulders rise 12 mm above the old wearing course.
    const height = index === 0 || index === sections.length - 1 ? -.037 : -.026;
    return [[left, -.038, z], [left + .10, height, z],
      [right - .085, height, z], [right, -.038, z]];
  });
  for (let row = 1; row < rows.length; row++) {
    const previous = rows[row - 1], next = rows[row];
    for (const [band, material] of ["roadSeal", "roadAggregate", "roadFrayedEdge"].entries()) {
      face(repair, material, [previous[band], next[band], next[band+1], previous[band+1]]);
    }
  }
  return repair;
}

export function applyWestRoad(scene) {
  const grain = scene.materials.asphalt.surface;
  const repair = makeRepair();
  return {
    ...scene,
    materials: {
      ...scene.materials,
      roadAggregate: {color: "#555c5e", surface: {...grain, metres: 1.47, strength: .95, roughness: .91, specular: .10}},
      roadFrayedEdge: {color: "#666962", surface: {...grain, metres: .88, strength: .95, roughness: .97, specular: .06}},
      roadSeal: {color: "#4c5355", surface: {...grain, metres: 1.2, strength: .41, roughness: .55, specular: .24}}
    },
    meshes: [...scene.meshes, repair],
    instances: [...scene.instances, instance(repair.id, 0, 0, 0)]
  };
}
