import base from "../../bases/desert-eagle.js";
import { paintFiveSeven as paintFinish } from "../five-seven/paint.js";
import ginkgoPress from "./ginkgo-press.js";
import porcelainSwell from "./porcelain-swell.js";
import cliffSwifts from "./cliff-swifts.js";
import foyerMarquee from "./foyer-marquee.js";
import oxbowMap from "./oxbow-map.js";
import velvetFig from "./velvet-fig.js";
import brassOrrery from "./brass-orrery.js";
import foldedCrane from "./folded-crane.js";
import tesseraMask from "./tessera-mask.js";
import blueNote from "./blue-note.js";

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
  ginkgoPress,
  porcelainSwell,
  cliffSwifts,
  foyerMarquee,
  oxbowMap,
  velvetFig,
  brassOrrery,
  foldedCrane,
  tesseraMask,
  blueNote
];
export const desertEagleFinishes = Object.freeze(designs.map(({id, name}) => Object.freeze({id, name})));
const cache = new Map();

export function getDesertEagleFinish(skinId) {
  const design = designs.find(entry => entry.id === skinId);
  if (!design) return base;
  if (!cache.has(skinId)) cache.set(skinId, paintFinish(paintable, design));
  return cache.get(skinId);
}
