import base from "../../bases/five-seven.js";
import { paintFiveSeven } from "./paint.js";
import pomegranate from "./pomegranate.js";
import nightHeron from "./night-heron.js";
import switchback from "./switchback.js";
import koi from "./koi.js";
import sunroom from "./sunroom.js";
import cobaltWeave from "./cobalt-weave.js";
import paperKite from "./paper-kite.js";
import moonPassage from "./moon-passage.js";
import terraceSteps from "./terrace-steps.js";
import shellFan from "./shell-fan.js";

const designs=[pomegranate,nightHeron,switchback,koi,sunroom,cobaltWeave,
  paperKite,moonPassage,terraceSteps,shellFan];
export const fiveSevenFinishes=Object.freeze(designs.map(({id,name})=>Object.freeze({id,name})));
const painted=new Map();
export function getFiveSevenFinish(skinId) {
  const design=designs.find(d=>d.id===skinId);
  if(!design) return base;
  if(!painted.has(skinId)) painted.set(skinId,paintFiveSeven(base,design));
  return painted.get(skinId);
}
