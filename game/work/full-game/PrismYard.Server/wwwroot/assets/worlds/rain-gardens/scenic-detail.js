import {addScenicDetail} from "../scenic-detail-geometry.js";

const finishes={"moss":"#496e61","brass":"#c9ad70","enamel":"#dfddd0","ink":"#355463","pipe":"#718786","float":"#d58c4e"};

export function withLandmark(scene) {
  return addScenicDetail(scene,"rain-gardens",[-14.28,1.25,1.5707963267948966],finishes,({panel,block,bar,cylinder})=>{
    block("moss",0,1.60,-.02,1.45,1.92,.12);
    block("enamel",.257,1.61,-.101,.37,1.67,.026);
    for(let i=0;i<19;i++){
     const w=i%3===0?.24:.12;
     block("ink",.093+w/2,.85+i*.083,-.122,w,.015,.01);
    }
    for(const x of [-.34,-.14])cylinder("pipe",[x,.77,-.16],[x,2.43,-.16],.026);
    for(const y of [.74,2.44])block("brass",-.23,y,-.132,.43,.10,.27);
    cylinder("float",[-.24,1.35,-.163],[-.24,1.51,-.163],.125);
    bar("brass",[-.24,1.5,-.163],[-.24,2.27,-.163],.018);
    panel("float",[[-.19,1.55,-.207],[.17,1.49,-.207],[-.19,1.43,-.207]]);
    cylinder("pipe",[-.53,.75,-.082],[-.53,1.13,-.082],.063);
    bar("brass",[-.53,1.12,-.083],[-.35,1.12,-.083],.076);
  });
}
