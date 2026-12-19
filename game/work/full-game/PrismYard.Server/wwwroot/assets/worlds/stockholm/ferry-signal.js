import {cargoTag,traySeals} from "./catkin.js";
import {emptyClips,handRelease} from "./hand-release.js";
import {face} from "../../depot/geometry.js";

// The ferry emblem connects the nursery to the automated lock.
// All paint and hardware stay inside the original cover.
export const signalMaterials = {
  rimeBrass:{color:"#ffcc73"}, rimeTwine:{color:"#32a081"},
  rimeInsulation:{color:"#dbecdd"}, rimeTray:{color:"#347b72"},
  rimeLeaf:{color:"#bfd97a"}, rimeSeal:{color:"#bd4c32"},
  rimeGate:{color:"#8ab6cc"}, rimeLatch:{color:"#ff5137"},
  rimePulse:{color:"#ffbe3c"}, rimeFunnel:{color:"#ffdd79"}
};

const black="flRubber", grey="flSteel", brass="flCopper", snow="flFrost",
  foam="rimeInsulation",tray="rimeTray",seal="rimeSeal",leaf="rimeLeaf";

function painter(m,point) {
  // Artwork coordinates run left to right as seen from the lane.
  function patch(mat,depth,...coords){
    const pts=[];
    for(let i=0;i<coords.length;i+=2)pts.push(point(coords[i],coords[i+1],depth));
    const [a,b,c]=pts;
    if(((b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]))*a[2]<0)pts.reverse();
    face(m,mat,pts);
  }
  function rect(mat,d,x,y,w,h){
    patch(mat,d,x,y,x+w,y,x+w,y+h,x,y+h);
  }
  return {patch,rect};
}

export function fitNursery(m){
  for(const side of [-1,1]){
    traySeals(m,side);
    emptyClips(m,side);
    // The long faces of the two wooden trays sit 0.404 units out.
    // Leave their rails visible around the insulating liners.
    const panels=painter(m,(x,y,d)=>[.21-side*(x-50)*.0052,.57+y*.0055,side*d]);
    const {rect,patch}=panels;
    for(const y of [2,24]){
      rect(black,.407,0,y,100,17);
      rect(foam,.410,1,y+1,98,15);
      rect(tray,.413,2,y+4,96,10);
      for(const x of [9,83]){
        rect(black,.416,x,y,7,17);
        rect(brass,.419,x-1,y+5,9,8);
        rect(seal,.422,x+1,y+3,5,7);
      }
      // Recessed finger pulls and the notches used to count trays in gloves.
      rect(black,.416,37,y+6,26,6);
      rect(grey,.419,39,y+10,22,2);
      for(let i=0;i<(y===2?1:2);i++)rect(snow,.419,69+i*5,y+6,3,6);
    }
    // Two snapped straps on the insulated hood hold a waxed plant label.
    const hood=painter(m,(x,y,d)=>[-.281-side*(x-12)*.008,.626+y*.012,side*d]);
    hood.rect(black,.429,0,0,24,21);
    hood.rect(foam,.432,1,1,22,19);
    hood.rect(tray,.435,2,2,20,17);
    hood.patch(leaf,.438,11,8,6,9,4,15,10,13);
    hood.patch(leaf,.438,12,10,14,15,20,17,18,12);
    hood.rect(leaf,.441,10.8,5,2,6);
    hood.rect(snow,.444,7,4,10,1.4);
    for(const x of [-.413,-.154]){
      const clip=painter(m,(u,y,d)=>[x-side*u,.815+y,side*d]);
      clip.rect(brass,.446,-.022,-.03,.044,.06);
      clip.rect(black,.449,-.014,-.018,.028,.035);
      clip.rect(seal,.452,-.006,-.028,.012,.04);
    }
    // Snow settled along the lid can be seen from both the arch and the quay.
    patch(snow,.415,1,39,12,40,25,40,39,39,37,38,2,38);
    patch(snow,.415,60,39,70,40,89,40,99,39,98,38,61,38);
  }
}

// Each side has its own outward-facing screen. The 120 by 28 grid has
// square units after the 3.10 m by 1.30 m receiver is scaled into the world.
export function fitReceiver(m){
  for(const side of [-1,1]){
    cargoTag(m,side);
    handRelease(m,side);
    const {rect,patch}=painter(m,(x,y,d)=>[-side*(x-60)*.0053,.555+y*.0128,side*d]);
    rect(black,.367,0,0,120,28);
    for(const x of [3,21]){
      rect("rimeGate",.370,x,3,16,22);
      for(const y of [8,13,18])rect("flGlass",.373,x+1,y,14,1.2);
      rect(snow,.374,x+1,23,14,1);
    }
    // A mechanical lock bridges both shutters. Its open centre and
    // keyhole distinguish the latch even without the red enamel.
    rect(black,.377,13,9,14,12);
    rect("rimeLatch",.380,15,14,10,6);
    rect(black,.383,17,14,6,4);
    rect("rimeLatch",.386,7,10,26,4);
    rect("rimeLatch",.389,13,6,14,9);
    rect(black,.392,19,8,2,4);
    rect(black,.393,18,11,4,2);
    // A packet arriving at the locked gate from the far bank.
    for(const x of [40,70])rect(grey,.371,x,13,8,2);
    for(const [x,h] of [[50,8],[57,14],[64,20]]){
      rect("rimePulse",.376,x,14-h/2,4,h);
    }
    // Repeat the twin funnels from the crew's enamel plate.
    patch(snow,.371,79,12,117,12,110,6,86,6);
    rect(foam,.371,85,13,26,5);
    for(const x of [88,95,102])rect("flGlass",.374,x,14,4,2);
    for(const x of [88,101]){
      rect("rimeFunnel",.374,x,18,6,6);
      rect(brass,.377,x-1,23,8,1.5);
    }
    for(const x of [79,92,105])patch("rimeGate",.374,x,3,x+6,5,x+12,3,x+6,2);
  }
}
