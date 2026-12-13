import base from "../../bases/tec-9.js";
import { paintFiveSeven as paintFinish } from "../five-seven/paint.js";
import glassDragonfly from "./glass-dragonfly.js";
import amberTransit from "./amber-transit.js";
import coralNursery from "./coral-nursery.js";
import velodrome from "./velodrome.js";
import paperTheatre from "./paper-theatre.js";
import chalkWhale from "./chalk-whale.js";
import prismPost from "./prism-post.js";
import backgammonClub from "./backgammon-club.js";
import amethystSeam from "./amethyst-seam.js";
import wisteriaRain from "./wisteria-rain.js";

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
  glassDragonfly,
  amberTransit,
  coralNursery,
  velodrome,
  paperTheatre,
  chalkWhale,
  prismPost,
  backgammonClub,
  amethystSeam,
  wisteriaRain
];
export const tec9Finishes = Object.freeze(designs.map(({id, name}) => Object.freeze({id, name})));
const cache = new Map();

export function getTec9Finish(skinId) {
  const design = designs.find(entry => entry.id === skinId);
  if (!design) return base;
  if (!cache.has(skinId)) cache.set(skinId, paintFinish(paintable, design));
  return cache.get(skinId);
}
