import { reloadImages } from "./firearm-studio.js";
import { getAK47Finish } from "./finishes/ak-47/index.js";
import { getM4A4Finish } from "./finishes/m4a4/index.js";

// Pass only identifiers and camera inputs in, then transfer the pixel
// buffers back. Cloning a painted mesh would stall the main thread.
self.onmessage=({data})=>{
  const tool=(data.slot===19 ? getM4A4Finish : getAK47Finish)(data.skinId);
  if (tool.mesh.id!==data.skinId) throw new Error("Reload finish mismatch");
  const layers=reloadImages(tool,data);
  self.postMessage(layers,Object.values(layers).map(image=>image.pixels.buffer));
};
