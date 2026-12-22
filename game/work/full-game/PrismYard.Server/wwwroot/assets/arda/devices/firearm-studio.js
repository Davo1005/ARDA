import { photograph } from "./studio.js";
import { gloveRig } from "./gloves.js";

// The held view and the background renderer must agree to the pixel,
// including the off-screen cuff margin and the origin of each layer.
const longLayers={left:0,top:0,magazineTop:.375,palmWidth:.75};
const shortLayers={left:.3125,top:.125,magazineTop:.3125,palmWidth:.9375};

export function firearmCamera(long,splitReload,scale) {
  const left=-.73, top=long ? .585 : .49;
  const bottom=long ? (splitReload ? .57 : .45) : .31;
  const layers=long ? longLayers : shortLayers;
  const width=Math.ceil((long ? 1.78 : 1.34)*scale), height=Math.ceil((top+bottom)*scale);
  const project=([x,y,z])=>{
    const d=(long ? .445 : .62)+.74*z;
    const focal=(long ? 1.04 : 1.24)/d;
    const u=(x-.643*z)*focal;
    const v=(y+.462*z)*focal;
    return [(u-left)*scale,(top-v)*scale,-.32/d];
  };
  function render(parts,offsetX=0,offsetY=0,w=width,h=height) {
    return photograph(parts,p=>{
      const [x,y,d]=project(p);
      return [x-offsetX,y-offsetY,d];
    },w,h,scale,false,offsetX,offsetY);
  }
  return {left,top,width,height,project,render,layers};
}

export function reloadImages(tool,{support,team,scale,slot}) {
  const camera=firearmCamera(Boolean(support),true,scale);
  const {left,top,magazineTop,palmWidth}=camera.layers;
  // The moving pistol cuff needs more room than the resting hand. Trim
  // transparent borders on the receiver and support glove at both scales.
  const height=Math.ceil((camera.top+(support ? .57 : .8125)-top)*scale);
  const width=Math.ceil((1.78-left)*scale);
  const render=(parts,w=width)=>camera.render(parts,left*scale,top*scale,w,height);
  function split(magazine) {
    const faces=tool.mesh.faces.filter(f=>!!f.magazine===magazine);
    return {materials:tool.materials,mesh:{...tool.mesh,faces}};
  }
  // A bullpup magazine sits behind the firing hand, near the bottom-right
  // of the projection. Keep the common origin and cover its whole silhouette.
  const rear=slot===22 || slot===29;
  const magazineWidth=(rear ? .75 : .5)*scale;
  const magazineHeight=rear ? height-magazineTop*scale : .625*scale;
  // The upright MP7 grip puts the thumb beyond the usual long-gun crop
  // while the hand moves toward the base of the grip.
  const supportWidth=slot===28 ? .9375 : palmWidth;
  return {
    receiver:render([split(false),gloveRig(support,team,"right")]),
    magazine:camera.render([split(true)],.375*scale,magazineTop*scale,magazineWidth,magazineHeight),
    support:render([gloveRig(support,team,"left")],(supportWidth-left)*scale)
  };
}
