import {box, face, instance, mesh, strut} from "../../depot/geometry.js";
import map from "../../maps/rio-de-janeiro.json" with {type: "json"};

const gates = [...map.district.gates].sort((a, b) => a.x - b.x);
const [yard, quay] = gates;
const south = map.blocks.find(block => block.id === "district-shop-side-s");
const north = map.blocks.find(block => block.id === "district-shop-side-n");
const southInside = south.z + south.d / 2;
const northInside = north.z - north.d / 2;

function finish(color, cell, kind = "limestone", metres = 1) {
  return {color, surface: {kind, cell, metres, strength: .67}};
}

const materials = {
  "repair-plaster": finish("#9b9d90", 3),
  "repair-joint": finish("#505c58", 3),
  "repair-beam": finish("#655c50", 2),
  "repair-joinery": finish("#75604a", 2),
  "repair-tile": finish("#397477", 3, "wet-tile", .74),
  "repair-tile-dark": finish("#356c70", 3, "wet-tile", .74),
  "repair-sill": finish("#a4a798", 0),
  "repair-shutter": finish("#508482", 2)
};

// Shade the existing inner faces. Exterior plaster, shutters and the ceramic fan
// belong to the original facade and retain their sunlit finishes.
function enclosedMaterial(model, panel) {
  const points = panel.indices.map(index => model.vertices[index]);
  const onPlane = (axis, value) => points.every(p => Math.abs(p[axis] - value) < .001);
  if (panel.material === "bairro-cream" && (onPlane(2, southInside) ||
      onPlane(2, northInside) || onPlane(0, yard.x + .15) || onPlane(0, quay.x - .15))) {
    return "repair-plaster";
  }
  if (panel.material === "bairro-grout" && points.every(p => p[1] < .04)) return "repair-joint";
  if (points.every(p => p[0] > yard.x + .16 && p[0] < quay.x - .16)) {
    if (panel.material === "bairro-wood") return "repair-beam";
    if (panel.material === "bairro-timber") return "repair-joinery";
  }
  return panel.material;
}

function tiledSkirting(model, z, towardRoom) {
  const left = yard.x + .17, right = quay.x - .17;
  const courses = 3, tiles = 20, width = (right - left) / tiles;
  const wallZ = z + towardRoom * .034;
  box(model, "repair-joint", (left + right) / 2, .58, wallZ, right - left, 1.1, .015);
  for (let row = 0; row < courses; row++) {
    for (let col = 0; col < tiles; col++) {
      const x = left + (col + .5) * width;
      const material = (3 * col + row) % 7 === 0 ? "repair-tile-dark" : "repair-tile";
      const y = .045 + row * .36, half = width / 2 - .007, surface = wallZ + towardRoom * .012;
      const points = [[x-half,y,surface],[x+half,y,surface],[x+half,y+.35,surface],[x-half,y+.35,surface]];
      face(model, material, towardRoom > 0 ? points : points.reverse());
    }
  }
  box(model, "repair-tile", (left + right)/2, 1.14, wallZ, right-left, .055, .06);
}

function quayShutters(model) {
  const {x, z, width} = quay;
  for (const sign of [-1, 1]) {
    const shutter = z + sign*(width/2 + .50);
    for (let y=.40; y<2.79; y+=.21) {
      strut(model, "repair-shutter", [x+.286,y,shutter-.32],[x+.286,y,shutter+.32],.055,.065);
    }
  }
}

function clipAtZ(points, edge, sign) {
  const clipped = [];
  for (let i = 0; i < points.length; i++) {
    const a = points[i], b = points[(i + 1) % points.length];
    const aInside = sign * (a[2] - edge) >= 0, bInside = sign * (b[2] - edge) >= 0;
    if (aInside) clipped.push(a);
    if (aInside !== bInside) {
      const t = (edge - a[2]) / (b[2] - a[2]);
      clipped.push([a[0] + t * (b[0] - a[0]), a[1], edge]);
    }
  }
  return clipped;
}

function yardLight(model, shop, direction) {
  // Project the doorway onto each original slab. Its texture and the open grout
  // joints continue across the boundary between the sun patch and the shade.
  const z0 = yard.z - yard.width/2, z1 = yard.z + yard.width/2;
  const x = yard.x + .17, y = .039;
  const height = 3.04 - .15 / 2; // Underside of the authored timber header.
  const dx = -direction[0]/direction[1]*height, dz = -direction[2]/direction[1]*height;
  for (const panel of shop.faces) {
    if (panel.material !== "bairro-granite" && panel.material !== "bairro-wetStone") continue;
    const points = panel.indices.map(index => shop.vertices[index]);
    if (!points.every(p => Math.abs(p[1] - .032) < .001)) continue;
    const left = Math.max(x, Math.min(...points.map(p => p[0])));
    const right = Math.min(x + dx, Math.max(...points.map(p => p[0])));
    if (left >= right) continue;
    const a = dz * (left-x) / dx, b = dz * (right-x) / dx;
    const span = [[left,y,z0+a],[left,y,z1+a],[right,y,z1+b],[right,y,z0+b]];
    const zs = points.map(p => p[2]);
    const patch = clipAtZ(clipAtZ(span, Math.min(...zs), 1), Math.max(...zs), -1);
    if (patch.length >= 3) face(model, "repair-lit-" + panel.material, patch);
  }
}

export function finishRepairHall(district) {
  const detail = mesh("rio-repair-hall-light");
  tiledSkirting(detail, southInside, 1);
  tiledSkirting(detail, northInside, -1);
  for (const gate of gates) {
    box(detail, "repair-sill", gate.x, .026, gate.z, .46, .047, gate.width);
  }
  quayShutters(detail);
  yardLight(detail, district.meshes.find(model => model.id === "rio-district-estaleiro"),
    district.lighting.direction);
  const meshes = district.meshes.map(model => model.id !== "rio-district-estaleiro" ? model : {
    ...model, faces: model.faces.map(panel => ({...panel, material: enclosedMaterial(model, panel)}))
  });
  const sunOnStone = {
    "repair-lit-bairro-granite": {...district.materials["bairro-granite"], color: "#d2bd91"},
    "repair-lit-bairro-wetStone": {...district.materials["bairro-wetStone"], color: "#bbac8a"}
  };
  return {...district, materials: {...district.materials, ...materials, ...sunOnStone},
    meshes: [...meshes, detail], instances: [...district.instances, instance(detail.id, 0, 0, 0)]};
}
