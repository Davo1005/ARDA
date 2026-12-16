import {addScenicDetail} from "../scenic-detail-geometry.js";

const finishes={"navy":"#304e63","brass":"#c4a263","frame":"#75898b","sea":"#82b8b9","pearl":"#d0e2d7","aqua":"#5f96aa"};

export function withLandmark(scene) {
  return addScenicDetail(scene,"tideglass-works",[14.25,-0.1,-1.5707963267948966],finishes,({panel,block,bar})=>{
    block("navy",0,1.16,-.033,1.98,.31,.22);
    bar("brass",[-.86,1.36,-.13],[.86,1.36,-.13],.063);
    for(const x of [-.62,.00,.62]){
     block("frame",x,1.44,-.12,.52,.10,.22);
     for(const s of [-1,1])bar("brass",[x+s*.18,1.47,-.09],[x+s*.18,1.64,-.09],.025);
     const base=1.51,h=.53+(x+.62)*.20;
     const a=[x-.212,base,-.18],b=[x+.212,base,-.18],top=[x-.045,base+h,-.18];
     const back=top.map((v,i)=>v+(i===2?.16:0));
     panel(x<0?"aqua":"sea",[a,top,b]);
     panel("pearl",[top,back,[b[0],b[1],b[2]+.16],b]);
     bar("pearl",[x-.09,base+.08,-.187],[x-.055,base+h*.61,-.187],.012);
    }
    for(let n=0;n<17;n++)block("brass",-.77+n*.096,1.153,-.153,.011,n%4===0?.15:.065,.009);
  });
}
