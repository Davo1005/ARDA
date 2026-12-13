import {applyEastFacade} from "./east-facade.js";
import {applyEastPaving} from "./east-paving.js";
import {applyEastShadows} from "./east-shadows.js";
import {eastWaterFaces} from "./east-water.js";

// World metres on the east shop's recessed south threshold. The reflected
// door sits 0.8 mm above the water body in the original Tokyo scene.
const height = -.038;
const bounds = Object.freeze({minX:13.67,maxX:16.08,minZ:5.90,maxZ:6.68});
const tolerance = 1e-6;
const asphaltTile = new URL("./east-asphalt.webp", import.meta.url).href;
const wingTile = new URL("./east-wing-surface.webp", import.meta.url).href;

function mineralWings(mesh) {
  if (mesh.id !== "tokyo-shopfronts") return mesh;
  const faces = mesh.faces.map(face => {
    if (face.material !== "cream") return face;
    const points = face.indices.map(index => mesh.vertices[index]);
    if (!points.every(([x,y,z]) => Math.abs(z-7.35) < tolerance &&
        y >= -tolerance && y <= 3.04+tolerance)) return face;
    // The street corner and the left return overlap by one centimetre.
    // Their original faces share the same world-space projection.
    const left = points.every(([x]) => x >= 11.60-tolerance && x <= 13.66+tolerance);
    const right = points.every(([x]) => x >= 16.12-tolerance && x <= 18.15+tolerance);
    return left || right ? {...face,material:"east-wing-mineral"} : face;
  });
  return {...mesh,faces};
}

function applyRoadAggregate(original) {
  const materials = {...original};
  for (const id of Object.keys(original)) {
    // The paving mesh keeps separate material IDs for sun and cast shadow.
    // Where paint has worn through, sample that same road's colour and UVs.
    const substrate = id.endsWith("-bare") ? id.slice(0,-5).replace("stripe","asphalt") : id;
    if (!/^(?:east-)?(?:market-)?asphalt(?:-\d+)?$/.test(substrate)) continue;
    const road = original[substrate];
    if (!road?.surface) continue;
    materials[id] = {...road, surface:{...road.surface, tileUrl:asphaltTile, metres:3.20, strength:.94}};
  }
  return materials;
}

function isThresholdWater(face) {
  return face.points.length >= 3 && face.points.every(([x,y,z]) =>
    x >= bounds.minX - tolerance && x <= bounds.maxX + tolerance &&
    z >= bounds.minZ - tolerance && z <= bounds.maxZ + tolerance &&
    y >= height - tolerance && y <= height + .0008 + tolerance);
}

export function applyMarketMaterials(baseScene) {
  const scene = applyEastFacade(applyEastShadows(applyEastPaving(baseScene)));
  const materials = applyRoadAggregate(scene.materials);
  const cream = materials.cream;
  materials["east-wing-mineral"] = {...cream,surface:{...cream.surface,tileUrl:wingTile,metres:14.50}};
  let source;
  return {...scene, materials, meshes:scene.meshes.map(mineralWings), viewFaces(camera, eye, context) {
    const existing = scene.viewFaces(camera, eye, context);
    const water = existing.filter(isThresholdWater);
    if (!water.length) return existing;
    const first = existing.indexOf(water[0]);
    // The old reflection reuses face objects while the camera is still.
    // Preserve that identity for the water artist's own prepared geometry.
    if (!source || water.length !== source.faces.length ||
        water.some((face,index) => face !== source.faces[index])) {
      source = {height,bounds,faces:water};
    }
    const replacement = eastWaterFaces(camera, eye, source, {...context,lighting:scene.lighting});
    const waterSet = new Set(water);
    return [...existing.slice(0,first), ...replacement,
      ...existing.slice(first+1).filter(face => !waterSet.has(face))];
  }};
}
