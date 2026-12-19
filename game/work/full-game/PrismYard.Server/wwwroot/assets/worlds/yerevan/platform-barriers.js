import {bindWestEdge,stampWaybill} from "./waybill.js";
import {box,face,mesh} from "../../depot/geometry.js";

const black="flRubber",iron="districtIron",brass="districtBrass",copper="flCopper",
  enamel="clock-enamel",jade="clock-deepgreen",scarlet="clock-lacquer",wire="flChalk",
  panel="flGlass",metal="flAluminium",wood="districtWood",strap="flTimber",
  signal="flLamp",ice="flGlow",paper="flPlaster",paint="flPaintSteel";

// Station fabricators kept the concrete sill, lamp clips, uprights and top
// rail. Each cassette fits between the uprights. Coordinates read left to
// right from either approach, 0..100 across the barrier and 0..100 up.
function workshop(m,side,ratio){
  const at=(x,y,d)=>[side*(.5-x/100),y/100,d*side];
  function surface(mat,points){
    // The corner lists below are counterclockwise as seen from the track.
    face(m,mat,points.reverse());
  }
  function stamp(mat,d,...xy){
    const points=[];
    for(let i=0;i<xy.length;i+=2)points.push(at(xy[i],xy[i+1],d));
    surface(mat,points);
  }
  function strip(mat,d,x,y,w,h){
    stamp(mat,d,x,y,x+w,y,x+w,y+h,x,y+h);
  }
  function stroke(mat,d,width,x,y,u,v){
    const dx=(u-x)/ratio,dy=v-y,s=width/(2*Math.hypot(dx,dy));
    const a=dy*s*ratio,b=dx*s;
    stamp(mat,d,x+a,y-b,u+a,v-b,u-a,v+b,x-a,y+b);
  }
  function disk(mat,d,x,y,r,n=10){
    const points=[];
    for(let i=0;i<n;i++){
      const a=2*Math.PI*i/n;
      points.push(at(x+ratio*r*Math.cos(a),y+r*Math.sin(a),d));
    }
    surface(mat,points);
  }
  // Four raked edges over the louvres and a thin reveal around the enamel.
  function casework(x,y,w,h,mat){
    const bezel=(gap,d)=>[at(x+gap,y+gap,d),at(x+w-gap,y+gap,d),
      at(x+w-gap,y+h-gap,d),at(x+gap,y+h-gap,d)];
    const base=bezel(0,.379),lip=bezel(1.2,.401);
    for(let i=0;i<4;i++){
      const j=(i+1)%4;
      surface([black,iron,metal,iron][i],[base[i],base[j],lip[j],lip[i]]);
    }
    surface(brass,lip);
    strip(mat,.404,x+2.1,y+2.1,w-4.2,h-4.2);
  }
  return {stamp,strip,stroke,disk,casework,ratio};
}

const segments=["abcdef","bc","abdeg","abcdg","bcfg","acdfg","acdefg","abc","abcdefg","abcdfg"];
function digit(p,value,x,y,w,h,colour){
  const t=Math.min(w*.21,h*.105);
  const bars={a:[0,h-t,w,t],b:[w-t,h/2,t,h/2],c:[w-t,0,t,h/2],d:[0,0,w,t],
    e:[0,0,t,h/2],f:[0,h/2,t,h/2],g:[0,(h-t)/2,w,t]};
  for(const letter of segments[value]){
    const [u,v,a,b]=bars[letter];
    p.strip(colour,.419,x+u,y+v,a,b);
  }
}

function ticket(p,x,y,w,h){
  const {strip,stamp}=p;
  stamp(paper,.428,x,y+2,x+2,y,x+w,y+2,x+w,y+h,x,y+h);
  strip(paint,.43,x+1,y+h*.6,w-2,h*.17);
  strip(brass,.43,x+2,y+h*.38,w-4,1.3);
  for(let i=0;i<4;i++)strip(black,.432,x+w*(.1+.22*i),y+2,w*.09,1.6);
}

function splice(p,x,y,points){
  for(let i=0;i<points.length;i+=2){
    const u=points[i],v=points[i+1];
    p.stroke(black,.429,3,x,y,u,v);
    p.stroke(copper,.432,1.55,x,y,u,v);
    x=u;y=v;
  }
  p.strip(wire,.435,x-1.6,y-2,3.2,4);
}

// A painted route plate opposite the ticket box. The slots are patched with
// different metals on the public and service faces.
function platformNumber(p,side){
  const {casework,strip,stamp}=p;
  casework(6,35,39,51,jade);
  digit(p,0,12,48,11,29,enamel);
  digit(p,2,27,48,12,29,enamel);
  strip(brass,.416,12,42,27,1.2);
  casework(55,33,39,54,scarlet);
  strip(black,.414,59,59,31,17);
  strip(side===1?metal:brass,.417,61,60,27,3);
  ticket(p,64,45,17,21);
  strip(black,.415,60,39,28,3);
  stamp(wire,.423,83,48,89,53,87,56,81,51);
}

// The lower row once displayed four blanks. The porters fit two tape
// reels behind the first pair and read the five pulses from the relay.
function departureTape(p,side){
  const {strip,disk,stroke,ratio}=p;
  const manual=side<0;
  strip(manual?jade:panel,.414,59,36,31,21);
  strip(black,.416,59.6,37.2,14.8,18.6);
  for(const x of [63.5,70.5]){
    if(manual){
      disk(copper,.418,x,47,7.4,16);
      disk(brass,.42,x,47,6.3,16);
      for(let i=0;i<3;i++){
        const a=(i*2+(x<67?0:1))*Math.PI/3;
        disk(black,.422,x+ratio*3.8*Math.sin(a),47+3.8*Math.cos(a),1.52,7);
      }
      disk(paper,.422,x,47,1.54,8);
    }else{
      disk(ice,.418,x,47,7,8);
      disk(panel,.42,x,47,5.4,8);
      disk(black,.422,x,47,3.5,8);
      strip(metal,.424,x-.4,45,.8,4);
    }
  }
  if(manual){
    stroke(wire,.424,.94,61,42,63,38.7);
    strip(wire,.424,63,38.23,8,.94);
    stroke(wire,.424,.94,71,38.7,73,42);
    strip(scarlet,.426,66,37.7,2,2);
  }else{
    strip(signal,.426,60.3,43.5,13.4,1.1);
  }
  strip(black,.416,75.4,37.2,13.9,18.6);
  for(const [i,h] of [5,8,10,4,6].entries()){
    const x=76.7+i*2.45;
    if(i!==3 || manual)strip(i===3?signal:manual?enamel:ice,.42,x,46.5-h*.7,1.55,h*1.4);
    else{
      for(const sign of [-1,1])stroke(signal,.42,1.1,x-.55,46.5-sign*3,x+2.1,46.5+sign*3);
    }
  }
}

// A brass hand points to four on the public side. The sorter opposite
// closes its aperture over the fourth pulse.
function windingDial(p,side){
  const {disk,strip,stroke,ratio}=p;
  const x=38,y=58.5;
  if(side<0){
    disk(copper,.416,x,y,8.5,16);
    disk(paper,.418,x,y,7.6,16);
    for(let i=0;i<4;i++){
      const a=i*Math.PI/2,u=ratio*Math.sin(a),v=Math.cos(a);
      stroke(iron,.42,1.2,x+5.4*u,y+5.4*v,x+6.9*u,y+6.9*v);
    }
    strip(black,.422,x-.26,y,.52,5.5);
    stroke(scarlet,.423,1.5,x,y,x+ratio*4.33,y-2.5);
    disk(iron,.424,x,y,1.2,8);
  }else{
    disk(metal,.416,x,y,8.5,8);
    disk(panel,.418,x,y,7.2,8);
    for(let i=0;i<6;i++){
      const a=i*Math.PI/3;
      stroke(ice,.42,1,x+ratio*6.2*Math.cos(a),y+6.2*Math.sin(a),
        x+ratio*3.5*Math.cos(a+.65),y+3.5*Math.sin(a+.65));
    }
    disk(signal,.424,x,y,2.4,8);
  }
}

function departures(p,side){
  const {strip,casework,stroke}=p;
  casework(5,30,41,60,black);
  casework(54,30,41,60,black);
  for(const [y,n,m] of [[63,0,4],[39,1,7]]){
    for(const x of [9,21])strip(panel,.411,x,y-2,10,19);
    digit(p,n,11,y,6,15,paper);
    digit(p,m,23,y,6,15,paper);
    strip(iron,.421,9,y+7,22,.9);
    strip(y===63?signal:ice,.414,35,y+5,6,4);
    if(y===39)continue;
    for(const x of [59,67,75,83]){
      const live=x===75;
      strip(live?scarlet:iron,.414,x,y-2,7,19);
      if(!live)strip(x===67?metal:enamel,.417,x+1,y+6,5,2);
    }
  }
  departureTape(p,side);
  windingDial(p,side);
  stroke(wire,.425,1.8,74,63,83,80);
  if(side<0)stroke(black,.427,2.5,58,57,75,69);
}

function cases(p,side){
  const {casework,strip}=p;
  for(const x of [6,54]){
    const y=x===6?36:30,h=x===6?36:51;
    casework(x,y,40,h,x===6?wood:strap);
    strip(black,.409,x+13,y+h,14,5);
    strip(brass,.412,x+15,y+h,10,3);
    strip(black,.409,x+3,y+h*.64,34,1.5);
    for(const u of [x+7,x+28]){
      strip(scarlet,.412,u,y+2,4,h-4);
      strip(brass,.415,u-1,y+h*.54,6,6);
      strip(black,.418,u,y+h*.54+1.5,4,3);
    }
  }
  stampWaybill(p,side);
}

function punch(p,side){
  const {casework,strip,stroke}=p;
  casework(6,32,40,56,panel);
  casework(54,30,40,59,jade);
  strip(brass,.409,11,52,30,23);
  strip(black,.412,12,56,28,14);
  strip(metal,.418,13,64,26,4);
  ticket(p,16,40,19,22);
  for(const x of [60,72,84]){
    strip(black,.412,x,50,5,31);
    strip(x===72?signal:ice,.416,x+1,54,3,x===72?7:21);
  }
  stroke(black,.421,5,59,72,88,53);
  stroke(side<0?brass:metal,.423,2.2,59,72,88,53);
  strip(wire,.419,59,40,30,2);
}

function clockRelay(p){
  const {casework,disk,strip,stroke,ratio}=p;
  casework(5,29,41,61,jade);
  disk(black,.41,25,60,24,16);
  disk(enamel,.413,25,60,21.5,16);
  for(let i=0;i<12;i++){
    const a=Math.PI*i/6,x=Math.sin(a)*ratio,y=Math.cos(a),r=i%3?17:14;
    stroke(iron,.416,i%3?1.4:2.4,25+x*r,60+y*r,25+x*20,60+y*20);
  }
  stroke(black,.421,2.3,25,60,25,78);
  stroke(scarlet,.422,3.2,25,60,25+ratio*11,53.65);
  disk(brass,.425,25,60,3,6);
  casework(55,29,40,61,black);
  strip(iron,.41,59,61,32,19);
  for(let i=0;i<5;i++)strip(i===3?signal:ice,.412,62+i*5.6,65,2.8,[5,8,10,4,6][i]);
  for(const x of [62,72,82]){
    strip(copper,.411,x,46,6,10);
    strip(brass,.414,x+1,48,4,5);
  }
  splice(p,64,46,[69,37,82,36,86,50]);
}

function opticalGate(p){
  const {casework,strip,disk,stroke}=p;
  casework(5,31,41,58,iron);
  casework(54,31,41,58,panel);
  disk(black,.41,25,63,12,12);
  disk(ice,.413,25,63,9.5,12);
  disk(panel,.415,25,63,7.5,10);
  disk(ice,.418,25,63,3.6,8);
  strip(black,.416,11,40,29,5);
  strip(signal,.42,16,41,11,3);
  for(let i=0;i<7;i++)strip(i===3?signal:metal,.411,60+i*4.3,56,2.2,22);
  stroke(black,.415,5,61,78,86,51);
  splice(p,61,67,[68,47,83,40,89,55]);
}

function points(p,side){
  const {casework,strip,stroke,disk}=p;
  for(const x of [6,54]){
    const u=x+20,tip=u+(x===6?-1:1)*side*9;
    casework(x,31,40,57,x===6?jade:scarlet);
    strip(black,.41,u-5,41,10,36);
    disk(iron,.413,u,47,7,8);
    stroke(brass,.418,4,u,47,tip,72);
    strip(black,.42,tip-6,68,12,8);
    strip(x===6?paper:wire,.423,tip-5,72,10,3);
    strip(x===6?ice:signal,.417,x+28,39,6,3);
  }
}

const fittings=[platformNumber,departures,cases,punch,clockRelay,opticalGate,points];

export function platformBarrier(key,block,index){
  const m=mesh("frontline-screen-"+index);
  box(m,"flIron",0,.47,0,.956,.91,.72);
  // The sill and roof enclose the last two box faces. End posts enclose the
  // preceding pair. Keep that pair on the rotated clock case: its material
  // ranges otherwise bridge more offscreen geometry from the deck.
  const enclosed=block.w>block.d?4:2;
  m.faces.splice(-enclosed,enclosed);
  box(m,"flConcrete",0,.123,0,1,.246,1);
  m.faces.splice(m.faces.length-2,1); // The concrete sill rests at ground level.
  for(const side of [-1,1]){
    const p=workshop(m,side,block.h/Math.max(block.w,block.d));
    // Each folded strip faces outwards, with a sloped catch for the sun.
    for(let i=0;i<6;i++){
      const y=.298+.108*i;
      const at=(x,v,d)=>[side*x,v,d*side];
      face(m,i%2?"flSteel":"flIron",[at(-.461,y-.039,.38),at(.461,y-.039,.38),
        at(.461,y+.039,.38),at(-.461,y+.039,.38)]);
      face(m,iron,[at(-.461,y+.039,.38),at(.461,y+.039,.38),
        at(.461,y+.045,.359),at(-.461,y+.045,.359)]);
    }
    fittings[index](p,side);
  }
  // Keep cassette faces together before adding the continuous frame.
  box(m,"flSteel",0,.962,0,1,.076,.84);
  for(const x of [-.475,0,.475]){
    box(m,paint,x,.602,0,.037,.728,.894);
    m.faces.splice(m.faces.length-2,1); // The post foot sits entirely within the concrete sill.
  }
  for(const x of [-.474,.474])box(m,signal,x,.899,0,.022,.045,.913);
  if(index===1)bindWestEdge(m,block.w,4.275);
  if(index===5)bindWestEdge(m,block.w,1.3);
  return m;
}
