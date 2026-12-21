import { photograph } from "./studio.js";
import { gloveRig } from "./gloves.js";

// The held view and the background renderer must agree to the pixel,
// including the off-screen cuff margin and the origin of each layer.
export function firearmCamera(long,splitReload,scale) {
  const left=-.73, top=long ? .585 : .49;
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
    return photograph(parts,p=>{
      const [x,y,d]=project(p);
      return [x-offsetX,y-offsetY,d];
    },w,h,scale);
  }
  return {left,top,width,height,project,render};
}

export function reloadImages(tool,{support,team,scale}) {
  const {render,height}=firearmCamera(true,true,scale);
  function split(magazine) {
    const faces=tool.mesh.faces.filter(f=>!!f.magazine===magazine);
    return {materials:tool.materials,mesh:{...tool.mesh,faces}};
  }
  return {
    receiver:render([split(false),gloveRig(support,team,"right")]),
    magazine:render([split(true)],.375*scale,.375*scale,.5*scale,.625*scale),
    support:render([gloveRig(support,team,"left")],0,0,.75*scale,height)
  };
}
