import {addScenicDetail} from "../scenic-detail-geometry.js";

const finishes={"oak":"#7d684f","paper":"#e6d7ac","stem":"#67775b","reed":"#927151","blade":"#829278","tag":"#bf9a67"};

export function withLandmark(scene) {
  return addScenicDetail(scene,"reedline-conservatory",[-10.24,-12.8,1.5707963267948966],finishes,({panel,block,bar,cylinder})=>{
    block("oak",0,1.69,-.025,1.73,1.96,.14);
    block("paper",0,1.69,-.103,1.59,1.82,.022);
    const plants=[[-.45,.79,-.54,2.29],[-.17,.91,.03,2.40],[.18,.94,.39,2.28]];
    for(const [root,low,tip,high] of plants){
     bar("stem",[root,low,-.128],[tip,high,-.128],.014);
     cylinder("reed",[tip-(tip-root)*.13,high-.20,-.13],[tip,high,-.13],.040,10);
     for(let i=0;i<3;i++){
       const y=low+.30+i*.20,x=root+(tip-root)*(y-low)/(high-low),dir=i%2===0?1:-1;
       panel("blade",[[x,y,-.142],[x+dir*.12,y+.18,-.142],[x+dir*.21,y+.46,-.142],[x+dir*.058,y+.23,-.142]]);
     }
     block("tag",root+.03,low+.22,-.15,.125,.035,.009);
    }
    block("tag",.536,.930,-.127,.31,.124,.015);
    for(let i=0;i<3;i++)block("oak",.544,.899+i*.028,-.14,.21-i*.019,.008,.008);
  });
}
