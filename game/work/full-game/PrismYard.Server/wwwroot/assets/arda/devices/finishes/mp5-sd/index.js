import base from "../../bases/mp5-sd.js";
import { paintFiveSeven as paintFinish } from "../five-seven/paint.js";
import lanternWalk from "./lantern-walk.js";
import blueMarlin from "./blue-marlin.js";
import saltTerraces from "./salt-terraces.js";
import cinemaSpool from "./cinema-spool.js";
import ridgeGondola from "./ridge-gondola.js";
import woodlandBerry from "./woodland-berry.js";
import umberNautilus from "./umber-nautilus.js";
import readingRoom from "./reading-room.js";
import fallingPixels from "./falling-pixels.js";
import peacockTrain from "./peacock-train.js";

// Clip the illustration to the same triangles the game uses to draw each curved panel.
const fields = new Set([base.skinSurface, base.wrapSkinSurface]);
const faces = base.mesh.faces.flatMap(face => {
  if (!fields.has(face.material) || face.indices.length <= 3) return [face];
  const [first] = face.indices;
  return face.indices.slice(2).map((last, i) => ({
    material: face.material, indices: [first, face.indices[i + 1], last]
  }));
});
const paintable = {...base, mesh: {...base.mesh, faces}};
const designs = [
  lanternWalk,
  blueMarlin,
  saltTerraces,
  cinemaSpool,
  ridgeGondola,
  woodlandBerry,
  umberNautilus,
  readingRoom,
  fallingPixels,
  peacockTrain
];
export const mp5SdFinishes = Object.freeze(designs.map(({id, name}) => Object.freeze({id, name})));
const cache = new Map();

export function getMP5SDFinish(skinId) {
  const design = designs.find(entry => entry.id === skinId);
  if (!design) return base;
  if (!cache.has(skinId)) cache.set(skinId, paintFinish(paintable, design));
  return cache.get(skinId);
}
