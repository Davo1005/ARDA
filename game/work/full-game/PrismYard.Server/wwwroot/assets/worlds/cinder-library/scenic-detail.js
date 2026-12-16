import {addScenicDetail} from "../scenic-detail-geometry.js";

const finishes={"walnut":"#77533e","edge":"#c09565","paper":"#e4cc9f","cord":"#775644","iron":"#464341","cloth":"#834e4e"};

export function withLandmark(scene) {
  return addScenicDetail(scene,"cinder-library",[12.62,14.76,0],finishes,({block,bar,cylinder,hoop})=>{
    block("walnut",0,1.14,-.12,1.97,.15,.39);
    for(const x of [-.77,.77]){
      block("walnut",x,1.68,-.152,.104,1.10,.14);
      cylinder("edge",[x,2.19,-.15],[x,2.40,-.15],.066);
      block("iron",x,2.25,-.15,.23,.068,.22);
    }
    block("edge",0,2.17,-.146,1.81,.095,.13);
    for(let i=0;i<5;i++){
      const x=-.51+i*.255;
      hoop("iron",x,2.09,-.171,.062,.014);
      bar("cord",[x,2.055,-.172],[x,1.30,-.27],.018);
    }
    for(let i=0;i<7;i++){
      const x=-.12+(i%3)*.014;
      block("paper",x,1.237+i*.034,-.220,1.29,.031,.285);
      block(i%2?"cloth":"edge",x,1.236+i*.034,-.365,1.27,.010,.012);
    }
    bar("iron",[-.54,.99,-.044],[-.54,1.08,-.29],.045);
    bar("iron",[.54,.99,-.044],[.54,1.08,-.29],.045);
  });
}
