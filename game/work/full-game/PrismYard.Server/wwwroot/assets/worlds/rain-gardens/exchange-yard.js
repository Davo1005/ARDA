import {box,face,mesh,strut} from "../../depot/geometry.js";
import {seedExchangeOutline} from "./exchange-yard-outline.js";

const tones={
  sxGravel:"#bcbaa1",sxLoam:"#74765d",sxFlint:"#929987",sxChalk:"#d3cfb4",
  sxMortar:"#8f9987",sxSlate:"#747f71",sxWalk:"#c0b198",sxTan:"#d0bfa0",
  sxCopper:"#a78963",sxGreen:"#456153",sxIvory:"#eedfba",sxSprout:"#afbd81",
  sxAmber:"#c98f4a",sxCorn:"#8896b7",sxRose:"#c48f9a"
};
export const exchangeYardMaterials=Object.fromEntries(Object.entries(tones).map(([key,color])=>[key,{color}]));

function ground(m,mat,points,y){
  face(m,mat,points.map(([x,z])=>[x,y,z]));
}
function circle(m,mat,x,z,r,y,n=20){
  ground(m,mat,Array.from({length:n},(_,i)=>{
    const a=-2*Math.PI*i/n;return [x+r*Math.cos(a),z+r*Math.sin(a)];
  }),y);
}
function orientedStrip(m,mat,a,b,width,y) {
  const dx=b[0]-a[0],dz=b[1]-a[1],s=width/(2*Math.hypot(dx,dz));
  ground(m,mat,[[a[0]-s*dz,a[1]+s*dx],[b[0]-s*dz,b[1]+s*dx],
    [b[0]+s*dz,b[1]-s*dx],[a[0]+s*dz,a[1]-s*dx]],y);
}

function compactedGravel(m){
  ground(m,"sxGravel",seedExchangeOutline,-.024);
  // Two blades of a mattock leave narrow arcs in the compacted gravel at the work edges.
  for(const [x,z,dir] of [[28.0,11.30,0],[26.48,20.61,.70],[34.39,22.53,2.92]]){
    for(let row=0;row<4;row++){
      const r=.87+row*.11;
      for(let tick=0;tick<5;tick++){
        const point=t=>{const a=dir+.50+(tick+t)*.24;
          return [x+Math.cos(a)*r,z+Math.sin(a)*r];};
        orientedStrip(m,"sxMortar",point(.02),point(.98),.022,-.016);
      }
    }
  }
  // Narrow slate edgings hold the fines. Level breaks allow carts through either gate.
  function edge(a,b){
    const dx=b[0]-a[0],dz=b[1]-a[1],len=Math.hypot(dx,dz),n=Math.ceil(len/.82);
    const p=(t,k)=>[a[0]+t*dx+k*dz/len,a[1]+t*dz-k*dx/len];
    for(let i=0;i<n;i++){
      const l=(i+.009)/n,r=(i+.991)/n;
      ground(m,i%4===1?"sxFlint":"sxSlate",[p(l,0),p(r,0),p(r,.14),p(l,.14)],-.003);
    }
  }
  for(let i=0;i<seedExchangeOutline.length;i++){
    const a=seedExchangeOutline[i],b=seedExchangeOutline[(i+1)%seedExchangeOutline.length];
    if(i===0){edge(a,[24.15,13.77]);edge([24.15,16.23],b);}
    else if(i===2){edge(a,[30.52,23.62]);edge([33.48,23.62],b);}
    else edge(a,b);
  }
}

function paths(m){
  // Saw-cut slabs link the gate to the original nursery drain without covering its grilles.
  function slabs(a,b,left,right,cols,rows){
    const dx=b[0]-a[0],dz=b[1]-a[1],len=Math.hypot(dx,dz);
    const at=(t,u)=>[a[0]+t*dx-u*dz/len,a[1]+t*dz+u*dx/len];
    for(let row=0;row<rows;row++)for(let col=0;col<cols;col++){
      const start=(row+.011)/rows,end=(row+.989)/rows;
      const l=left+(right-left)*(col+.013)/cols,r=left+(right-left)*(col+.987)/cols;
      ground(m,(row+col)%3?"sxWalk":"sxTan",[at(start,r),at(end,r),at(end,l),at(start,l)],-.010);
    }
  }
  slabs([22.56,15],[26.81,15],-1.23,1.23,3,7);
  slabs([32.0,22.29],[32.0,25.56],-1.48,1.48,4,5);
  // Short lengths of flush, water-shedding timber sit between the three trial beds.
  for(const z of [14.64,18.68]){
    ground(m,"sxLoam",[[30.85,z-.535],[30.85,z+.535],[35.5,z+.535],[35.5,z-.535]],-.014);
    for(let i=0;i<13;i++){
      const x=30.85+.359*i;ground(m,i%5===0?"sxWalk":"sxTan",
        [[x+.009,z-.526],[x+.009,z+.526],[x+.349,z+.526],[x+.349,z-.526]],-.006);
      for(const rim of [-1,1])circle(m,"sxFlint",x+.158,z+rim*.423,.017,-.002,6);
    }
  }
}

function nurseryWaymarks(m){
  // The drain and catch-basin routes divide at the seed hall. The sprout points east
  // on the nursery branch, then appears again where the new gravel begins.
  for(const [x,z] of [[9.68,15],[23.15,15]]){
    circle(m,"sxCopper",x,z,.44,.030);
    circle(m,"sxGreen",x,z,.39,.033);
    orientedStrip(m,"sxIvory",[x-.23,z],[x+.10,z],.054,.036);
    ground(m,"sxIvory",[[x+.075,z+.13],[x+.255,z],[x+.075,z-.13]],.038);
    ground(m,"sxSprout",[[x-.07,z+.021],[x-.22,z+.134],[x-.23,z+.215],[x-.125,z+.156]],.038);
    ground(m,"sxSprout",[[x-.12,z-.018],[x-.21,z-.066],[x-.24,z-.165],[x-.148,z-.098]],.038);
  }
}

function bedRoundels(m){
  // One, two and three bronze notches echo the packets and distinguish the beds at ground level.
  for(const [kind,z] of [12.6,16.65,20.7].entries()){
    const x=30.19;
    circle(m,"sxSlate",x,z,.26,-.004);
    circle(m,["sxAmber","sxCorn","sxRose"][kind],x,z,.218,.002);
    for(let j=0;j<=kind;j++){
      const cx=x+.079*(j-kind/2);
      orientedStrip(m,"sxIvory",[cx,z-.093],[cx,z+.093],.039,.008);
    }
  }
}

const lettering={S:["0111","1000","0110","0001","1110"],E:["111","100","110","100","111"],
 D:["110","101","101","101","110"]};
function seedHallSign(m){
  const x=4.86,y=1.72,z=7.697;
  box(m,"sxCopper",x,y,z,1.97,.82,.118);
  box(m,"sxGreen",x,y,z-.067,1.91,.76,.026);
  const front=z-.084;
  let left=x-.66;
  for(const letter of "SEEDS"){
    const rows=lettering[letter],pitch=.049;
    rows.forEach((row,i)=>{
      for(const word of row.matchAll(/1+/g)){
        const l=left+word.index*pitch,r=l+word[0].length*pitch,t=y+.092+(2.5-i)*pitch;
        face(m,"sxIvory",[[l,t,front],[r,t,front],[r,t-pitch,front],[l,t-pitch,front]]);
      }
    });
    left+=(rows[0].length+1)*pitch;
  }
  // Germinating cotyledons, incised in the same green sign as the nursery direction arrow.
  const at=(u,v)=>[x+u,y+v,front-.003];
  strut(m,"sxSprout",at(-.17,-.245),at(-.13,-.12),.019);
  face(m,"sxSprout",[at(-.135,-.135),at(-.277,-.094),at(-.332,-.038),at(-.237,-.047)]);
  face(m,"sxSprout",[at(-.135,-.135),at(-.093,-.069),at(.008,-.055),at(-.046,-.121)]);
  box(m,"sxIvory",x+.61,y+.057,front,.28,.056,.012);
  face(m,"sxIvory",[[x+.739,y+.17,front-.007],[x+.887,y+.057,front-.007],[x+.739,y-.056,front-.007]]);
  for(const side of [-1,1])for(const up of [-1,1])box(m,"sxCopper",x+side*.89,y+up*.322,front,.035,.035,.014);
}

export function buildExchangeYard(){
  const m=mesh("rain-gardens-exchange-yard");
  compactedGravel(m);paths(m);nurseryWaymarks(m);bedRoundels(m);seedHallSign(m);
  return m;
}
