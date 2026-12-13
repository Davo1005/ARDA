import base from "../../bases/ump-45.js";
import { paintFiveSeven } from "../five-seven/paint.js";
import lanternFair from "./lantern-fair.js";
import tapeLoop from "./tape-loop.js";
import splitFig from "./split-fig.js";
import paperback from "./paperback.js";
import moonJelly from "./moon-jelly.js";
import pinwheelPost from "./pinwheel-post.js";
import rainParasol from "./rain-parasol.js";
import blueTram from "./blue-tram.js";
import carouselHorse from "./carousel-horse.js";
import catAtDusk from "./cat-at-dusk.js";

const designs = [
  lanternFair,
  tapeLoop,
  splitFig,
  paperback,
  moonJelly,
  pinwheelPost,
  rainParasol,
  blueTram,
  carouselHorse,
  catAtDusk,
];
export const ump45Finishes = Object.freeze(
  designs.map(({id, name}) => Object.freeze({id, name}))
);

// Subdivide along the renderer's existing triangle fans so the artwork follows each curved face.
const paintFields = new Set([base.skinSurface, base.wrapSkinSurface]);
const faces = base.mesh.faces.flatMap(face => {
  if (!paintFields.has(face.material) || face.indices.length <= 3) return [face];
  return face.indices.slice(2).map((last, index) => ({
    material: face.material, indices: [face.indices[0], face.indices[index + 1], last]
  }));
});
const drawingBase = {...base, mesh: {...base.mesh, faces}};
const painted = new Map();

export function getUmp45Finish(skinId) {
  const design = designs.find(entry => entry.id === skinId);
  if (!design) return base;
  if (!painted.has(skinId)) painted.set(skinId, paintFiveSeven(drawingBase, design));
  return painted.get(skinId);
}
