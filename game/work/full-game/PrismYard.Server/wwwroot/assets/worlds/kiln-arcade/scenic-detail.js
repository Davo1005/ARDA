import {addScenicDetail} from "../scenic-detail-geometry.js";

const finishes={"wood":"#77513b","salt":"#f0dfb5","sand":"#d2a472","umber":"#a45d44","celadon":"#779d91","blue":"#4e6e84","iron":"#504946"};

export function withLandmark(scene) {
  return addScenicDetail(scene,"kiln-arcade",[-4.6,-12.24,0],finishes,({panel,block,bar})=>{
    block("wood",0,1.40,-.025,2.10,1.40,.085);
    for(const [y,col] of [[1.04,"sand"],[1.63,"salt"]]){
      block("iron",0,y-.055,-.16,2.18,.10,.34);
      block(col,0,y+.026,-.16,1.92,.078,.285);
    }
    const glazes=["salt","sand","umber","celadon","blue"];
    for(let row=0;row<2;row++)for(let i=0;i<5;i++){
      const x=-.74+i*.37,y=1.11+row*.59;
      const tilt=row===0?.03+i*.049:.174-i*.032;
      const a=[x-.126,y,-.276],b=[x+.126,y,-.276],c=[x,y,-.075],tip=[x+tilt,y+.33-i*.014,-.181];
      panel(glazes[(i+row*2)%5],[a,tip,b]);panel(glazes[(i+row*2)%5],[b,tip,c]);panel(glazes[(i+row*2)%5],[c,tip,a]);
      block("umber",x,y-.045,-.318,.12,.023,.012);
    }
    for(const x of [-.97,.97])bar("iron",[x,.91,-.046],[x,1.0,-.275],.064);
  });
}
