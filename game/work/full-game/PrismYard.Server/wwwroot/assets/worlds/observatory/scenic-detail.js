import {addScenicDetail} from "../scenic-detail-geometry.js";

const finishes={"night":"#20384d","silver":"#c9d4db","gold":"#c4a05e","oxblood":"#af644e","star":"#fff2c6"};

export function withLandmark(scene) {
  return addScenicDetail(scene,"observatory",[5.5,-3.65,0],finishes,({block,bar,cylinder,hoop})=>{
    for(const x of [-.48,.48]){
      block("night",x,.54,.05,.105,1.08,.14);
      block("silver",x,.07,.05,.22,.14,.24);
    }
    cylinder("night",[0,1.77,.12],[0,1.77,-.16],.875,64);
    hoop("gold",0,1.77,-.169,.83,.043);
    hoop("silver",0,1.77,-.171,.65,.013);
    for(let i=0;i<48;i++){
      const a=i*Math.PI/24,r=i%4===0?.697:.756;
      bar("gold",[r*Math.sin(a),1.77+r*Math.cos(a),-.181],[.79*Math.sin(a),1.77+.79*Math.cos(a),-.181],i%4===0?.020:.010);
    }
    const stars=[[-.51,.12],[-.38,.27],[-.20,.23],[-.06,.36],[.13,.40],[.24,.21],[.39,.19]];
    for(let i=0;i<stars.length;i++){
      const [x,y]=stars[i];cylinder("star",[x,1.77+y,-.175],[x,1.77+y,-.19],i%2?.026:.038,10);
      if(i){const [u,v]=stars[i-1];bar("silver",[u,1.77+v,-.179],[x,1.77+y,-.179],.008);}
    }
    bar("oxblood",[-.34,1.15,-.197],[.37,2.43,-.197],.042);
    cylinder("gold",[0,1.77,-.201],[0,1.77,-.229],.063);
    for(const x of [-.64,.64])block("silver",x,1.16,-.12,.095,.26,.11);
  });
}
