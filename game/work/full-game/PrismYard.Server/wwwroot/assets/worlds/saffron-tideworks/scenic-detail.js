import {addScenicDetail} from "../scenic-detail-geometry.js";

const finishes={"case":"#54695f","brass":"#b99959","paper":"#efddba","grid":"#b99b83","ink":"#384f69","pen":"#ac5f43"};

export function withLandmark(scene) {
  return addScenicDetail(scene,"saffron-tideworks",[1.35,9.25,3.141592653589793],finishes,({block,bar,cylinder})=>{
    block("case",0,1.44,-.045,2.00,1.15,.18);
    for(const x of [-.79,.79]){
     cylinder("brass",[x,.94,-.145],[x,1.91,-.145],.104,20);
     cylinder("case",[x,.91,-.145],[x,.97,-.145],.139);
     cylinder("case",[x,1.90,-.145],[x,1.96,-.145],.139);
    }
    block("paper",0,1.43,-.212,1.58,.82,.032);
    for(let n=0;n<=8;n++)block("grid",-.72+n*.18,1.43,-.234,.008,.75,.005);
    for(let n=0;n<5;n++)block("grid",0,1.09+n*.17,-.235,1.48,.008,.006);
    let prev;
    for(let n=0;n<=48;n++){
     const x=-.72+n*.030,y=1.42+.185*Math.sin(n*.147)+.055*Math.sin(n*.38);
     const p=[x,y,-.246];if(prev)bar("ink",prev,p,.018);prev=p;
    }
    bar("brass",[.85,1.88,-.260],[.36,1.68,-.260],.028);
    bar("pen",[.36,1.68,-.260],[.27,1.48,-.260],.028);
    cylinder("brass",[.85,1.88,-.255],[.85,1.88,-.279],.052);
  });
}
