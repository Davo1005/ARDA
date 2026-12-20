import {mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const night="flRubber", sea="beatOcean", bay="wakeShade", teal="beatTeal";
const mint="tapeWire", frost="dbTooth", ivory="beatIvory", skin="dbSocket";
const amber="beatAmber", honey="beatBrass", rust="tapeTrack", red="beatHull", flame="dbCrank";
const tau=2*Math.PI;

// A cut-paper design transferred to the deck retaining wall in chalk and enamel.
// Centimetres across the wall. +Z is right when looking out of the side gate.
function paint(m){
  const p=panel(m,q=>q,-1);
  function shape(c,d,...points){p.patch(c,points.map(([u,v])=>[u,v,d]));}
  function oval(c,d,x,y,w,h,s=0,n=18){
    shape(c,d,...Array.from({length:n},(_,i)=>{
      const t=i*tau/n;
      return [x+w*Math.cos(t),y+h*Math.sin(t)+s*Math.cos(t)];
    }));
  }
  const rect=(c,d,x,y,w,h)=>p.rect(c,x,y,d,w,h);
  const disk=(c,d,x,y,r,n=12)=>p.disk(c,x,y,d,r,n);
  const line=(c,d,x,y,u,v,w)=>p.brace(c,x,y,u,v,w,d);
  return {shape,rect,disk,line,oval};
}

function shore({shape,rect,disk,line}){
  const cut=(c,d,p,t)=>shape(c,d,[p+t,p],[380-p-t,p],[380-p,p+t],[380-p,220-p-t],
    [380-p-t,220-p],[p+t,220-p],[p,220-p-t],[p,p+t]);
  // Draw the inset first so depth can reject the two hidden backing layers.
  // Keep the finer overlapping marks in their painted order.
  cut(sea,2,5,11);
  cut(amber,1,3,12);
  cut(night,0,0,14);
  // Morning through the courtyard grille. The lower edge follows the roofs.
  disk(honey,3,76,133,64,30);
  disk(amber,4,76,133,59,30);
  for(let i=0;i<4;i++)rect(sea,5,76,91+i*9,128,3);
  // The five tick heights match the hand-played radio call.
  [.43,.81,.59,1,.47].forEach((n,i)=>rect(amber,4,166+12*i,14,6,n*14));
  for(const [x,y] of [[22,23],[358,23],[22,197],[358,197]]){
    disk(teal,3,x,y,8,8);
    disk(ivory,4,x,y,3.5,6);
  }
  const roofs=[[139,39,24],[166,48,30],[193,35,26],[219,41,22],[304,42,34],[336,36,23]];
  for(const [i,[x,y,w]] of roofs.entries()){
    const l=x-w/2,r=x+w/2;
    shape(i%2?teal:bay,4,[l,21],[r,21],[r,y],[l,y]);
    shape(i%2?red:teal,5,[l-2,y],[x,y+10],[r+2,y]);
    for(const t of [-1,1])rect(i%2?amber:frost,6,x+t*5,y-7,4,8);
  }
  line(teal,7,119,21,338,21,2);
  line(honey,4,127,198,333,198,1.8);
}

function carrier({shape,rect,disk,line}){
  // A fixed cold pulse train ends at a split terminal.
  shape(night,6,[127,180],[137,193],[176,193],[187,175],[171,143],[139,143],[127,157]);
  line(bay,7,156,171,268,171,32);
  line(mint,8,156,158,265,158,2.8);
  for(let i=0;i<4;i++){
    const x=188+21*i;
    rect(night,9,x,170,17,37);
    rect(mint,10,x,171,11,30);
    rect(frost,11,x,182,11,6);
  }
  shape(frost,8,[130,170],[142,185],[163,185],[175,170],[163,155],[142,155]);
  disk(night,9,153,170,15,14);
  disk(flame,10,153,170,12,14);
  disk(night,11,153,170,7);
  disk(ivory,12,156,174,3.5,8);
  line(red,12,131,148,173,148,3);
  for(let i=0;i<2;i++)line(flame,13,262+i*7,150,268+i*7,165,3);
}

function musician({shape,disk,line}){
  // Sleeves, a loose crimson scarf and a warm profile against the sunrise.
  shape(night,7,[20,24],[20,63],[58,104],[105,99],[132,74],[145,23]);
  shape(teal,8,[26,25],[28,62],[57,99],[96,94],[131,68],[128,26]);
  shape(rust,8,[61,103],[69,149],[100,136],[93,89]);
  shape(skin,9,[74,103],[73,139],[97,125],[90,95],[81,90]);
  shape(red,10,[58,114],[105,91],[97,79],[49,95]);
  shape(flame,11,[52,107],[106,91],[101,84],[48,99]);
  shape(red,10,[64,99],[18,130],[26,111],[50,96]);
  shape(flame,11,[61,102],[20,98],[38,88],[57,95]);
  // Hair piled high with a band of alternating stitches.
  disk(night,7,50,152,21,15);
  disk(night,7,73,160,25,15);
  disk(night,7,94,153,24,15);
  shape(night,8,[54,117],[45,158],[108,160],[101,135],[76,118]);
  shape(skin,9,[76,130],[83,156],[109,153],[112,140],[109,121],[101,109],[92,110]);
  shape(skin,10,[107,142],[118,128],[107,126]);
  shape(rust,10,[79,130],[102,109],[92,110],[79,119]);
  disk(skin,10,75,132,8);
  disk(rust,11,75,132,4);
  line(night,11,96,141,106,141,2.5);
  line(night,11,98,136,104,135,2);
  line(red,11,103,121,111,122,2.3);
  disk(honey,12,73,121,5);
  disk(ivory,13,72,123,2,7);
  shape(red,11,[45,152],[50,162],[109,161],[117,153],[100,152]);
  for(let i=0;i<5;i++)line(amber,12,55+11*i,154,60+11*i,160,2.7);
  // Raised elbow behind the neck, white cuff below the fretting hand.
  shape(teal,9,[110,69],[147,65],[159,47],[118,40]);
  shape(teal,9,[147,65],[169,86],[181,73],[159,47]);
  line(ivory,10,160,82,177,67,7);
}

function strings({shape,disk,line,oval}){
  // Waist, two bouts, sound hole. The four courses travel beyond the pegs.
  for(const [d,r,c] of [[12,3,night],[13,1,ivory],[14,0,honey]]){
    oval(c,d,91,57,34+r,31+r,6,20);
    oval(c,d,123,72,24+r,23+r,5,16);
  }
  disk(rust,15,110,66,17,18);
  disk(amber,16,110,66,14,18);
  disk(night,17,110,66,11,18);
  line(night,17,129,74,201,108,17);
  line(rust,17,193,104,217,115,22);
  line(rust,16,75,40,86,64,7);
  for(let i=0;i<5;i++)line(ivory,18,138+9*i,83+4.25*i,143+9*i,72+4.25*i,1.4);
  for(const s of [-1,1])for(const a of [199,211]){
    disk(ivory,19,a-s*5,106+(a-199)*.47+s*12,3.7,7);
  }
  for(let i=0;i<4;i++){
    const y=48+2.7*i;
    line(i%2?amber:ivory,20,81,y,213,y+62,1.05);
    line(i%2?amber:ivory,21,212,y+62,233,y+37+2*i,1.55);
  }
  // Fingers overlap the fingerboard. The nearer hand strikes above the bridge.
  line(skin,22,167,79,178,90,12);
  for(let i=0;i<3;i++)line(skin,23,170+i*5,94+i*2,166+i*5,103+i*2,4);
  shape(sea,22,[27,58],[37,79],[55,71],[61,45],[37,39]);
  line(ivory,23,48,49,59,67,7);
  shape(skin,24,[53,53],[61,67],[78,70],[91,58],[74,52]);
  line(skin,25,74,64,90,65,4);
  for(let i=0;i<2;i++)line(rust,25,78-i*4,61-i*2,85-i*4,56-i*2,1.4);
}

function answer({shape,rect,line,oval}){
  // Single gold quaver followed by one broad right arrow. Both silhouettes
  // are complete in the standing and crouching views through the gate.
  for(const [i,c] of [rust,amber].entries()){
    const d=12+i*3,shift=i*3;
    oval(c,d,256,85+shift,30,20,9,22);
    rect(c,d+1,280,128+shift,12,93);
    shape(c,d+1,[274,169+shift],[275,186+shift],[309,164+shift],[322,143+shift],[305,142+shift]);
    shape(c,d+1,[305,142+shift],[322,143+shift],[317,125+shift],[310,118+shift]);
  }
  oval(ivory,18,249,94,13,4,5,12);
  line(ivory,18,277,104,277,166,2);
  for(const [x,y,u,v] of [[240,61,232,53],[256,57,255,46],[273,60,279,52],
    [292,175,306,191],[309,167,331,178],[324,154,340,156]]){
    line(amber,18,x,y,u,v,3);
  }
  for(const [i,c] of [rust,amber,ivory].entries()){
    const d=19+i*2,y=87+Math.min(i,1)*4;
    rect(c,d,307,y,67,i===2?13:24);
    const w=i===2?24:38,x=i===2?330:324;
    shape(c,d+1,[x,y-w],[x+w*1.15,y],[x,y+w]);
  }
  line(honey,25,291,83,297,100,3);
}

export function restRight(){
  const m=mesh("resonance-rest-right");
  m.decoration=true;
  const p=paint(m);
  shore(p);
  carrier(p);
  musician(p);
  strings(p);
  answer(p);
  // Resolve the winding in the flat stencil before rotating onto the +X face.
  m.vertices=m.vertices.map(([u,v,d])=>[-29.04+.00045+.00014*d,.315+v*.01,-.855+u*.01]);
  return m;
}
