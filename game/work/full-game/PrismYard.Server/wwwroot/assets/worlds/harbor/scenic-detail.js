import {addScenicDetail} from "../scenic-detail-geometry.js";

const finishes={"salt":"#e8dfc8","oxide":"#bd4d39","wood":"#897358","iron":"#3f5755","lens":"#e9b45e"};

export function withLandmark(scene) {
  return addScenicDetail(scene,"harbor",[4.65,15.65,0],finishes,({panel,block,bar,cylinder})=>{
    for(const x of [-.51,.51]){
      cylinder("wood",[x,-.30,.06],[x,2.87,.06],.095,12);
      cylinder("iron",[x,.17,.06],[x,.31,.06],.103,12);
    }
    bar("wood",[-.55,.39,.03],[.54,1.24,.03],.086);
    const diamond=(mat,cy,r,z)=>panel(mat,[[0,cy+r,z],[r,cy,z],[0,cy-r,z],[-r,cy,z]]);
    diamond("iron",2.26,.91,-.05);diamond("salt",2.26,.85,-.059);diamond("oxide",2.26,.65,-.064);
    diamond("salt",2.26,.36,-.070);
    block("iron",0,3.21,.06,.54,.07,.38);block("lens",0,3.39,.06,.205,.29,.205);
    for(const x of [-.14,.14])for(const z of [-.08,.20])bar("iron",[x,3.20,z],[x,3.57,z],.031);
    block("oxide",0,3.57,.06,.40,.08,.40);
  });
}
