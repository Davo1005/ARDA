import {fourfoldKey} from "./fourfold.js";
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
  const relief=(mat,points)=>surface(mat,points.map(([x,y,d])=>at(x,y,d)));
  return {stamp,strip,stroke,disk,casework,ratio,relief};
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

// The mail rides behind the last punched ticket. Match the seal to the
// round brass key on the turnout. Keep the bottom perforations exposed.
function lastLetter({strip,stamp,stroke,disk},side){
  const manual=side<0,seal=manual?scarlet:ice;
  strip(paper,.426,64,46,17,20);
  for(let i=0;i<4;i++)strip(black,.429,65.7+3.72*i,47.2,1.48,1.9);
  for(let x=64.6;x<81;x+=2)strip(paint,.428,x,50.5,1.2,.42);
  stamp(black,.43,61,52,83.5,52,83.5,69,61,69);
  strip(wire,.432,61.6,53,21.3,15.3);
  for(const s of [-1,1]){
    const edge=72.25+s*10.15;
    stroke(brass,.434,.7,edge,53.7,72.25,62.5);
    stroke(jade,.435,1,edge,67.5,72.25,58.8);
  }
  if(manual){
    stamp(enamel,.436,62.6,67.7,72.25,59.8,81.9,67.7);
    disk(brass,.438,72.25,60,4.35,16);
    disk(seal,.44,72.25,60,3.55,16);
    stamp(wire,.442,70.6,59,71.8,61.9,73.2,59);
    stamp(wire,.443,72.3,59,73.2,61,74,59);
    for(let i=0;i<3;i++)strip(scarlet,.44,63+i*1.8,54.4,1,.9);
  }else{
    strip(black,.438,65,56,14.5,9);
    for(const [x,w] of [[66,1],[68,.5],[69,2],[72,1],[74,2.4],[77,1.5]])
      strip(wire,.44,x,57,w,7);
    strip(seal,.442,59.7,59.8,26,1);
    for(const s of [-1,1])stroke(signal,.444,1.2,80,58,86,58+s*4.5);
  }
  for(const x of [60,86]){
    strip(metal,.421,x,70,3,4);
    strip(manual?signal:ice,.424,x+.6,70.8,1.8,2.4);
  }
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
  lastLetter(p,side);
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

// The tall case has just enough room above its waybill for a sectioned
// brass bell. Its hollow skirt, raised lip and crown follow separate arcs.
function porterBell(p,manual){
  const x=73.55;
  p.strip(iron,.410,x-4.1,76.5,8.2,2.5);
  p.disk(manual?copper:metal,.415,x,77.7,1.45,8);
  const rings=[[66.65,7.6],[67.65,7.6],[69.55,5.57],[72.85,4.83],[74.85,4.03],[76.4,2.02]];
  const point=([y,r],i)=>{
    const a=(i/8-.5)*Math.PI;
    return [x+r*Math.sin(a),y,.408+.032*(r/7.6)*Math.cos(a)];
  };
  for(let j=0;j<rings.length-1;j++){
    for(let i=0;i<8;i++){
      const mat=j===0?(manual?brass:metal):i<2?copper:i===3 && j===1?enamel:brass;
      p.relief(mat,[point(rings[j],i),point(rings[j],i+1),
        point(rings[j+1],i+1),point(rings[j+1],i)]);
    }
  }
  // The lower ellipse is the dark opening. Its thin rim remains visible
  // behind the striker when viewed from either platform approach.
  const lip=[];
  for(let i=0;i<12;i++){
    const a=i*Math.PI/6;
    lip.push(x+7.6*Math.cos(a),66.65+.72*Math.sin(a));
  }
  p.stamp(black,.441,...lip);
  p.stroke(iron,.442,.74,x,66.9,x+.7,65.35);
  p.disk(manual?brass:copper,.444,x+.77,65.2,.95,8);
  if(manual){
    p.stroke(scarlet,.435,.75,x+1.0,77.4,77.2,79.75);
    p.strip(scarlet,.435,77.1,79.47,12.1,.6);
    p.stroke(scarlet,.435,.68,89.1,79.73,88.9,72.7);
    p.stamp(scarlet,.439,88.9,73.0,90.6,69.7,90.0,67.8,87.4,67.8,86.9,69.7);
    p.strip(brass,.441,87.3,68.3,2.9,.66);
  }else{
    // Two stepped jaws enclose the waist; their luminous tips stop short
    // of the clapper. Both brackets sit clear of the original straps.
    for(const sign of [-1,1]){
      const outer=x+sign*7.75,inner=x+sign*4.15;
      p.stroke(metal,.442,1.45,outer,73,inner,71.9);
      p.stroke(jade,.443,1.85,inner,71.9,inner,70.1);
      p.disk(ice,.444,outer,73,.72,7);
    }
    p.strip(ice,.445,x-5.15,70.7,10.3,.67);
    p.stamp(scarlet,.437,87.1,68.2,91.1,68.2,89.1,73.2);
    p.strip(wire,.440,88.85,69.9,.56,1.45);
  }
}

function radioLead(p,manual){
  // On the shelf above the smaller suitcase, the receiver's coil and
  // tuning needle mirror the automatic pickup and its warning bars.
  p.strip(iron,.402,9,78.35,34.1,10.9);
  p.strip(manual?jade:black,.409,9.6,78.95,32.9,9.7);
  if(manual){
    p.strip(enamel,.416,12.4,81,13.2,4.5);
    for(let i=0;i<5;i++)p.stroke(copper,.424,1.35,13.2+i*2.3,80.65,14.25+i*2.3,85.85);
    for(const u of [12.0,25.9])p.strip(brass,.427,u,80.4,.9,6.25);
    p.disk(brass,.419,34.1,83.7,3.74,12);
    p.disk(paper,.424,34.1,83.7,2.94,12);
    p.stroke(scarlet,.428,.75,32.3,82.2,35.6,85.4);
  }else{
    p.disk(metal,.416,17.65,83.75,4.16,12);
    p.disk(jade,.423,17.65,83.75,3.24,12);
    p.disk(ice,.430,17.65,83.75,1.93,10);
    p.disk(black,.434,17.65,83.75,1.11,8);
    for(let i=0;i<4;i++)p.strip(i===3?signal:scarlet,.429,25.9+i*3.15,81.2,1.7,3.20+i*.67);
  }
  const lead=(x,y,u,v)=>p.stroke(copper,.420,.82,x,y,u,v);
  lead(42.5,84.0,46.5,87.5);lead(46.5,87.5,manual?62:56.5,87.5);
  if(!manual){
    lead(56.5,87.5,58.3,85.9);lead(61.4,86.5,63.0,88.0);
    p.stroke(wire,.424,.49,58.1,86.1,59.2,85.4);
    p.stroke(wire,.424,.49,60.55,86.0,61.6,86.6);
  }
  lead(manual?62:63,manual?87.5:88,87.8,87.5);
  lead(87.8,87.5,89.1,85.25);lead(89.1,85.25,89.1,79.75);
  p.disk(manual?brass:signal,.431,89.1,79.75,1.05,8);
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
  porterBell(p,side<0);
  radioLead(p,side<0);
}

// The stub carries the ridge stamp from the luggage desk. The fourth
// hole lines up with the short amber pulse on the departure board.
function transitStub({strip,stamp,stroke,disk},manual){
  stamp(paper,.424,11,41,15,37,37,37,41,41,41,65,11,65);
  strip(manual?jade:scarlet,.425,11,61,30,4);
  strip(brass,.426,13,46,26,1);
  if(manual){
    disk(scarlet,.427,31.2,55.5,4.1,14);
    stamp(jade,.43,13,48,21.5,59.5,31,48);
    stamp(jade,.431,24,48,31,54,38,48);
    stamp(enamel,.432,18.3,55.2,21.5,59.5,25,55.2);
  }else{
    for(const [x,w] of [[14,2],[18,1],[21,3],[26,1],[29,2],[33,1],[36,2]])strip(black,.43,x,49,w,10);
    strip(ice,.437,12,52,28,1.8);
  }
  for(let i=0;i<5;i++){
    const x=15+i*5.5;
    if(i!==3)disk(black,.433,x,42,1.53,8);
    else if(manual){
      disk(jade,.433,x,42,2.5,12);
      disk(signal,.436,x,42,1.48,8);
    }else{
      for(const s of [-1,1])stroke(scarlet,.436,1.5,x-2,42+2*s,x+2,42-2*s);
    }
  }
}

function punch(p,side){
  const {casework,strip,stroke,disk}=p,manual=side<0;
  casework(6,32,40,56,panel);
  casework(54,30,40,59,manual?jade:iron);
  // Feed rollers, slotted brass throat and a hanging punched ticket.
  strip(brass,.409,9,58,34,19);
  strip(black,.412,10,60,32,13);
  strip(metal,.418,11,67,30,4);
  for(const x of [13,39])disk(iron,.42,x,69,1.34,8);
  for(let i=0;i<5;i++)strip(i===3?signal:metal,.42,14+i*5.4,79,2.5,i===3?2:4);
  transitStub(p,manual);
  for(const x of [60,72,84]){
    strip(black,.412,x,50,5,31);
    strip(x===72?signal:ice,.416,x+1,54,3,x===72?7:21);
  }
  // A lever jams the bank of counters. The machine grips the other end.
  stroke(black,.421,7,61,73,86,52);
  stroke(manual?brass:metal,.423,4,61,73,86,52);
  disk(black,.425,63,71,4.7,12);
  disk(copper,.428,63,71,3.6,12);
  disk(metal,.43,63,71,1.75,6);
  stroke(manual?scarlet:black,.427,6.8,82,55,87,51);
  strip(black,.412,59,36,30,8);
  for(let i=0;i<5;i++)strip(i===3?signal:manual?enamel:ice,.419,61+i*5.5,38,4,i===3?2:4);
}

function clockRelay(p){
  const {casework,disk,strip,stroke,ratio}=p;
  casework(5,29,41,61,jade);
  disk(black,.41,25,60,24,16);
  disk(enamel,.413,25,60,21.5,16);
  // The four-lobed keyway is on the dial itself, below the hand and inside its minute track.
  disk(brass,.41312,25-ratio*8.4,52.1,7.3,16);
  disk(jade,.41321,25-ratio*8.4,52.1,6.9,16);
  fourfoldKey((mat,points)=>p.stamp(mat,.41335,...points.flatMap(([u,v])=>
    [25+ratio*(-8.4+u*5.85),52.1+v*5.85])),"keyway");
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

function opticalGate(p,side){
  const {casework,strip,disk,stroke,stamp}=p,manual=side<0;
  casework(5,31,41,58,iron);
  casework(54,31,41,58,panel);
  disk(black,.409,25,63,15.6,24);
  disk(metal,.411,25,63,14.2,24);
  disk(panel,.413,25,63,12.6,20);
  // Opposing blades repeat the shape of the hand-stamped peaks.
  if(manual){
    disk(ice,.415,25,63,9.8,18);
    stamp(jade,.417,12,58,20,67,30,58);
    stamp(jade,.418,22,58,29,64,38,58);
    disk(signal,.42,30,68,2.4,10);
  }else{
    disk(ice,.415,25,63,9.1,16);
    disk(black,.418,25,63,6.1,14);
    strip(ice,.421,23.2,57,3.6,12);
    disk(wire,.423,19,67,1.55,8);
  }
  strip(black,.416,11,39,29,6);
  strip(signal,.42,16,40,11,3);
  for(let i=0;i<7;i++)strip(i===3?signal:metal,.411,60+i*4.3,56,2.2,22);
  stroke(black,.415,5,61,78,86,51);
  for(const [x,y] of [[61,67],[89,55]]){
    disk(black,.419,x,y,3.65,10);
    disk(brass,.423,x,y,2.76,8);
  }
  splice(p,61,67,[68,47,83,40,89,55]);
  strip(black,.416,63,80,22,4.5);
  for(let i=0;i<5;i++)strip(i===3?signal:manual?enamel:ice,.42,65+i*3.96,81,2.4,i===3?1.1:2.5);
}

// A notched brass collar turns with each handle. A service clamp locks
// both handles on the far face, where the reader replaces the crest.
function switchKey({strip,stroke,stamp,disk},x,tip,manual){
  const sense=Math.sign(tip-x);
  for(const s of [-1,1]){
    strip(iron,.411,x+s*5.5-.55,52,1.1,24);
    for(let y=55;y<=75;y+=5)strip(metal,.413,x+s*6.9-1,y,2,.66);
    disk(brass,.408,x+s*15,80,1.25,8);
    stroke(black,.411,.45,x+s*15-.55,79.5,x+s*15+.55,80.5);
  }
  disk(black,.419,x,47,9,20);
  disk(manual?brass:metal,.421,x,47,8,20);
  disk(iron,.423,x,47,6.8,18);
  for(let i=0;i<8;i++){
    const a=Math.PI*i/4;
    disk(metal,.425,x+4.72*Math.cos(a),47+5.65*Math.sin(a),.73,6);
  }
  stroke(wire,.419,.67,x+.65,54,tip,68);
  for(const dx of [-4.5,4.5])strip(brass,.425,tip+dx-.35,68.7,.7,6.6);
  if(manual){
    disk(scarlet,.428,x,47,4.4,16);
    stamp(wire,.43,x-3,45.8,x-.9,49.4,x+1.2,45.8);
    stamp(wire,.431,x+.2,45.8,x+1.55,48.3,x+2.9,45.8);
    // The porters looped wire between the pivot and a pair of binding posts.
    const binding=x-sense*13;
    stroke(copper,.424,1.18,x-sense*6.4,45,binding,49);
    stroke(copper,.424,1.18,binding,49,binding,62);
    for(const y of [49,62]){
      disk(black,.425,binding,y,3);
      disk(brass,.427,binding,y,2);
      disk(signal,.43,binding,y,.9,8);
    }
  }else{
    disk(black,.427,x,47,4.42,14);
    disk(ice,.429,x,47,3.5,14);
    strip(black,.432,x-.72,44.4,1.44,5.2);
    strip(black,.425,x-11,56,22,8);
    strip(metal,.427,x-10.5,57,21,6);
    for(let i=0;i<5;i++)stroke(black,.429,1.9,x-10+4*i,57,x-7.4+4*i,63);
    strip(signal,.431,x-12,59.25,24,1.5);
  }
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
    switchKey(p,u,tip,side<0);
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
