import base from "../../bases/m4a4.js";
import { paintFiveSeven as paintFinish } from "../five-seven/paint.js";
import cableCrossing from "./cable-crossing.js";
import atlasMoth from "./atlas-moth.js";
import cobaltIris from "./cobalt-iris.js";
import honeyRun from "./honey-run.js";
import breakwater from "./breakwater.js";
import waxGroove from "./wax-groove.js";
import citrusPeel from "./citrus-peel.js";
import glassComet from "./glass-comet.js";
import airLetter from "./air-letter.js";
import rusttail from "./rusttail.js";

// The game's renderer fans the curved side faces into triangles. Paint those
// same triangles so a graphic follows the original bend through both views.
const paintFields=new Set([base.skinSurface,base.wrapSkinSurface]);
const drawingBase={...base,mesh:{...base.mesh,faces:base.mesh.faces.flatMap(face=>{
  if(!paintFields.has(face.material) || face.indices.length<=3) return [face];
  return face.indices.slice(2).map((last,i)=>({material:face.material,
    indices:[face.indices[0],face.indices[i+1],last]}));
})}};
const designs=[cableCrossing, atlasMoth, cobaltIris, honeyRun, breakwater,
  waxGroove, citrusPeel, glassComet, airLetter, rusttail];
export const m4a4Finishes=Object.freeze(designs.map(({id,name})=>Object.freeze({id,name})));
const painted=new Map();
export function getM4A4Finish(skinId) {
  const design=designs.find(d=>d.id===skinId);
  if(!design) return base;
  if(!painted.has(skinId)) painted.set(skinId,paintFinish(drawingBase,design));
  return painted.get(skinId);
}
