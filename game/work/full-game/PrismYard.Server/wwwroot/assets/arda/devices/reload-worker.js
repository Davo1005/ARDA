import { reloadImages } from "./firearm-studio.js";
import { getAK47Finish } from "./finishes/ak-47/index.js";
import { getM4A4Finish } from "./finishes/m4a4/index.js";

// Pass only identifiers and camera inputs in, then transfer the pixel
// buffers back. Cloning a painted mesh would stall the main thread.
async function reloadModel({slot,skinId}) {
  switch (slot) {
    case 19: return getM4A4Finish(skinId);
    case 22:
      if (skinId==="aug") return (await import("./bases/aug.js")).default;
      return (await import("./finishes/aug/index.js")).getFinish(skinId);
    case 24:
      if (skinId==="mp5-sd") return (await import("./bases/mp5-sd.js")).default;
      return (await import("./finishes/mp5-sd/index.js")).getMP5SDFinish(skinId);
    case 25:
      if (skinId==="tec-9") return (await import("./bases/tec-9.js")).default;
      return (await import("./finishes/tec-9/index.js")).getTec9Finish(skinId);
    case 26:
      if (skinId==="ump-45") return (await import("./bases/ump-45.js")).default;
      return (await import("./finishes/ump-45/index.js")).getUmp45Finish(skinId);
    case 27:
      if (skinId==="awp") return (await import("./bases/awp.js")).default;
      return (await import("./finishes/awp/index.js")).getAwpFinish(skinId);
    case 28:
      if (skinId==="mp7") return (await import("./bases/mp7.js")).default;
      return (await import("./finishes/mp7/index.js")).getMP7Finish(skinId);
    case 29:
      if (skinId==="famas") return (await import("./bases/famas.js")).default;
      return (await import("./finishes/famas/index.js")).getFAMASFinish(skinId);
    case 30:
      if (skinId==="galil-ar") return (await import("./bases/galil-ar.js")).default;
      return (await import("./finishes/galil-ar/index.js")).getGalilARFinish(skinId);
    case 33: return getAK47Finish(skinId);
    default: throw new Error("Unsupported split reload");
  }
}

self.onmessage=async ({data})=>{
  try {
    const tool=await reloadModel(data);
    if (tool.mesh.id!==data.skinId) throw new Error("Reload finish mismatch");
    const layers=reloadImages(tool,data);
    self.postMessage(layers,Object.values(layers).map(image=>image.pixels.buffer));
  } catch {
    // An unavailable dynamic module must release the queued job, too.
    self.postMessage(null);
  }
};
