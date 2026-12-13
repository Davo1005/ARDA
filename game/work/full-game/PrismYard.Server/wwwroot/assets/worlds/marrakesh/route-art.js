import {box, face} from "../../depot/geometry.js";
import {finishHouse} from "./architecture.js";

// A common floor grid lets shade from the arcades fall across individual pavers.
function floor(model, material, x0, z0, x1, z1, y) {
  face(model, material, [[x0,y,z0],[x0,y,z1],[x1,y,z1],[x1,y,z0]]);
}

function pave(model, material, left, near, right, far, step) {
  for (let z=near; z<far; z+=step) {
    for (let x=left; x<right; x+=step) {
      floor(model, material, x, z, Math.min(x+step,right), Math.min(z+step,far), -.018);
    }
  }
}

function lozenge(model, material, x, z, radiusX, radiusZ) {
  face(model, material, [[x-radiusX,-.006,z],[x,-.006,z+radiusZ],
    [x+radiusX,-.006,z],[x,-.006,z-radiusZ]]);
}

function fountainMosaic(model) {
  // One eight-sided mosaic follows the basin; each point meets a small amber key.
  const at = (angle,r,y) => [-11+r*Math.cos(angle),y,7+r*Math.sin(angle)];
  for (let i=0; i<8; i++) {
    const angle=i*Math.PI/4, half=Math.PI/8;
    face(model,"deepGlaze",[at(angle-half,2.20,-.012),at(angle+half,2.20,-.012),
      at(angle+half,1.85,-.012),at(angle-half,1.85,-.012)].reverse());
    face(model,"seaGlaze",[at(angle-half,1.84,-.009),at(angle,2.04,-.009),
      at(angle+half,1.84,-.009),at(angle,1.43,-.009)].reverse());
    const [x,,z]=at(angle,2.15,-.006);
    lozenge(model,"honeyGlaze",x,z,.10,.10);
  }
}

export function layMarketRoute(model) {
  // Warm running-bond brick turns to pale pavers at the riad and returns to clay in the street.
  pave(model,"squareEarth",-12,-26,4,-17,1.13);
  pave(model,"marketBrick",-10.05,-17,-3.75,3.4,.52);
  pave(model,"courtStone",-13.6,3.4,-.4,12.61,.46);
  for (const x of [-8.94,-5.27]) {
    floor(model,"deepGlaze",x,-16.95,x+.09,3.36,-.009);
  }
  for (const z of [-13.6,2.42,12.05]) {
    const inside = z>0;
    const left = z>11 ? -11.08 : -9.38;
    const right = z>11 ? -7.32 : -4.62;
    floor(model,"deepGlaze",left,z,right,z+.53,-.012);
    floor(model,"warmWhite",left,z+.09,right,z+.44,-.01);
    for (let x=left+.24; x<right-.16; x+=.46) {
      lozenge(model,inside?"seaGlaze":"honeyGlaze",x,z+.265,.19,.145);
    }
  }
  // The court border turns through four corners. The basin and two thresholds break its rhythm.
  for (const x of [-13.20,-1.15]) {
    floor(model,"deepGlaze",x,3.74,x+.31,12.26,-.012);
    floor(model,"seaGlaze",x+.07,3.74,x+.24,12.26,-.01);
  }
  for(const z of [3.74,11.95]) {
    for(const [left,right] of [[-13.20,-11.12],[-4.57,-.84]]) {
      floor(model,"deepGlaze",left,z,right,z+.31,-.012);
      floor(model,"seaGlaze",left,z+.07,right,z+.24,-.01);
    }
  }
  fountainMosaic(model);
}

// A rectangular alfiz frames the curved opening on each face. The inset tilework
// and the stepped coping remain above or outside the map's clear width and height.
export function frameDoor(model,door) {
  const {x,z,width,height,wallHeight}=door;
  const span=width+.98, top=wallHeight+.11;
  for (const side of [-1,1]) {
    const front=z+side*.51;
    box(model,"sunEarth",x,top,front,span+.14,.33,.21);
    box(model,"deepGlaze",x,top+.09,front+side*.116,span+.07,.065,.038);
    box(model,"warmWhite",x,top-.105,front+side*.115,span+.04,.044,.04);
    for(const hand of [-1,1]) {
      const jamb=x+hand*(width/2+.31);
      box(model,"sunEarth",jamb,(top-.15)/2,front,.24,top-.15,.15);
      box(model,"honeyGlaze",jamb+hand*.08,(top+height)/2,front+side*.087,.048,top-height,.035);
      box(model,"warmWhite",jamb,height-.49,front,.36,.075,.21);
    }
    const course=Math.floor(span/.36);
    for(let index=0;index<course;index++) {
      const u=x+(index+.5-course/2)*.36;
      const fz=front+side*.116;
      const tile=[[u-.072,top,fz],[u,top+.069,fz],[u+.072,top,fz],[u,top-.069,fz]];
      face(model,index%4===0?"honeyGlaze":"seaGlaze",side<0?tile:tile.reverse());
    }
  }
}

export function finishMarketFront(model,house) {
  const {x,z,w,d,h}=house;
  const front=z-d/2-.075;
  for(const hand of [-1,1]) {
    const centre=x+hand*w*.29;
    box(model,"sunEarth",centre,2.13,front,1.43,2.75,.15);
    box(model,"cedar",centre,2.12,front-.087,1.16,2.40,.09);
    box(model,"deepGlaze",centre,2.39,front-.139,.95,1.41,.025);
    for(const offset of [-.30,0,.30]) {
      box(model,"cedar",centre+offset,2.39,front-.17,.061,1.44,.055);
    }
    for(const height of [1.78,2.39,3.0]) {
      box(model,"cedar",centre,height,front-.18,1.02,.062,.065);
    }
    box(model,"warmWhite",centre,1.55,front-.08,1.32,.095,.26);
    box(model,"cedar",centre,3.62,front-.12,1.67,.17,.38);
  }
  // The parapet returns at the street corners, so the silhouette reads from the square.
  for(const edge of [-1,1]) {
    for(let step=0;step<3;step++){
      box(model,"sunEarth",x+edge*(w/2-.38),h+.22+.16*step,front+.33,
        .77-.19*step,.17,.48-.10*step);
    }
  }
}

// The loom house steps down behind the last awning. Its full footprint stays
// enclosed at street level while the recessed roof admits sun into the portal.
export function finishLoomHouse(model,house) {
  const right=house.x+house.w/2;
  const near=house.z-house.d/2, far=house.z+house.d/2, setback=2.55;
  finishHouse(model,{...house,x:house.x-setback/2,w:house.w-setback});
  const x=right-setback/2, sill=1.91;
  box(model,"clay",x,sill/2,house.z,setback,sill,house.d);
  box(model,"sunEarth",x,sill+.055,house.z,setback+.06,.11,house.d);
  const southEnd=-2.34;
  box(model,"clay",x,house.h/2,(near+southEnd)/2,setback,house.h,southEnd-near);
  box(model,"chalk",x,house.h-.10,(near+southEnd)/2,setback+.10,.15,southEnd-near+.07);
  for(const z of [southEnd+.22,-.84,.82,far-.12]) {
    box(model,"cedar",x,sill+.33,z,setback,.15,.13);
    box(model,"cedar",right-.09,sill+.18,z,.14,.36,.13);
  }
}

export function buildSquareFrontage(model) {
  // This street elevation sits outside the existing southern boundary.
  const front=-29.0;
  for(const [centre,width,height,finish] of [[-11.1,7.4,4.45,"rose"],[-3.4,8.0,5.3,"ochre"],[3.8,6.3,4.05,"clay"]]) {
    box(model,finish,centre,height/2,front-1.6,width,height,3.2);
    box(model,"sunEarth",centre,height-.06,front-.02,width+.15,.24,.32);
    box(model,"warmWhite",centre,height-.25,front+.035,width,.062,.13);
    for(const side of [-1,1]) {
      const windowX=centre+side*width*.235, y=height-1.08;
      box(model,"sunEarth",windowX,y,front+.065,1.32,1.35,.17);
      box(model,"umber",windowX,y,front+.162,1.07,1.10,.05);
      for(const offset of [-.38,-.13,.13,.38]) {
        box(model,"cedar",windowX+offset,y,front+.205,.12,1.12,.055);
      }
      box(model,"seaGlaze",windowX,y-.65,front+.13,1.41,.12,.33);
      box(model,"cedar",windowX,y+.68,front+.11,1.47,.12,.41);
    }
    box(model,"rose",centre-width*.29,height+.35,front-1.52,1.71,.70,1.24);
  }
}
