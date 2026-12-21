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
  const width=Math.ceil((long ? 1.78 : 1.34)*scale), height=Math.ceil((top+.265)*scale);
  const project=([x,y,z])=>{
    const d=(long ? .445 : .62)+.74*z;
    const focal=(long ? 1.04 : 1.24)/d;
    const u=(x-.643*z)*focal;
    const v=(y+.462*z)*focal;
    return [(u-left)*scale,(top-v)*scale,-.32/d];
  };
  const {pixels}=photograph([tool,handCache.get(key)],project,width,height,scale);
  const surface=document.createElement('canvas');
  surface.width=width;
  surface.height=height;
  surface.getContext("2d").putImageData(new ImageData(pixels,width,height),0,0);
  const [mx,my]=project(frontFaceCenter(tool.mesh.vertices));
  return {surface,scale,left,top,longTip:[mx,my],gun:true,anchor:long ? .712 : .666};
}
