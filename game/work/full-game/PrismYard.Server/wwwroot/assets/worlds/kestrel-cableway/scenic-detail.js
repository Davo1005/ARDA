import {addScenicDetail} from "../scenic-detail-geometry.js";

const finishes={"plate":"#4e635b","iron":"#414a49","sleeve":"#d1ab68","wire":"#9fada8","light":"#d5d5be","paint":"#dc8555"};

export function withLandmark(scene) {
  return addScenicDetail(scene,"kestrel-cableway",[2.7,-8.25,0],finishes,({block,bar,cylinder})=>{
    block("plate",0,1.65,-.025,2.32,.99,.13);
    for(const y of [1.42,1.86]){
      cylinder("iron",[-.91,y,-.147],[.90,y,-.147],.069,14);
      for(let s=0;s<3;s++){
        let prev;
        for(let n=0;n<=40;n++){
          const x=-.86+1.72*n/40,a=n*Math.PI/5+s*2*Math.PI/3;
          const p=[x,y+.068*Math.sin(a),-.147+.068*Math.cos(a)];
          if(prev)bar(s===1?"light":"wire",prev,p,.023);
          prev=p;
        }
      }
      for(const x of [-.76,.79])block("iron",x,y,-.148,.10,.231,.16);
    }
    cylinder("sleeve",[-.28,1.42,-.15],[.33,1.42,-.15],.108);
    for(const x of [-.246,-.196,.241,.291])cylinder("paint",[x,1.42,-.15],[x+.014,1.42,-.15],.110);
    for(const x of [-1.04,1.04])for(const y of [1.27,2.02])cylinder("sleeve",[x,y,-.094],[x,y,-.112],.033,6);
  });
}
