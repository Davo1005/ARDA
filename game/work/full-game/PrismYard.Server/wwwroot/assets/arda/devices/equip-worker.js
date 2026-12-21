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
  [27,[sniper,async id=>(await import("./finishes/awp/index.js")).getAwpFinish(id)]],
  [33,[wood,async id=>(await import("./finishes/ak-47/index.js")).getAK47Finish(id)]],
  [35,[knife,async id=>(await import("./finishes/chroma-crescent/index.js")).getChromaCrescentFinish(id)]]
]);

self.onmessage=async ({data})=>{
  const {slot,skin,team,scale,support}=data;
  try {
    const [base,paint]=models.get(slot);
    const tool=skin ? await paint(skin) : base;
    let image;
    if (slot===35) {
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
