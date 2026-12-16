import {addScenicDetail} from "../scenic-detail-geometry.js";

const finishes={"iron":"#465962","bronze":"#b69362","steel":"#93a7ad","copper":"#cc775e","cream":"#e1d3b3"};

export function withLandmark(scene) {
  return addScenicDetail(scene,"opal-viaduct",[-6.24,-8.2,1.5707963267948966],finishes,({panel,block,bar,cylinder})=>{
    block("iron",0,.92,-.098,2.22,.19,.30);
    block("bronze",0,1.07,-.11,2.00,.13,.36);
    for(const x of [-.78,-.39,0,.39,.78]){
      cylinder("steel",[x,1.31,.04],[x,1.31,-.265],.168,24);
      cylinder("bronze",[x,1.31,-.268],[x,1.31,-.29],.081,16);
      bar("iron",[x-.047,1.30,-.298],[x+.047,1.32,-.298],.012);
    }
    block("bronze",0,1.54,-.11,2.08,.13,.35);
    block("iron",0,1.73,-.10,2.37,.245,.34);
    for(const x of [-.86,.86])bar("copper",[x-.17,1.87,-.22],[x+.17,2.19,-.035],.098);
    block("steel",0,2.20,-.055,2.28,.095,.19);
    for(let i=0;i<11;i++)block("cream",-.43+i*.086,1.735,-.277,.018,i%5===0?.142:.073,.008);
    panel("copper",[[-.06,1.61,-.283],[.085,1.61,-.283],[.012,1.71,-.283]]);
  });
}
