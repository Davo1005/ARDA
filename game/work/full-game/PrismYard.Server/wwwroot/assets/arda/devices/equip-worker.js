import { firearmCamera } from "./firearm-studio.js";
import { gloveRig } from "./gloves.js";
import { bladeImage } from "./held-blade.js";
import pistol from "./bases/five-seven.js";
import rifle from "./bases/m4a4.js";
import sniper from "./bases/awp.js";
import wood from "./bases/ak-47.js";
import knife from "./bases/chroma-crescent.js";

// Load illustration modules only for finishes the player actually wears.
const models=new Map([
  [18,[pistol,async id=>(await import("./finishes/five-seven/index.js")).getFiveSevenFinish(id)]],
  [19,[rifle,async id=>(await import("./finishes/m4a4/index.js")).getM4A4Finish(id)]],
  [20,[null,async id=>(await import("./finishes/r8-revolver/index.js")).getFinish(id)]],
  [24,[null,async id=>(await import("./finishes/mp5-sd/index.js")).getMP5SDFinish(id)]],
  [25,[null,async id=>(await import("./finishes/tec-9/index.js")).getTec9Finish(id)]],
  [26,[null,async id=>(await import("./finishes/ump-45/index.js")).getUmp45Finish(id)]],
  [27,[sniper,async id=>(await import("./finishes/awp/index.js")).getAwpFinish(id)]],
  [30,[null,async id=>(await import("./finishes/galil-ar/index.js")).getFinish(id)]],
  [33,[wood,async id=>(await import("./finishes/ak-47/index.js")).getAK47Finish(id)]],
  [35,[knife,async id=>(await import("./finishes/chroma-crescent/index.js")).getChromaCrescentFinish(id)]]
]);

async function selection(slot,skin) {
  const fast=models.get(slot);
  if (fast && skin) return fast[1](skin);
  if (fast?.[0]) return fast[0];
  if (!skin && slot===20) return (await import("./bases/r8-revolver.js")).default;
  if (!skin && slot===24) return (await import("./bases/mp5-sd.js")).default;
  if (!skin && slot===25) return (await import("./bases/tec-9.js")).default;
  if (!skin && slot===26) return (await import("./bases/ump-45.js")).default;
  if (!skin && slot===30) return (await import("./bases/galil-ar.js")).default;
  // Only a returning player can request another slot. Resolve it through the
  // same catalogue as the HUD, never a path constructed from stored data.
  const {catalogBases}=await import("./catalog.js");
  const {prop}=catalogBases.find(item=>item.slot===slot);
  if (!skin) return prop;
  const {finishFamily}=await import("./finishes/registry.js");
  return finishFamily(prop.mesh.id).getModel(skin);
}

self.onmessage=async ({data})=>{
  const {slot,skin,team,scale,support}=data;
  try {
    const tool=await selection(slot,skin);
    let image;
    if (slot>=35) {
      image=bladeImage(tool,slot,team,scale);
    } else {
      const split=tool.mesh.faces.some(face=>face.magazine);
      const camera=firearmCamera(Boolean(support),split,scale);
      image=camera.render([tool,gloveRig(support,team)]);
    }
    self.postMessage({id:tool.mesh.id,image},[image.pixels.buffer]);
  } catch {
    // Let normal selection render this item if a module was unavailable.
    self.postMessage(null);
  }
};
