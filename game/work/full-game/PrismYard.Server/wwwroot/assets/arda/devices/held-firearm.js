import { photograph } from "./studio.js";
import { gloveRig } from "./gloves.js";
import { frontFaceCenter, supportHandForSlot } from "../../../long-hand-pose.js";

const handCache=new Map();

export function heldFirearm(tool,slot,team,scale=720) {
  const contact=supportHandForSlot(slot);
  // Set the base of the palm behind each contact, leaving room for the thumb.
  const upright=slot===22 || slot===28;
  const support=slot===27 ? [0,.05,.177] : contact &&
    [0,contact[1]+(upright ? .022 : 0),contact[2]-(upright ? .04 : .022)];
  const key=(support ? slot : "compact")+"-"+team;
  if (!handCache.has(key)) handCache.set(key,gloveRig(support,team));
  const long=Boolean(support);
  // Off-screen overscan covers the full reload tilt. Project the shot origin
  // through the very same camera so it follows the visible muzzle on swaps.
  const left=-.73, top=long ? .585 : .49;
  const splitReload=tool.mesh.faces.some(f=>f.magazine);
  // The raised reload and the sprint roll can coincide, exposing more cuff.
  const bottom=splitReload ? .57 : long ? .45 : .31;
  const width=Math.ceil((long ? 1.78 : 1.34)*scale), height=Math.ceil((top+bottom)*scale);
  const project=([x,y,z])=>{
    const d=(long ? .445 : .62)+.74*z;
    const focal=(long ? 1.04 : 1.24)/d;
    const u=(x-.643*z)*focal;
    const v=(y+.462*z)*focal;
    return [(u-left)*scale,(top-v)*scale,-.32/d];
  };
  function render(parts,offsetX=0,offsetY=0,w=width,h=height) {
    const {pixels}=photograph(parts,p=>{
      const [x,y,d]=project(p);
      return [x-offsetX,y-offsetY,d];
    },w,h,scale);
    const canvas=document.createElement("canvas");
    canvas.width=w;
    canvas.height=h;
    canvas.getContext("2d").putImageData(new ImageData(pixels,w,h),0,0);
    return canvas;
  }
  const surface=render([tool,handCache.get(key)]);
  const [mx,my]=project(frontFaceCenter(tool.mesh.vertices));
  const sprite={surface,scale,left,top,longTip:[mx,my],gun:true,anchor:long ? .712 : .666};
  if (splitReload) {
    // Keep the normal depth-tested image at rest. Only the first reload of
    // this finish needs separate layers, all using the same projection.
    let layers;
    function split(magazine) {
      const faces=tool.mesh.faces.filter(f=>!!f.magazine===magazine);
      return {materials:tool.materials,mesh:{...tool.mesh,faces}};
    }
    sprite.reloadLayers=()=>layers ??= {
      receiver:render([split(false),gloveRig(support,team,"right")]),
      magazine:render([split(true)],.375*scale,.375*scale,.5*scale,.625*scale),
      support:render([gloveRig(support,team,"left")],0,0,.75*scale,height)
    };
  }
  return sprite;
}
