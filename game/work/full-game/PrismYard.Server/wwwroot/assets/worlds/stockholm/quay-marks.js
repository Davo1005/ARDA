import {box, face, mesh, strut} from "../../depot/geometry.js";

export const quayMarkMaterials={
  gaugeIvory:{color:"#fff1ce"}, gaugeRed:{color:"#ae3829"}, gaugeBlack:{color:"#213739"},
  quayHemp:{color:"#c7a17b"}, berthBlue:{color:"#20465c"}, berthGold:{color:"#d5a653"}, berthWhite:{color:"#fff0cb"}
};

const gauge={x:-4.08,z:-16.15}, berth={x:-4.17,z:-10.30};
const marks=mesh("stockholm-quay-staff-and-berth-seven");
const timber=(color,x,y,z,w,h,d)=>box(marks,color,x,y,z,w,h,d);
const bar=(color,a,b,w)=>strut(marks,color,a,b,w);

// Coordinates on the front, back and quay-facing sides of a square timber.
// Text runs left-to-right for someone facing each side from the path.
function signFace(site,side,depth){
  return (u,y,offset=0)=>{
    const n=depth+offset;
    if(side==="south")return [site.x+u,y,site.z-n];
    if(side==="north")return [site.x-u,y,site.z+n];
    return [site.x-n,y,site.z-u];
  };
}
function paint(point,color,vertices,offset){
  face(marks,color,vertices.map(([u,y])=>point(u,y,offset)));
}
function rect(point,color,u,y,w,h,offset) {
  paint(point,color,[[u,y],[u,y+h],[u+w,y+h],[u+w,y]],offset);
}
function stroke(point,color,line,width,offset){
  for(let i=1;i<line.length;i++){
    const [[x0,y0],[x1,y1]]=[line[i-1],line[i]];
    const dx=x1-x0,dy=y1-y0,scale=width/(2*Math.hypot(dx,dy));
    const nx=-dy*scale,ny=dx*scale;
    paint(point,color,[[x0-nx,y0-ny],[x0+nx,y0+ny],[x1+nx,y1+ny],[x1-nx,y1-ny]],offset);
  }
}
const strokes={
  "0":[[[.18,0],[0,.15],[0,.83],[.17,1],[.46,1],[.63,.83],[.63,.15],[.46,0],[.18,0]]],
  "1":[[[.06,.73],[.32,1],[.32,0]],[[.1,0],[.55,0]]],
  "2":[[[0,.78],[.15,1],[.47,1],[.63,.83],[.63,.66],[0,0],[.65,0]]],
  "7":[[[0,1],[.67,1],[.19,0]],[[.12,.46],[.52,.46]]],
  A:[[[0,0],[.31,1],[.62,0]],[[.10,.37],[.52,.37]]],
  J:[[[0,.96],[.55,.96],[.55,.17],[.41,0],[.16,0],[0,.16]]],
  K:[[[0,0],[0,1]],[[.63,1],[.02,.47],[.64,0]]],
  m:[[[0,0],[0,.71],[0,.50],[.13,.71],[.26,.71],[.33,.57],[.33,0]],
     [[.33,.50],[.46,.71],[.57,.71],[.64,.57],[.64,0]]]
};
function text(point,word,cx,y,h,color,offset){
  const step=.96*h,left=cx-((word.length-1)*step+.64*h)/2;
  for(const [i,ch] of [...word].entries())for(const line of strokes[ch]){
    const drawn=line.map(([u,v])=>[left+i*step+h*u,y+h*v]);
    stroke(point,color,drawn,h*.095,offset);
  }
}

function waterGauge(){
  const {x,z}=gauge;
  timber("tarredPine",x,.43,z,.43,2.96,.43);
  timber("iron",x,-.72,z,.54,.22,.54);
  timber("iron",x,1.82,z,.50,.085,.50);
  timber("olderCopper",x,1.91,z,.54,.10,.54);
  for(const side of ["south","west","north"]){
    const p=signFace(gauge,side,.217);
    rect(p,"gaugeIvory",-.21,-.93,.42,2.72,.001);
    rect(p,"gaugeBlack",-.194,-.93,.035,2.61,.004);
    // Five decimetres form an E. The wet zero is six centimetres below the canal surface.
    for(let i=0;i<=25;i++){
      const y=-.85+i*.1, major=i%5===0;
      const ink=Math.floor(i/5)%2===0?"gaugeRed":"gaugeBlack";
      rect(p,ink,major?-.163:-.162,y,major?.256:i%2===0?.176:.102,major?.038:.025,.008);
    }
    for(let n=0;n<=2;n++)text(p,String(n),.112,-.79+n,.187,"gaugeBlack",.013);
    rect(p,"gaugeRed",-.21,1.52,.42,.27,.016);
    text(p,"m",.071,1.582,.194,"gaugeIvory",.020);
    for(const y of [1.608,1.661]){
      stroke(p,"gaugeIvory",[[-.151,y],[-.125,y+.019],[-.096,y],[-.066,y+.019],[-.038,y]],.013,.020);
    }
    for(const u of [-.171,.171])for(const y of [.06,1.72]){
      rect(p,"berthGold",u-.014,y-.014,.028,.028,.024);
    }
  }
}
function landingNumber(){
  const {x,z}=berth;
  // The numbered mooring dolphin and its line lie wholly within the existing canal block.
  timber("tarredPine",x,.28,z,.50,2.25,.50);
  timber("iron",x,.18,z,.60,.12,.60);
  timber("iron",x,.44,z,.62,.14,.62);
  timber("olderCopper",x,1.45,z,.59,.09,.59);
  for(const side of ["south","west","north"]){
    const p=signFace(berth,side,.254);
    const shield=[[-.275,.70],[-.275,1.29],[-.204,1.40],[.204,1.40],[.275,1.29],[.275,.70],[0,.625]];
    paint(p,"berthGold",shield,.002);
    paint(p,"berthBlue",shield.map(([u,v])=>[u*.88,1.025+(v-1.025)*.915]),.007);
    if(side==="west"){
      const eye=Array.from({length:13},(_,i)=>[.040*Math.cos(i*Math.PI/6),1.247+.040*Math.sin(i*Math.PI/6)]);
      stroke(p,"berthGold",eye,.019,.012);
      stroke(p,"berthWhite",[[0,1.205],[0,.888]],.026,.012);
      stroke(p,"berthWhite",[[-.106,1.131],[.106,1.131]],.023,.012);
      stroke(p,"berthGold",[[-.178,1.018],[-.12,.943],[0,.888],[.12,.943],[.178,1.018]],.032,.013);
      for(const sign of [-1,1]){
        paint(p,"berthGold",[[sign*.196,1.051],[sign*.178,.960],[sign*.122,1.000]],.017);
      }
    }else{
      text(p,"KAJ",0,1.215,.116,"berthWhite",.011);
      rect(p,"berthGold",-.169,1.163,.338,.015,.012);
      text(p,"07",0,.830,.245,"berthWhite",.014);
    }
    for(const u of [-.194,.194])rect(p,"berthGold",u-.012,.759,.024,.024,.016);
  }
  // An eye splice leads from the bollard to the stern of the pavilion's clinker skiff.
  const line=[[x,.42,z+.28],[-4.00,.12,-9.48],[-3.79,-.17,-8.66],[-3.05,-.28,-7.68]];
  for(let i=1;i<line.length;i++)bar("quayHemp",line[i-1],line[i],.045);
  for(const h of [.310,.357,.405]){
    const ring=Array.from({length:13},(_,i)=>[x+.345*Math.cos(i*Math.PI/6),h,z+.345*Math.sin(i*Math.PI/6)]);
    for(let i=1;i<ring.length;i++)bar("quayHemp",ring[i-1],ring[i],.043);
  }
}
waterGauge();
landingNumber();
export const quayMarks=marks;
