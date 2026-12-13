// Original Yerevan platform masonry · UX/UI 02. Coordinates are metres.
import {box, face, mesh, strut} from "../../depot/geometry.js";

const wallX = -8.95, mouthX = -8.53, glassX = -9.88;
const sill = .73, spring = 2.72, radius = 1.86, ring = .37, parapet = 5.24;
const stoneColors = ["#ba8870","#c69376","#a16d61","#b7877c","#ce9d7c","#966e65"];
const stone = (color, metres) => ({color, surface:{
  kind:"limestone", cell:0, metres, strength:.55, roughness:.91, specular:.035
}});
const stoneKeys = stoneColors.map((_, i) => "arcadeTuff"+i);
export const arcadeMaterials = Object.fromEntries(stoneKeys.map((key,i) =>
  [key,stone(stoneColors[i],.91+i*.09)]));
Object.assign(arcadeMaterials,{
  arcadeBed:stone("#786057",1.18), arcadeFresh:stone("#d3a082",.96),
  arcadeHoney:stone("#dcaf87",1.19), arcadeLitRose:stone("#cc9880",1.12),
  arcadeVesicle:stone("#84675d",.95),
  arcadeSoffit:stone("#826858",1.21), arcadeReturn:stone("#a58371",1.16),
  arcadeRecess:stone("#574e4d",1.32), arcadeSill:stone("#b99583",1.17),
  arcadeIron:{color:"#46474a"}, arcadeIronEdge:{color:"#777269"}
});
const paneColors = ["#303a40","#364249","#3c484e","#485458","#536064","#647074"];
const paneKeys = paneColors.map((color,i) => {
  const key = "arcadePane"+i;
  arcadeMaterials[key] = {color,surface:{kind:"glass",cell:3,metres:1.81,strength:.18,roughness:.49,specular:.095}};
  return key;
});

function grain(a,b) {
  const n=Math.sin(a*73.527+b*27.819)*4198.173;
  return n-Math.floor(n);
}
function arc(z, angle, r, x) {
  return [x,spring+r*Math.sin(angle),z+r*Math.cos(angle)];
}

// A cut face projects from its mortar bed. A clipped arris lets the side light
// catch one edge without outlining every joint in a light colour.
function block(m, x, y0, y1, z0, z1, seed, sidelight=false) {
  const high=x+.025+.042*grain(seed,3), bottom=y0+.008, top=y1-.008;
  const left=z0+.009,right=z1-.009;
  const nick=.012+.065*grain(seed,5);
  const outline=[[bottom,left],[top-nick*.52,left],[top,left+nick],[top,right],[bottom,right]];
  const front=outline.map(([y,z])=>[high,y,z]);
  const finish=sidelight?(grain(seed,1)<.42?"arcadeHoney":"arcadeLitRose"):
    stoneKeys[Math.floor(grain(seed,8)*stoneKeys.length)];
  face(m,finish,front);
  for(let i=0;i<front.length;i++){
    const a=front[i], b=front[(i+1)%front.length];
    const finish=i===1?"arcadeFresh":i===4?"arcadeSoffit":"arcadeReturn";
    face(m,finish,[b,a,[x,a[1],a[2]],[x,b[1],b[2]]]);
  }
  // Weathered tuff has occasional elongated pores where one patch has eroded.
  if(grain(seed,13)>.71){
    const cy=bottom+(top-bottom)*(.24+.43*grain(seed,17));
    const cz=left+(right-left)*(.28+.44*grain(seed,14));
    const length=.018+.041*grain(seed,4);
    face(m,"arcadeVesicle",[[high+.001,cy-.009,cz-length],[high+.001,cy+.012,cz-length*.28],
      [high+.001,cy+.009,cz+length],[high+.001,cy-.006,cz+length*.55]]);
  }
}

function pier(m,z0,z1,bay) {
  box(m,"arcadeBed",wallX-.17,parapet/2,(z0+z1)/2,.34,parapet,z1-z0);
  for(let row=0;row<10;row++){
    const y0=parapet*row/10, y1=parapet*(row+1)/10;
    const segments=Math.max(2,Math.ceil((z1-z0)/1.12));
    let left=z0;
    for(let col=1;col<=segments;col++){
      const right=col===segments?z1:z0+(z1-z0)/segments*(col+.48*(grain(bay+row,col)-.5));
      block(m,wallX,y0,y1,left,right,bay*151+row*13+col);
      left=right;
    }
  }
}

function jamb(m,z,side,bay) {
  const inner=z+side*radius,outer=z+side*(radius+ring);
  for(let row=0;row<5;row++){
    const low=spring*row/5,high=spring*(row+1)/5;
    box(m,"arcadeBed",(wallX+mouthX)/2,(low+high)/2,(inner+outer)/2,mouthX-wallX,high-low,ring);
    block(m,mouthX,low,high,Math.min(inner,outer),Math.max(inner,outer),bay*31+row+side*.4,side<0);
  }
  box(m,"arcadeSill",mouthX-.09,spring-.078,(inner+outer)/2,.38,.13,ring+.16);
  box(m,"arcadeFresh",mouthX-.07,spring+.008,(inner+outer)/2,.44,.045,ring+.21);
}

function crown(m,z,bay) {
  const outer=radius+ring;
  for(let i=0;i<17;i++){
    const a=i*Math.PI/17,b=(i+1)*Math.PI/17;
    const p=arc(z,a,outer,wallX),q=arc(z,b,outer,wallX);
    face(m,stoneKeys[(i+bay)%stoneKeys.length],[p,q,[wallX,parapet,q[2]],[wallX,parapet,p[2]]]);
    face(m,"arcadeBed",[arc(z,a,radius,wallX),arc(z,b,radius,wallX),q,p]);
    const x=mouthX+.035*grain(bay,i)+(i===8?.085:0);
    const ends=[a+.002,b-.002];
    const toe=ends.map(t=>arc(z,t,radius,x)),heel=ends.map(t=>arc(z,t,outer,x));
    const sunlit=i>=10 && i<16;
    const finish=sunlit?(i%3===0?"arcadeHoney":"arcadeLitRose"):stoneKeys[Math.floor(grain(i,bay+11)*stoneKeys.length)];
    face(m,finish,[toe[0],toe[1],heel[1],heel[0]]);
    face(m,"arcadeReturn",[heel[1],heel[0],arc(z,ends[0],outer,wallX),arc(z,ends[1],outer,wallX)]);
    face(m,"arcadeFresh",[toe[0],toe[1],arc(z,ends[1],radius-.038,x-.035),arc(z,ends[0],radius-.038,x-.035)]);
  }
}

const headAt = offset => spring+Math.sqrt(Math.max(0,radius*radius-offset*offset));

// Intersect two convex outlines in the window's horizontal/vertical plane.
function clipToOpening(subject,opening){
  let polygon=subject;
  for(let i=0;i<opening.length && polygon.length;i++){
    const a=opening[i], b=opening[(i+1)%opening.length], result=[];
    const side=p=>(b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0]);
    let last=polygon[polygon.length-1], lastSide=side(last);
    for(const point of polygon){
      const nextSide=side(point);
      if((lastSide>=0)!==(nextSide>=0)){
        const t=lastSide/(lastSide-nextSide);
        result.push([last[0]+t*(point[0]-last[0]),last[1]+t*(point[1]-last[1])]);
      }
      if(nextSide>=0)result.push(point);
      last=point;lastSide=nextSide;
    }
    polygon=result;
  }
  return polygon;
}

function recessedGlass(m,z) {
  const opening=[[-radius,sill],[radius,sill]];
  for(let i=0;i<=24;i++){
    const a=i*Math.PI/24;
    opening.push([radius*Math.cos(a),spring+radius*Math.sin(a)]);
  }
  // Project the stone mouth onto the recessed pane along five incident rays.
  // Their nested lit areas trace the curved jamb shadow and its penumbra.
  const depth=mouthX-glassX;
  let lit=opening;
  for(let i=0;i<paneKeys.length;i++){
    if(i>0){
      const spread=(i-3)*.105;
      const aperture=opening.map(([s,y])=>[s+depth*(.68+spread),y-depth*(.71+.8*spread)]);
      lit=clipToOpening(lit,aperture);
    }
    const x=glassX+i*.002;
    const centre=lit.reduce((sum,p)=>[sum[0]+p[0]/lit.length,sum[1]+p[1]/lit.length],[0,0]);
    for(let edge=0;edge<lit.length;edge++){
      const a=lit[edge],b=lit[(edge+1)%lit.length];
      face(m,paneKeys[i],[[x,centre[1],z+centre[0]],[x,b[1],z+b[0]],[x,a[1],z+a[0]]]);
    }
  }
}

function recess(m,z) {
  const segments=16;
  for(let i=0;i<segments;i++){
    const a=i*Math.PI/segments,b=(i+1)*Math.PI/segments;
    const shell=(angle,x)=>arc(z,angle,radius-.026,x);
    const lit=Math.cos((a+b)/2)>.43;
    face(m,lit?"arcadeReturn":"arcadeSoffit",[shell(a,mouthX),shell(b,mouthX),shell(b,wallX-.11),shell(a,wallX-.11)]);
    face(m,"arcadeRecess",[shell(a,wallX-.11),shell(b,wallX-.11),shell(b,glassX),shell(a,glassX)]);
  }
  for(const side of [-1,1]){
    const s=z+side*radius;
    box(m,side<0?"arcadeSoffit":"arcadeReturn",(mouthX+wallX)/2,(spring+sill)/2,s,mouthX-wallX,spring-sill,.06);
    box(m,"arcadeRecess",(wallX+glassX)/2,(spring+sill)/2,s,wallX-glassX,spring-sill,.06);
  }
  // The aperture itself is empty. Its pane and narrow frame sit 1.35 m back.
  recessedGlass(m,z);
  for(const offset of [-1.23,-.42,.42,1.23]){
    const top=headAt(offset)-.03;
    box(m,"arcadeIron",glassX+.045,(sill+top)/2,z+offset,.085,top-sill,.043);
  }
  for(const y of [1.56,spring])box(m,"arcadeIronEdge",glassX+.07,y,z,.09,.043,2*radius);
  for(const a of [Math.PI/4,3*Math.PI/4]){
    strut(m,"arcadeIron",[glassX+.047,spring,z],arc(z,a,radius-.04,glassX+.047),.041);
  }
  box(m,"arcadeSill",(glassX+mouthX)/2,sill-.055,z,mouthX-glassX+.19,.11,2*radius+.18);
}

export function stationArcade() {
  const wall=mesh("yerevan-tuff-arcade");
  let pierStart=-25.2;
  for(let bay=0;bay<7;bay++){
    const z=-19+bay*6.6;
    pier(wall,pierStart,z-radius-ring,bay);
    for(const side of [-1,1])jamb(wall,z,side,bay);
    crown(wall,z,bay);
    box(wall,"arcadeBed",wallX-.1,sill/2,z,.2,sill,2*radius);
    for(let i=0;i<3;i++)block(wall,wallX,0,sill,z-radius+2*radius*i/3,z-radius+2*radius*(i+1)/3,47*bay+i);
    recess(wall,z);
    pierStart=z+radius+ring;
  }
  pier(wall,pierStart,25.2,7);
  return wall;
}
