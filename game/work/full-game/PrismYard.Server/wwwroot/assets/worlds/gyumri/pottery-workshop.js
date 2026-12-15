import {box, face, mesh, strut} from "../../depot/geometry.js";

const glaze = color => ({color, surface:{kind:"wet-tile", metres:1, strength:.035, roughness:.36, specular:.42}});
export const potteryMaterials = {
  potTuff:{color:"#554c53"}, potPumice:{color:"#685863"}, potRose:{color:"#b58173"},
  potPink:{color:"#c49a85"}, potMortar:{color:"#453e44"}, potPlaster:{color:"#ead5aa"},
  potCream:glaze("#eadbbb"), potInk:glaze("#263c4d"), potLagoon:glaze("#368a86"),
  potGold:glaze("#d9a351"), potRed:glaze("#aa493e"), potBlue:glaze("#436e88"),
  potClay:{color:"#b87856"}, potSlip:{color:"#c68e67"}, potSmoke:{color:"#352c32"},
  potOak:{color:"#976e4d"}, potOakDark:{color:"#664a3e"}, potOakLight:{color:"#c39969"},
  potIron:{color:"#554e4a"}, potCopper:{color:"#ae7155"}, potGlass:{color:"#829b99"},
  potLamp:{color:"#f7cc81"}, potFloor:{color:"#c5b29c"}, potFloorWarm:{color:"#bda994"}, potGrout:{color:"#ae9a86"}
};

// Move a point around a pot's vertical axis; profiles step back inside at the lip.
function revolve(model,x,base,z,profile,sides=20) {
  const rings=profile.map(([radius,height])=>Array.from({length:sides},(_,i)=>{
    const a=i*2*Math.PI/sides;
    return [x+radius*Math.cos(a),base+height,z+radius*Math.sin(a)];
  }));
  for(let j=1;j<rings.length;j++){
    for(let i=0;i<sides;i++){
      const next=(i+1)%sides;
      face(model,profile[j][2],[rings[j-1][i],rings[j][i],rings[j][next],rings[j-1][next]]);
    }
  }
  face(model,profile.at(-1)[2],rings.at(-1).slice().reverse());
}

function vessel(model,x,y,z,shape,size,body,trim) {
  const profiles={
    pitcher:[[.11,0],[.14,.035],[.195,.14],[.222,.31],[.186,.45],[.106,.52],
      [.097,.63],[.13,.657],[.125,.682],[.092,.682],[.087,.601]],
    bowl:[[.092,0],[.124,.026],[.157,.066],[.208,.145],[.25,.216],[.26,.244],
      [.258,.266],[.228,.262],[.18,.165],[.09,.085]],
    jar:[[.119,0],[.155,.038],[.237,.14],[.252,.289],[.183,.398],[.096,.442],
      [.093,.49],[.128,.504],[.125,.532],[.092,.532],[.083,.470]]
  };
  const profile=profiles[shape].map(([r,h],i,rows)=>[r*size,h*size,i===1?"potClay":
    i===rows.length-3?trim:i===rows.length-1?"potInk":body]);
  revolve(model,x,y,z,profile,18);
  const border=shape==="bowl"?[.219,.254,.246,.262]:shape==="jar"?[.250,.241,.292,.253]:[.222,.235,.278,.222];
  // Two-colour lozenges follow the curved body, visible from both aisles.
  for(let i=0;i<14;i++){
    const a=i*Math.PI/7, step=Math.PI/14;
    const at=(angle,h,r)=>[x+size*r*Math.cos(angle),y+size*h,z+size*r*Math.sin(angle)];
    const [r0,h0,h1,r1]=border;
    const middle=(h0+h1)/2,rmid=(r0+r1)/2+.002;
    face(model,i%2?trim:"potCream",[at(a-step,middle,rmid),at(a,h1,r1+.003),
      at(a+step,middle,rmid),at(a,h0,r0+.003)]);
  }
  if(shape==="pitcher") {
    // A pulled strap joins the neck and shoulder. It projects along the shelf.
    const path=[[0,.566,.093],[0,.626,.209],[0,.548,.297],[0,.40,.303],[0,.31,.21]];
    for(let i=1;i<path.length;i++){
      const p=([dx,h,dz])=>[x+dx*size,y+h*size,z+dz*size];
      strut(model,body,p(path[i-1]),p(path[i]),.043*size,.056*size);
    }
  }
}

// A painted pomegranate dish stands upright on the shelf, facing the room.
function platter(model,x,y,z,r) {
  const point=(a,radius,depth=0)=>[x+depth,y+radius*Math.sin(a),z+radius*Math.cos(a)];
  const circle=(material,cy,cz,rad,depth)=>{
    const ring=Array.from({length:20},(_,i)=>[x+depth,cy+rad*Math.sin(i*Math.PI/10),cz+rad*Math.cos(i*Math.PI/10)]);
    face(model,material,ring);
  };
  for(let i=0;i<32;i++) {
    const a=i*Math.PI/16,b=(i+1)*Math.PI/16;
    face(model,"potClay",[point(a,r,.019),point(a,r,-.011),point(b,r,-.011),point(b,r,.019)]);
    face(model,"potLagoon",[point(a,r,-.013),point(a,r*.84,.007),point(b,r*.84,.007),point(b,r,-.013)]);
    face(model,i%2?"potInk":"potCream",[point(a,r*.965,-.011),point((a+b)/2,r*.86,.004),point(b,r*.965,-.011)]);
  }
  circle("potCream",y,z,r*.845,.010);
  circle("potRed",y-r*.03,z,r*.48,.005);
  const p=(s,t)=>[x+.002,y+r*t,z+r*s];
  face(model,"potRed",[p(-.25,.29),p(-.35,.56),p(-.115,.48),p(0,.66),p(.108,.48),p(.34,.56),p(.25,.29)]);
  for(const [s,t] of [[-.20,.11],[.02,.19],[.20,.08],[-.10,-.05],[.12,-.12],[-.08,-.24]]){
    face(model,"potGold",[p(s-.05,t),p(s,t+.065),p(s+.05,t),p(s,t-.065)]);
  }
}

function potteryShelf(model,block) {
  const {x,z,w,d}=block;
  const timber=(mat,dx,y,dz,width,height,depth)=>box(model,mat,x+dx,y,z+dz,width,height,depth);
  timber("potOakDark",.29,1.22,0,.085,2.43,d);
  for(let i=0;i<16;i++)timber(i%3?"potOak":"potOakDark",.237,1.22,-d/2+(i+.5)*d/16,.028,2.34,d/16-.013);
  for(const h of [.42,1.12,1.88,2.46]){
    timber("potOak",0,h,0,w,.082,d);
    timber("potOakLight",-w/2,h,0,.024,.046,d);
  }
  for(const dz of [-d/2+.064,d/2-.064]) {
    timber("potOakDark",0,1.245,dz,w,2.49,.11);
    timber("potGold",-w/2,1.45,dz,.024,.050,.11);
  }
  const base=.465,mid=1.162,high=1.926;
  const display=[
    [base,-1.85,"bowl",1.10,"potLagoon","potInk"],[base,-.94,"pitcher",.81,"potClay","potCream"],
    [base,.01,"jar",1.0,"potInk","potGold"],[base,1.00,"bowl",.86,"potSlip","potRed"],[base,1.83,"jar",.77,"potRed","potGold"],
    [mid,-1.83,"pitcher",.90,"potLagoon","potGold"],[mid,-1.06,"jar",.74,"potGold","potInk"],
    [mid,1.0,"bowl",1.12,"potLagoon","potInk"],[mid,1.84,"pitcher",.93,"potBlue","potCream"],
    [high,-1.45,"jar",.81,"potRed","potCream"],[high,-.48,"bowl",1.02,"potInk","potGold"],
    [high,.68,"jar",.81,"potLagoon","potInk"],[high,1.65,"bowl",.85,"potGold","potRed"]
  ];
  for(const [level,offset,shape,scale,body,trim] of display)vessel(model,x-.035,level,z+offset,shape,scale,body,trim);
  const plateY=1.535;
  for(const dz of [-.185,.185])timber("potOakDark",-.035,1.20,dz,.31,.13,.05);
  platter(model,x-.065,plateY,z,.35);
}

function throwingWheel(model,block) {
  const {x,z}=block;
  const disc=(radius,h,thickness,mat)=>revolve(model,x,h,z,[[radius,0],[radius,thickness,mat]],20);
  // The spindle, low kickwheel and glazed splash pan are separate silhouettes.
  for(const [dx,dz] of [[-.39,-.31],[.39,-.31],[0,.43]]) {
    strut(model,"potOakDark",[x+dx,.06,z+dz],[x+dx*.69,.823,z+dz*.69],.094);
    strut(model,"potOak",[x+dx*.69,.81,z+dz*.69],[x,.815,z],.105);
  }
  disc(.475,.145,.082,"potOakDark");disc(.472,.223,.022,"potOak");
  for(let i=0;i<8;i++) {
    const a=i*Math.PI/4;
    strut(model,"potOakLight",[x+.162*Math.cos(a),.248,z+.162*Math.sin(a)],
      [x+.42*Math.cos(a),.248,z+.42*Math.sin(a)],.017);
  }
  disc(.057,.245,.704,"potIron");
  revolve(model,x,.796,z,[[.285,0],[.406,.062,"potBlue"],[.430,.138,"potLagoon"],
    [.401,.149,"potCream"],[.374,.075,"potBlue"],[.236,.067,"potInk"]],22);
  disc(.270,.896,.058,"potSmoke");disc(.267,.951,.018,"potSlip");
  revolve(model,x,.972,z,[[.075,0],[.103,.022,"potClay"],[.128,.117,"potSlip"],[.089,.173,"potSlip"],
    [.11,.182,"potClay"],[.082,.182,"potCream"],[.075,.132,"potClay"]],18);
  // The short throwing stool, clay rib and sponge stay within the wheel's floor area.
  box(model,"potOakDark",x,.238,z-.50,.33,.39,.21);
  box(model,"potOak",x,.455,z-.50,.48,.065,.29);
  box(model,"potGold",x+.314,.955,z-.094,.061,.034,.080);
}

function firingOven(model,block) {
  const {x,z,w,d}=block;
  const front=z-d/2;
  box(model,"potTuff",x,.114,z,w,.228,d);
  box(model,"potSmoke",x,.955,z+.13,w-.085,1.46,d-.32);
  for(let course=0;course<8;course++){
    const y=.343+course*.185;
    for(const side of [-1,1])box(model,course%3?"potRose":"potPink",x+side*(w/2-.165),y,z,.33,.172,d-.045);
  }
  const arch=(t,r,depth)=>[x+r*Math.cos(t),.80+r*Math.sin(t),front+depth];
  for(let j=0;j<13;j++){
    const a=j*Math.PI/13+.007,b=(j+1)*Math.PI/13-.007;
    // The arch spandrels meet the hood. Individual course joints remain visible.
    const edgeA=x+.925*Math.cos(a), edgeB=x+.925*Math.cos(b);
    face(model,j%4?"potRose":"potPink",[arch(a,.925,.02),arch(b,.925,.02),
      [edgeB,1.77,front+.02],[edgeA,1.77,front+.02]]);
    face(model,j%3?"potPink":"potRose",[arch(a,.655,-.007),arch(b,.655,-.007),arch(b,.925,-.007),arch(a,.925,-.007)]);
    face(model,"potRose",[arch(a,.655,-.007),arch(a,.655,.23),arch(b,.655,.23),arch(b,.655,-.007)]);
  }
  for(const sign of [-1,1])box(model,"potRose",x+sign*.789,.504,front+.114,.276,.55,.242);
  box(model,"potSmoke",x,.935,front+.255,1.38,1.42,.041);
  box(model,"potClay",x,.622,front+.159,1.19,.052,.28);
  for(const [dx,c] of [[-.36,"potClay"],[.05,"potSlip"],[.40,"potClay"]]){
    vessel(model,x+dx,.649,front+.18,"jar",.38,c,"potCream");
  }
  for(const dx of [-.41,-.24,-.08,.085,.24,.40]) {
    box(model,"potRed",x+dx,.315,front+.076,.125,.074,.156);
    box(model,"potGold",x+dx,.337,front-.005,.095,.015,.015);
  }
  for(let i=0;i<5;i++)box(model,i%3?"potRose":"potPink",x,1.765+.097*i,z+.045,w-.12-i*.22,.111,d-.15-i*.14);
  for(let j=0;j<6;j++)box(model,j%2?"potTuff":"potPumice",x,2.259+j*.23,z+.28,.65,.224,.64);
  box(model,"potCopper",x,3.679,z+.28,.81,.128,.80);
}

function workshopWalls(model,plan) {
  for(const wall of plan.blocks.filter(block=>block.kind==="pottery-wall")) {
    const {x,z,w,d,h}=wall;
    const alongX=w>d;
    const span=alongX?w:d;
    const direction=(alongX?z-.5:x-10)>0?1:-1;
    // In wall coordinates, negative depth is always the side seen in the workshop.
    const band=(mat,u,y,outside,width,height,depth)=>{
      const offset=outside*direction;
      if(alongX)box(model,mat,x+u,y,z+offset,width,height,depth);
      else box(model,mat,x+offset,y,z+u,depth,height,width);
    };
    box(model,"potMortar",x,h/2,z,w,h,d);
    for(let row=0;row<8;row++){
      const courses=Math.ceil(span/1.04);
      for(let bay=-1;bay<courses;bay++) {
        const left=Math.max(-span/2,-span/2+(bay+.48*(row%2))*span/courses);
        const right=Math.min(span/2,-span/2+(bay+1+.48*(row%2))*span/courses);
        if(right-left<.07) continue;
        const color=row===1||row===6?"potRose":(row+bay*3)%5?"potTuff":"potPumice";
        band(color,(left+right)/2,.207+row*.391,.184,right-left-.014,.379,.02);
      }
    }
    band("potPlaster",0,1.60,-.184,span,h-.015,.018);
    band("potPink",0,.322,-.199,span,.615,.020);
    for(const h of [.17,.53,.643])band("potRed",0,h,-.212,span,h===.643?.039:.025,.014);
    band("potTuff",0,.1,.203,span,.192,.071);
    band("potPink",0,h-.069,.204,span,.125,.125);
  }
  box(model,"potGrout",10,.018,.5,9.68,.032,8.69);
  for(let row=0;row<10;row++) {
    const z=-3.812+row*.869;
    for(let col=-1;col<12;col++) {
      const start=Math.max(5.19,5.19+(col+.5*(row%2))*.82);
      const end=Math.min(14.81,5.19+(col+1+.5*(row%2))*.82);
      if(end-start<.05)continue;
      face(model,(row+col*3)%5?"potFloor":"potFloorWarm",[[start+.008,.037,z+.008],[start+.008,.037,z+.861],
        [end-.008,.037,z+.861],[end-.008,.037,z+.008]]);
    }
  }
  box(model,"potPlaster",10,3.225,.5,10.47,.09,9.49);
  for(const x of [5.40,7.66,9.96,12.25,14.60])box(model,"potOakDark",x,3.089,.5,.17,.18,9.0);
  // Rolled seams on the shallow pitched roof catch the oblique evening light.
  for(const sign of [-1,1]){
    const end=10+sign*5.34;
    face(model,"potTuff",[[10,3.76,-4.36],[end,3.28,-4.36],[end,3.28,5.36],[10,3.76,5.36]]);
    for(let n=0;n<=14;n++) {
      const z=-4.32+n*.689;
      strut(model,"potPumice",[10,3.778,z],[end,3.295,z],.031);
    }
  }
  for(const z of [-4.285,5.285])face(model,"potTuff",[[4.70,3.23,z],[15.30,3.23,z],[10,3.74,z]]);
}

function portal(model,door) {
  const outward=door.z<0?-1:1;
  const {x,z,width}=door;
  const opening=width/2;
  const spring=2.16, rise=.54;
  const ring=(a,outer,depth)=>[x+(opening+outer)*Math.cos(a),spring+(rise+outer)*Math.sin(a),z+depth*outward];
  const worldSide=depth=>z+outward*depth;
  // The archivolt leaves a head-high rectangular passage through the spring line.
  for(let i=0;i<14;i++){
    const a=i*Math.PI/14,b=(i+1)*Math.PI/14;
    const left=ring(a,0,0)[0],right=ring(b,0,0)[0];
    for(const depth of [-.181,.181])face(model,"potPumice",[ring(a,0,depth),ring(b,0,depth),
      [right,3.18,worldSide(depth)],[left,3.18,worldSide(depth)]]);
    face(model,"potPink",[ring(a,0,-.181),ring(a,0,.19),ring(b,0,.19),ring(b,0,-.181)]);
    face(model,i%4?"potPink":"potRose",[ring(a+.003,0,.214),ring(a+.003,.218,.214),ring(b-.003,.218,.214),ring(b-.003,0,.214)]);
  }
  for(const side of [-1,1]) {
    for(let j=0;j<7;j++)box(model,j%3?"potPink":"potRose",x+side*(opening+.107),.16+j*.31,
      worldSide(.205),.212,.295,.080);
    box(model,"potOakDark",x+side*(opening-.020),1.07,worldSide(-.15),.056,2.14,.12);
    box(model,"potPink",x+side*(opening+.09),2.14,worldSide(.20),.38,.08,.14);
  }
}

function glazedWindow(model,x,z,normalX,normalZ,width) {
  const horizontal=Boolean(normalZ);
  const local=(u,y,offset)=>[x+(horizontal?u:normalX*offset),y,z+(horizontal?normalZ*offset:u)];
  const board=(mat,u,y,offset,w,h,d)=>box(model,mat,...local(u,y,offset),horizontal?w:d,h,horizontal?d:w);
  board("potPink",0,1.71,.012,width+.24,1.52,.072);
  board("potOakDark",0,1.71,.062,width+.09,1.41,.036);
  board("potGlass",0,1.71,.088,width-.03,1.28,.018);
  board("potOak",0,1.83,.102,width,.073,.018);
  for(const u of [-.255,.255])board("potOak",u*width,1.71,.102,.044,1.35,.020);
  board("potPink",0,1.004,.083,width+.31,.103,.17);
  board("potRose",0,2.45,.06,width+.34,.111,.124);
}

// The tile panel reads ԿԱՎ ("clay"). It is made of the same inset slip as the border.
function claySign(model) {
  const x=10.60,y=2.20,z=-4.24;
  box(model,"potOakDark",x,y,z,2.04,.93,.085);
  box(model,"potGold",x,y,z-.052,1.95,.84,.035);
  box(model,"potInk",x,y,z-.077,1.89,.78,.029);
  const letters=[
    ".11111........111111...11111.........11111..","..11............11......11............11....",
    "..11....11111...11......11....11111...11....","..11....1111....11......11....1111....11....",
    "..11.....11.....11......11.....11.....11....","..11.....11.....11......11.....11.....11....",
    "..11.....11.....11......11.....11.....11....","...11....11.....11......11......11....11....",
    "....1111111.....11......11.......1111111....",".........11.....11......11............11....",
    ".........11.....11......1111..........11....",".........11......11....11..11.........11....",
    "........11111.....111111...11.........1111..",".........................................11.",
    "..........................................11"
  ];
  const cell=.031;
  for(const [row,line] of letters.entries())for(const run of line.matchAll(/1+/g)){
    const start=x-cell*22+run.index*cell,end=start+run[0].length*cell;
    const top=y+(.5*letters.length-row)*cell;
    face(model,"potCream",[[start,top,z-.094],[end,top,z-.094],[end,top-cell,z-.094],[start,top-cell,z-.094]]);
  }
  for(const dx of [-.831,.831])for(const dy of [-.288,.288]){
    const a=x+dx,b=y+dy,depth=z-.095;
    face(model,"potRed",[[a-.051,b,depth],[a,b+.063,depth],[a+.051,b,depth],[a,b-.063,depth]]);
  }
}

// Throwing ribs, loop tools and fired test samples hang on the wall beside the wheel.
function toolBoard(model) {
  const x=5.255, z=1.07, width=1.94;
  box(model,"potOakDark",x,1.83,z,.074,1.08,width);
  for(let i=0;i<9;i++){
    const u=-width/2+width*(i+.5)/9;
    box(model,i%4?"potOak":"potOakDark",x+.048,1.83,z+u,.033,.995,width/9-.012);
  }
  for(const y of [1.34,2.32])box(model,"potOakLight",x+.085,y,z,.065,.055,width);
  const front=x+.115;
  const shape=(mat,offset,coords)=>face(model,mat,coords.map(([u,v])=>[front+.012,v,z+offset+u]));
  for(const [i,offset] of [-.66,-.35,-.04].entries()){
    const peg=[front,2.19,z+offset];
    box(model,"potGold",...peg,.125,.045,.045);
    const rib=i===0?[[-.03,2.16],[-.128,2.10],[-.125,1.875],[-.045,1.776],[.114,1.864],[.080,2.078]]:
      i===1?[[-.029,2.16],[-.087,2.04],[-.102,1.805],[-.041,1.687],[.064,1.789],[.087,2.03]]:
      [[-.030,2.16],[-.092,2.06],[-.086,1.842],[.108,1.78],[.094,2.047]];
    shape(i===1?"potSlip":"potOakLight",offset,rib);
  }
  for(const [i,offset] of [.28,.54,.77].entries()){
    box(model,"potCopper",front,2.196,z+offset,.135,.040,.046);
    strut(model,"potInk",[front+.009,2.17,z+offset],[front+.009,1.92,z+offset],.037);
    const loop=[[0,1.90],[-.058,1.854],[-.068,1.774],[0,1.726-i*.026],[.071,1.774],[.058,1.854],[0,1.90]];
    for(let j=1;j<loop.length;j++){
      const point=([u,y])=>[front+.014,y,z+offset+u];
      strut(model,"potCream",point(loop[j-1]),point(loop[j]),.016);
    }
    box(model,"potCopper",front+.013,1.925,z+offset,.049,.066,.052);
  }
  // Glaze chips have an exposed clay foot so the maker can compare kiln results.
  for(const [i,mat] of ["potLagoon","potInk","potBlue","potCream","potRed","potGold"].entries()){
    const dz=-.72+i*.287;
    box(model,"potSlip",front+.008,1.513,z+dz,.039,.160,.164);
    box(model,mat,front+.033,1.535,z+dz,.015,.107,.157);
  }
}

function studioLamp(model,x,z) {
  strut(model,"potIron",[x,3.18,z],[x,2.77,z],.030);
  revolve(model,x,2.63,z,[[.275,0],[.278,.052,"potLagoon"],[.102,.165,"potBlue"],
    [.068,.179,"potCopper"]],14);
  revolve(model,x,2.615,z,[[.222,0],[.238,.017,"potLamp"]],14);
  box(model,"potLamp",x,2.607,z,.117,.046,.117);
}

export function makePotteryWorkshop(plan) {
  const model=mesh("gyumri-pottery-workshop");
  const find=id=>plan.blocks.find(block=>block.id===id);
  workshopWalls(model,plan);
  for(const door of plan.doors.filter(d=>d.id.startsWith("pottery-")))portal(model,door);
  glazedWindow(model,13.15,-4.202,0,-1,1.86);
  glazedWindow(model,13.15,-3.802,0,1,1.86);
  glazedWindow(model,4.799,-1.47,-1,0,2.18);
  glazedWindow(model,5.194,-1.47,1,0,2.18);
  glazedWindow(model,8.68,5.202,0,1,1.78);
  glazedWindow(model,8.68,4.802,0,-1,1.78);
  claySign(model);toolBoard(model);
  potteryShelf(model,find("pottery-glaze-shelf"));
  throwingWheel(model,find("pottery-wheel"));
  firingOven(model,find("pottery-kiln"));
  studioLamp(model,7.48,1.18);studioLamp(model,12.32,-.10);
  return model;
}
