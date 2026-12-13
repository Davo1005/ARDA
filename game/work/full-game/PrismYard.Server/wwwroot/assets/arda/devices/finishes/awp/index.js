import base from "../../bases/awp.js";
import { paintFiveSeven } from "../five-seven/paint.js";
import ternFlight from "./tern-flight.js";
import nightFerry from "./night-ferry.js";
import jacquardRunner from "./jacquard-runner.js";
import amberFossil from "./amber-fossil.js";
import marigoldChain from "./marigold-chain.js";
import peacockTrain from "./peacock-train.js";
import glacierCairn from "./glacier-cairn.js";
import longEclipse from "./long-eclipse.js";
import waltzScore from "./waltz-score.js";
import ribbonDancer from "./ribbon-dancer.js";

const designs = [
  ternFlight,
  nightFerry,
  jacquardRunner,
  amberFossil,
  marigoldChain,
  peacockTrain,
  glacierCairn,
  longEclipse,
  waltzScore,
  ribbonDancer,
];
export const awpFinishes = Object.freeze(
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

export function getAwpFinish(skinId) {
  const design = designs.find(entry => entry.id === skinId);
  if (!design) return base;
  if (!painted.has(skinId)) painted.set(skinId, paintFiveSeven(drawingBase, design));
  return painted.get(skinId);
}
