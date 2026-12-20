import {box,face,mesh,strut} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const ink="spInk",dusk="spDusk",ice="spIce",sky="spSky",snow="spSnow",
  red="spRed",rust="spRust",gold="spGold",sun="spSun",pine="spPine";

// The westbound courier mark repeats on the loading doors and on the road.
function west(p,x,y,size,tone,layer){
  for(const side of [-1,1])
    p.brace(tone,x+.27*size,y+.49*size*side,x-.27*size,y,.22*size,layer);
}

function hub(p){
  p.disk(ink,0,0,2,.94,24);
  p.disk(snow,0,0,3,.86,24);
  p.disk(gold,0,0,4,.8,24);
  p.disk(dusk,0,0,5,.69,24);
  for(let i=0;i<6;i++){
    const t=(i+.22)*Math.PI/6,x=.71*Math.cos(t),y=.71*Math.sin(t);
    p.brace(gold,-x,-y,x,y,.046,6);
  }
  p.disk(ink,0,0,7,.425,20);
  p.disk(red,0,0,8,.36,20);
  p.rect(snow,0,0,9,.5,.16);
  p.rect(snow,0,0,10,.16,.5);
}

function parcel(p,x){
  p.rect(ink,x,0,2,1.1,1);
  p.rect(gold,x,0,3,.96,.86);
  p.rect("spCopper",x,0,4,.19,.86);
  p.rect(snow,x,.15,5,.96,.1);
  p.rect(ink,x-.255,-.2,5,.23,.11);
}

// Retrofit the two north lofts in streetscape.js. All solid trim and snow
// stay beyond the district edge at z=26, clear of both playable entrances.
function loft(m,x,z,w,h,east){
  const eave=east?2.55:2.08, paint=east?pine:rust;
  const wall=(u,v,t,b,y,d)=>box(m,t,x+u,v,z-d/2,b,y,d);
  wall(0,h-.3,ink,w+.14,.27,.22);
  wall(0,h+.28,snow,w+.31,.13,.22);
  for(const sign of [-1,1]){
    wall(sign*(w/2-.22),h/2,ink,.14,h,.14);
    wall(sign*(w/2-.22),h/2,"spCopper",.072,h,.18);
  }
  for(let j=1;j<=2;j++){
    const y=1+j*h*.25;
    wall(0,y-.82,dusk,w-.48,.1,.13);
    for(let i=-1;i<=1;i++){
      const u=i*w*.28, lit=(j+i+(east?0:1))%3===0;
      const glass=panel(m,([a,b,c])=>[x+u+a,y+b,z-.10-c*.004],-1);
      glass.rect(ink,0,0,0,1.09,1.46);
      glass.rect(lit?gold:"spBlue",0,0,1,.89,1.29);
      glass.rect(lit?sun:sky,0,.39,2,.89,.49);
      glass.rect(ink,0,.17,3,.91,.07);
      glass.rect(ink,0,0,4,.064,1.33);
      wall(u,y-.69,snow,1.27,.11,.26);
      wall(u,y+.76,"spCopper",1.22,.1,.21);
    }
  }
  const gate=panel(m,([a,b,c])=>[x+a,eave*.5+b,z-.036-c*.004],-1);
  gate.rect(ink,0,0,0,w-.66,eave);
  gate.rect(paint,0,0,1,w-.94,eave-.26);
  for(const side of [-1,1]){
    const u=side*w*.29;
    gate.rect(ink,u,0,2,1.99,eave-.26);
    gate.rect(dusk,u,0,3,1.86,eave-.37);
    for(const k of [-1,1]) west(gate,u+k*.39,0,1.02,k===1?gold:snow,4);
    wall(u,eave-.18,ink,.85,.29,.22);
    wall(u,eave-.2,sun,.66,.135,.27);
    strut(m,ink,[x+u,eave-.39,z-.15],[x+u,eave,z-.89],.065);
  }
  if(east)hub(gate);
  else parcel(gate,0);
  wall(0,eave,ink,w-.21,.14,1.03);
  wall(0,eave+.095,snow,w-.12,.1,1.07);
  for(let i=-5;i<=5;i++)
    box(m,i%2?paint:snow,x+i*(w-.22)/11,eave-.074,z-1.041,(w-.22)/11,.178,.042);
}

function turn(m,x,z,angle){
  const c=Math.cos(angle),s=Math.sin(angle);
  // Inlaid paint, in draw order. No depth writes over boots or dropped items.
  const mark=(tone,points)=>{
    face(m,tone,points.map(([u,v])=>[x+c*u-s*v,.012,z+s*u+c*v]));
    m.faces[m.faces.length-1].decal=true;
  };
  for(const i of [-.4,.4]){
    mark(gold,[[i-.37,0],[i+.19,.62],[i+.52,.62],[i-.04,0]]);
    mark(gold,[[i-.37,0],[i-.04,0],[i+.52,-.62],[i+.19,-.62]]);
  }
  for(const k of [-.8,.8])mark(snow,[[-.68,k],[-.68,k+.065],[.75,k+.065],[.75,k]]);
}

export function courierYard(){
  const m=mesh("courier-yard");
  m.decoration=true;
  loft(m,28.5,30.25,7.8,10,true);
  loft(m,20,28.25,6.8,8,false);
  box(m,"granite",24,-.055,28.2,18,.11,4.3);
  box(m,snow,24,.064,26.34,18,.128,.37);
  for(const x of [16.55,23.67,24.33,32.35]){
    box(m,ink,x,.47,26.38,.18,.94,.18);
    box(m,gold,x,.72,26.38,.19,.18,.19);
    box(m,snow,x,.96,26.38,.225,.07,.225);
  }
  turn(m,23.62,19.6,0);
  turn(m,16.1,19.5,-.55);
  return m;
}
