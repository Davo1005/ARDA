import {addScenicDetail} from "../scenic-detail-geometry.js";

const finishes={"frame":"#4c685d","clay":"#ac8263","bell":"#cab17a","lip":"#e8cca0","cord":"#68695b","leaf":"#8da992"};

export function withLandmark(scene) {
  return addScenicDetail(scene,"cloudbell-conservatory",[-12.24,1.55,1.5707963267948966],finishes,({panel,block,bar})=>{
    block("frame",0,2.57,-.081,2.17,.09,.22);
    for(const x of [-.91,.91])bar("frame",[x,2.35,.025],[x,2.53,-.190],.048);
    for(let i=0;i<5;i++){
      const x=-.79+i*.396,base=1.40+.11*i,top=2.26+.03*Math.sin(i),r=.12+i*.003;
      bar("cord",[x,2.54,-.118],[x,top,-.118],.018);
      const profile=[[top,.045],[top-.10,r*.72],[base+.14,r*.76],[base+.045,r],[base,r*1.09]];
      for(let h=1;h<profile.length;h++){
        const [upper,ru]=profile[h-1],[lower,rl]=profile[h];
        const pt=(j,y,rad)=>[x+rad*Math.cos(j*Math.PI/10),y,-.118+rad*Math.sin(j*Math.PI/10)];
        for(let j=0;j<20;j++)panel(h===4?"lip":"bell",[pt(j,upper,ru),pt(j+1,upper,ru),pt(j+1,lower,rl),pt(j,lower,rl)]);
      }
      bar("cord",[x,base+.02,-.118],[x,base-.14,-.118],.012);
      panel("leaf",[[x-.025,base-.12,-.137],[x+.071,base-.19,-.137],[x+.025,base-.32,-.137],[x-.049,base-.23,-.137]]);
    }
  });
}
