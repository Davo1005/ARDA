import {addScenicDetail} from "../worlds/scenic-detail-geometry.js";

const finishes={"iron":"#394752","cream":"#e8d7ae","red":"#b94336","green":"#87b5a0","brass":"#d6a453","black":"#263a3c"};

export function withLandmark(scene) {
  return addScenicDetail(scene,"depot",[2.4,15.88,0],finishes,({panel,block,bar,cylinder})=>{
    block("iron",0,.19,0,.83,.38,.75);
    block("cream",0,1.88,0,.18,3.46,.17);
    for(let i=0;i<3;i++)block("iron",0,.56+i*.57,-.003,.188,.22,.181);
    bar("iron",[-.62,.03,.05],[-.05,1.44,.05],.074);
    cylinder("iron",[0,3.10,.11],[0,3.10,-.14],.28);
    const arm=[[-.07,3.23],[1.30,3.80],[1.45,3.69],[1.42,3.52],[.025,2.99]];
    panel("red",arm.map(([x,y])=>[x,y,-.155]));
    panel("cream",[[.85,3.61,-.16],[1.06,3.705,-.16],[1.19,3.432,-.16],[.98,3.345,-.16]]);
    cylinder("brass",[0,3.1,-.155],[0,3.1,-.2],.095);
    block("black",-.30,2.50,-.01,.38,.73,.20);
    for(const [y,col] of [[2.69,"red"],[2.34,"green"]]){
      cylinder("iron",[-.3,y,-.10],[-.3,y,-.16],.142);
      cylinder(col,[-.3,y,-.165],[-.3,y,-.175],.10);
    }
    bar("brass",[.98,3.55,-.09],[.57,.94,-.09],.026);
    bar("iron",[.03,.85,-.10],[.65,1.00,-.10],.071);
  });
}
