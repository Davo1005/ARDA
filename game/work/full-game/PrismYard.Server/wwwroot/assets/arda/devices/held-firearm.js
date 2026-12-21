import { firearmCamera, reloadImages } from "./firearm-studio.js";
import { gloveRig } from "./gloves.js";
import { frontFaceCenter, supportHandForSlot } from "../../../long-hand-pose.js";

const handCache=new Map();

function surfaceFor({width,height,pixels}) {
  const canvas=document.createElement("canvas");
  canvas.width=width;
  canvas.height=height;
  canvas.getContext("2d").putImageData(new ImageData(pixels,width,height),0,0);
  return canvas;
}

// Only the current weapon and the latest swap need work. A late reply
// belongs to the sprite that requested it, never to the current hand.
let worker, active, next, disabled=false;
// Keep the in-flight position occupied until the worker replies, without
// retaining an evicted sprite or allocating canvases for its reply.
const discarded={accept() {}};

export function clearQueuedReload() {
  next=null;
}

function retire(job) {
  if (active===job) active=discarded;
  if (next===job) next=null;
}
function stopWorker() {
  worker?.terminate();
  worker=active=next=null;
  disabled=true;
}

function prepare(job) {
  if (disabled) return;
  if (job.ready()) return clearQueuedReload();
  if (active) {
    next=active===job ? null : job;
    return;
  }
  try {
    if (!worker) {
      worker=new Worker(new URL("./reload-worker.js",import.meta.url),{type:"module"});
      worker.onerror=worker.onmessageerror=stopWorker;
      worker.onmessage=({data})=>{
        if (!data) return stopWorker();
        active.accept(data);
        active=null;
        const queued=next;
        next=null;
        if (queued) prepare(queued);
      };
    }
    active=job;
    worker.postMessage(job.inputs);
  } catch {
    // A blocked worker leaves the same synchronous renderer available.
    stopWorker();
  }
}

export function supportForGrip(slot) {
  const contact=supportHandForSlot(slot);
  // Set the base of the palm behind each contact, leaving room for the thumb.
  const upright=slot===22 || slot===28;
  return slot===27 ? [0,.05,.177] : contact &&
    [0,contact[1]+(upright ? .022 : 0),contact[2]-(upright ? .04 : .022)];
}

export function heldFirearm(tool,slot,team,scale=720,prepared) {
  const support=supportForGrip(slot);
  const key=(support ? slot : "compact")+"-"+team;
  if (!prepared && !handCache.has(key)) handCache.set(key,gloveRig(support,team));
  const long=Boolean(support);
  const splitReload=tool.mesh.faces.some(f=>f.magazine);
  const {left,top,project,render,layers:layout}=firearmCamera(long,splitReload,scale);
  const surface=surfaceFor(prepared ?? render([tool,handCache.get(key)]));
  const [mx,my]=project(frontFaceCenter(tool.mesh.vertices));
  const sprite={surface,scale,left,top,longTip:[mx,my],gun:true,anchor:long ? .712 : .666};
  if (splitReload) {
    sprite.reloadLayout=layout;
    let layers;
    const inputs={slot,skinId:tool.mesh.id,scale,team,support};
    const job={
      inputs,
      ready:()=>!!layers,
      accept:images=>layers ??= {
        receiver:surfaceFor(images.receiver),
        magazine:surfaceFor(images.magazine),
        support:surfaceFor(images.support)
      }
    };
    sprite.prepareReload=()=>prepare(job);
    // Speculative work may use an idle worker, never the pending swap slot.
    sprite.prepareReloadIfIdle=()=>{
      if (worker && !active && !layers) prepare(job);
    };
    sprite.retireReload=()=>retire(job);
    // An immediate reload or a missing worker still draws the correct
    // pose in this frame. A later worker reply cannot overwrite it.
    sprite.reloadLayers=()=>layers ?? job.accept(reloadImages(tool,inputs));
  }
  return sprite;
}
