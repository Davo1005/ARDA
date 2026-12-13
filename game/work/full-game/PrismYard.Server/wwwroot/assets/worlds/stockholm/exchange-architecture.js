import {box, face, mesh, strut} from "../../depot/geometry.js";

export const exchangeMaterials = {
  dressedStone: {color:"#c6bba8",surface:{kind:"limestone",metres:1.6,strength:.24}},
  stoneEnd: {color:"#9d978c",surface:{kind:"limestone",metres:1.45,strength:.28}},
  tarredPine: {color:"#4f4d43",surface:{kind:"limestone",cell:2,metres:1.2,strength:.55}},
  washTile: {color:"#6c9184",surface:{kind:"wet-tile",metres:.8,strength:.4}},
  tileLip: {color:"#a9bfac",surface:{kind:"wet-tile",metres:.75,strength:.35}},
  olderCopper: {color:"#4f7469",surface:{kind:"brushed-metal",metres:1,strength:.31}},
  leadGlass: {color:"#adc6b9",surface:{kind:"glass",metres:.78,strength:.27}},
  enamel: {color:"#345756",surface:{kind:"brushed-metal",metres:.8,strength:.3}},
  slateFlag: {color:"#848383",surface:{kind:"limestone",metres:1.3,strength:.29}},
  litFlag: {color:"#d7cbb3",surface:{kind:"limestone",metres:1.6,strength:.24}},
  litPine: {color:"#cba26d",surface:{kind:"limestone",cell:2,metres:1.9,strength:.72}}
};

function floorFlag(model,material,x0,x1,z0,z1,y) {
  face(model,material,[[x0,y,z0],[x0,y,z1],[x1,y,z1],[x1,y,z0]]);
}

// Both frontages use the dimensions of the actual doors. Their stone and open
// shutter blades stand outside the clear span. Depth increases toward the street.
function jambs(model,door) {
  const quay=door.id==="quay-door";
  const point=(u,y,depth)=>quay ? [door.x+depth,y,door.z+u] : [door.x+u,y,door.z+depth];
  const block=(mat,u,y,d,width,height,depth)=>box(model,mat,...point(u,y,d),
    quay?depth:width,height,quay?width:depth);
  const half=door.width/2;
  for (const side of [-1,1]) {
    const u=side*(half+.21);
    for (let row=0;row<7;row++) {
      block(row%3===1?"stoneEnd":"dressedStone",u,.235+row*.435,.20,.42,.414,row%2?.50:.57);
    }
    block("granite",u,.16,.17,.47,.32,.62);
    block("tarredPine",side*(half+.055),1.58,-.17,.09,3.15,.32);
    block("dressedStone",u,3.05,.19,.55,.17,.60);
    if (!quay) {
      // An open folding shutter against the inside wall, clear of the doorway.
      block("enamel",side*(half+.73),1.57,-.266,.94,2.67,.086);
      for(const dy of [.53,1.68,2.64]) block("copper",side*(half+.73),dy,-.325,.94,.065,.055);
      for(const off of [-.29,.0,.29]) block("tarredPine",side*(half+.73)+off,1.57,-.32,.025,2.62,.035);
    }
  }
  // A glazed transom sits on its own sill above the historic 3.15 m opening.
  const sill=door.height+.03, rise=quay?.90:.72;
  const arch=(a,outer,depth)=>point((half+outer)*Math.cos(a),sill+(rise+outer)*Math.sin(a),depth);
  for(let i=0;i<13;i++) {
    const a=i*Math.PI/13,b=(i+1)*Math.PI/13;
    for (const side of [-1,1]) {
      const depth=side*.32, stone=side*.40;
      const rimA=arch(a,.17,depth), rimB=arch(b,.17,depth);
      face(model,"brick",[rimA,rimB,[rimB[0],4.55,rimB[2]],[rimA[0],4.55,rimA[2]]]);
      face(model,i%4===1?"stoneEnd":"dressedStone",[arch(a,0,stone),arch(b,0,stone),arch(b,.17,stone),arch(a,.17,stone)]);
    }
    face(model,"stoneEnd",[arch(a,0,-.40),arch(b,0,-.40),arch(b,0,.40),arch(a,0,.40)]);
    face(model,"leadGlass",[point(0,sill,0),arch(a,0,0),arch(b,0,0)]);
    if (i%2===1) strut(model,"tarredPine",point(0,sill,0),arch(a,0,0),.066);
  }
  block("tarredPine",0,sill+.035,.27,door.width+.12,.12,.36);
  block("dressedStone",0,door.height+.045,-.20,door.width+.29,.09,.19);
}

function dockCanopy(model) {
  // Cantilevered timber roof with a raised zinc seam on each pan.
  const back=-15.74, edge=-14.12, north=-2.80, south=-11.20;
  const panel=(z0,z1,y0,y1)=>[[back,y0,z0],[back,y0,z1],[edge,y1,z1],[edge,y1,z0]];
  face(model,"olderCopper",panel(south,north,4.46,3.82));
  box(model,"tarredPine",edge,3.74,-7,.18,.22,north-south);
  for(let z=south;z<=north+.01;z+=1.05) strut(model,"copper",[back,4.49,z],[edge,3.85,z],.039,.055);
  for(const z of [-10.72,-9.33,-4.67,-3.28]) {
    strut(model,"tarredPine",[back,3.00,z],[edge,3.72,z],.135);
    strut(model,"honey",[back,4.36,z],[edge,3.73,z],.145);
    box(model,"iron",back,3.2,z,.12,.45,.23);
  }
  for(const z of [-9.84,-4.16]) {
    strut(model,"iron",[-14.81,4.01,z],[-14.81,3.29,z],.035);
    box(model,"brass",-14.81,3.22,z,.29,.14,.29);
    box(model,"linen",-14.81,3.12,z,.22,.13,.22);
  }
}

function ridgeLantern(model) {
  const ridge=-21.25, south=-14.30, north=.30, eaves=4.55, shoulder=5.89, half=.99;
  // The main pitches END at the glazing. Looking up from inside reveals the clerestory.
  for(const side of [-1,1]) {
    const low=ridge+side*5.56, high=ridge+side*half;
    face(model,"olderCopper",[[low,eaves,south],[low,eaves,north],[high,shoulder,north],[high,shoulder,south]]);
    for(let z=south;z<north;z+=1.65) strut(model,"moss",[low,eaves+.025,z],[high,shoulder+.025,z],.043);
    face(model,"leadGlass",[[high,shoulder,south],[high,shoulder,north],[high,6.65,north],[high,6.65,south]]);
    for(let z=south;z<=north;z+=1.46) box(model,"tarredPine",high,6.27,z,.12,.86,.092);
    box(model,"tarredPine",high,shoulder,(north+south)/2,.16,.14,north-south);
    face(model,"moss",[[high+side*.14,6.65,south],[high+side*.14,6.65,north],[ridge,7.14,north],[ridge,7.14,south]]);
  }
  for(const z of [south,north]) {
    face(model,"brick",[[ridge-5.56,eaves,z],[ridge+5.56,eaves,z],[ridge+half,shoulder,z],[ridge-half,shoulder,z]]);
    face(model,"leadGlass",[[ridge-half,shoulder,z],[ridge+half,shoulder,z],[ridge+half,6.65,z],[ridge,7.14,z],[ridge-half,6.65,z]]);
    box(model,"tarredPine",ridge,6.25,z,.09,.8,.13);
  }
}

function windowLight(model,zmin,zmax,west,east,mat) {
  // Project the west clerestory onto the floor along the city's sun direction.
  // Clip each pane separately so mullions and the seams between flags stay dark.
  const dx=.52/.77, dz=.36/.77, wall=-22.24;
  const left=Math.max(west,wall+5.96*dx), right=Math.min(east,wall+6.57*dx);
  if (right<=left) return;
  const project=(z,x)=>z+(x-wall)*dz/dx;
  for(let z=-14.30;z<.29;z+=1.46) {
    const limit=Math.min(z+1.46,.30);
    const leftLow=Math.max(zmin,project(z+.06,left)),leftHigh=Math.min(zmax,project(limit-.06,left));
    const rightLow=Math.max(zmin,project(z+.06,right)),rightHigh=Math.min(zmax,project(limit-.06,right));
    if (leftLow<leftHigh && rightLow<rightHigh) {
      face(model,mat,[[left,.030,leftLow],[left,.030,leftHigh],[right,.030,rightHigh],[right,.030,rightLow]]);
    }
  }
}

function washRoom(model,blocks) {
  // Glazed skirting wraps around individual wall segments and stops cleanly at each exit.
  for(const b of blocks.filter(b=>b.kind==="hall")) {
    const axisX=b.w>b.d, span=axisX?b.w:b.d;
    const side=axisX ? (b.z< -7?1:-1) : (b.x< -21?1:-1);
    const p=axisX ? b.z+side*(b.d/2+.045) : b.x+side*(b.w/2+.045);
    for(let i=0,count=Math.ceil(span/.62);i<count;i++) {
      const pitch=span/count, along=(i+.5)*pitch-span/2;
      const pos=(u,y)=>axisX?[b.x+along+u,y,p]:[p,y,b.z+along+u], half=(pitch-.012)/2;
      for (let course=0;course<2;course++) {
        const y=.643+course*.285;
        const quad=[pos(-half,y),pos(half,y),pos(half,y+.274),pos(-half,y+.274)];
        face(model,(i+course)%6===0?"tileLip":"washTile",(axisX?side:-side)>0?quad:quad.reverse());
      }
    }
    box(model,"tileLip",axisX?b.x:p,1.245,axisX?p:b.z,axisX?span:.08,.075,axisX?.08:span);
  }
  // Stone wheel strips pass through the east loading bay. The wet-work floor turns
  // at the counter while a second, dry apron leads through the striped street door.
  for(let col=0;col<10;col++) for(let row=0;row<4;row++) {
    const x=-25.9+col*1.35, z=-8.55+row*.81;
    floorFlag(model,row===0?"stoneEnd":"dressedStone",x,x+1.33,z,z+.791,.026);
    windowLight(model,z,z+.791,x,x+1.33,"litFlag");
  }
  windowLight(model,-13.75,-8.56,-26.26,-16.24,"litPine");
  windowLight(model,-5.31,-.24,-26.26,-16.24,"litPine");
  for(let row=0;row<11;row++) for(let col=0;col<3;col++) {
    const x=-22.18+col*.94, z=-5.31+row*.88;
    floorFlag(model,col===0?"stoneEnd":"dressedStone",x,x+.92,z,z+.86,.026);
  }
  for(let i=0;i<16;i++){
    const x=-24.8+i*.77;
    floorFlag(model,"iron",x,x+.73,-8.73,-8.58,.030);
    for(let slot=0;slot<4;slot++)floorFlag(model,"slateFlag",x+.08+slot*.16,x+.12+slot*.16,-8.72,-8.59,.033);
  }
}

function auctionScale(model,counter) {
  const x=counter.x, z=counter.z+.47;
  box(model,"tarredPine",x,1.16,z,.63,.15,.79);
  box(model,"enamel",x-.08,1.37,z,.31,.36,.34);
  // A hooded brass-rimmed dial faces the unloading door across the room.
  const ring=(i,r,depth)=>[x+depth,1.78+r*Math.sin(i*Math.PI/12),z+r*Math.cos(i*Math.PI/12)];
  for(let i=0;i<24;i++) {
    face(model,"enamel",[ring(i,.35,.09),ring(i+1,.35,.09),ring(i+1,.35,-.16),ring(i,.35,-.16)]);
    face(model,"brass",[ring(i,.35,.09),ring(i+1,.35,.09),ring(i+1,.30,.112),ring(i,.30,.112)]);
    face(model,"linen",[[x+.107,1.78,z],ring(i,.30,.107),ring(i+1,.30,.107)]);
    if (i%2===0) strut(model,"iron",ring(i,.25,.118),ring(i,.287,.118),.014);
  }
  strut(model,"berry",[x+.137,1.78,z],ring(8,.25,.137),.023);
  box(model,"iron",x-.22,1.87,z,.105,1.30,.095);
  strut(model,"iron",[x-.22,2.48,z],[x-.22,2.48,z-.77],.08);
  const pan=(i,r,y)=>[x-.22+r*Math.cos(i*Math.PI/8),y,z-.69+r*Math.sin(i*Math.PI/8)];
  for(let i=0;i<16;i++) {
    face(model,"copper",[pan(i,.29,1.86),pan(i+1,.29,1.86),pan(i+1,.13,1.78),pan(i,.13,1.78)]);
  }
  for(const i of [0,5,11]) strut(model,"brass",[x-.22,2.45,z-.69],pan(i,.29,1.86),.019);
}

function fishTray(model,counter) {
  const x=counter.x+.04, z=counter.z-.98;
  box(model,"stoneEnd",x,1.11,z,.96,.08,1.36);
  for(const side of [-1,1]) {
    box(model,"honey",x+side*.47,1.185,z,.06,.14,1.40);
    box(model,"honey",x,1.185,z+side*.68,.96,.14,.06);
  }
  for(let i=0;i<4;i++){
    const p=z-.45+i*.28, q=x-.04+(i%2)*.07, y=1.20;
    const tail=[q-.22,y,p], back=[q+.10,y,p-.080], belly=[q+.11,y,p+.097];
    const nose=[q+.35,y+.025,p+.01], ridge=[q+.07,y+.087,p];
    face(model,"glass",[nose,back,ridge]);face(model,"glint",[ridge,belly,nose]);
    face(model,"glass",[back,tail,ridge]);face(model,"glint",[ridge,tail,belly]);
    face(model,"copper",[tail,[q-.34,y,p-.09],[q-.33,y+.025,p+.07]]);
  }
}

function chandleryFront(model,b) {
  const front=b.z-b.d/2, x=b.x;
  box(model,"enamel",x,1.48,front-.056,b.w-.58,2.92,.115);
  for(const sign of [-1,1]){
    const bay=x+sign*2.53, plane=front-.134;
    box(model,"tarredPine",bay,1.48,plane,2.91,2.15,.13);
    box(model,"leadGlass",bay,1.54,plane-.076,2.54,1.85,.045);
    // A shadowed bottom pane holds the wound hawsers behind the glazing bars.
    box(model,"enamel",bay,1.13,plane-.103,2.51,.89,.014);
    for (const off of [-.74,.45]) {
      const spool=bay+off;
      const coil=(a,r)=>[spool+r*Math.cos(a),1.16+r*.76*Math.sin(a),plane-.119];
      for(let i=0;i<12;i++) {
        const a=i*Math.PI/6,b=(i+1)*Math.PI/6;
        face(model,"honey",[coil(a,.32),coil(b,.32),coil(b,.19),coil(a,.19)]);
      }
    }
    for(const off of [-.48,.48]) box(model,"enamel",bay+off,1.54,plane-.109,.068,1.85,.052);
    box(model,"enamel",bay,1.99,plane-.108,2.54,.071,.048);
    box(model,"stoneEnd",bay,.50,plane-.06,2.86,.14,.27);
  }
  box(model,"tarredPine",x,1.31,front-.167,1.35,2.6,.07);
  for(const y of [.69,1.67])box(model,"enamel",x,y,front-.218,1.10,.76,.065);
  box(model,"brass",x+.46,1.12,front-.267,.06,.21,.055);
  box(model,"honey",x,2.99,front-.17,b.w-.44,.15,.30);
  box(model,"olderCopper",x,3.14,front-.25,b.w-.19,.15,.52);
  // A rope spool above the doorway identifies this side of the district from inside the exchange.
  box(model,"tarredPine",x,3.59,front-.15,1.52,.9,.18);
  for(const off of [-.43,.43])box(model,"brass",x+off,3.59,front-.269,.09,.55,.056);
  for(let i=0;i<5;i++)strut(model,"linen",[x-.39+i*.15,3.37,front-.29],[x-.25+i*.15,3.81,front-.29],.063);
}

function gableEnd(model,b,steps) {
  const front=b.z-b.d/2-.14, rise=1.96, half=b.w/2;
  // Painted stepped parapet caps follow the pitch on the street-facing end only.
  for(let i=0;i<steps;i++) {
    const w=b.w*(1-i/steps);
    const h=rise/steps, y=b.h+i*h;
    box(model,"rose",b.x,y+h/2,front,w,h,.24);
    const ledge=half/steps;
    for(const side of [-1,1]) {
      box(model,"dressedStone",b.x+side*(w/2-ledge/2),y+h,front,ledge+.08,.095,.36);
    }
  }
  const capY=b.h+rise+.08;
  box(model,"dressedStone",b.x,capY,front,b.w/steps+.13,.14,.40);
  box(model,"tarredPine",b.x,b.h+.55,front-.15,1.06,.95,.09);
  for(const off of [-.26,0,.26]) box(model,"copper",b.x+off,b.h+.55,front-.21,.052,.95,.05);
}

function clockMasonry(model,tower) {
  const {x,z,w,d}=tower, front=z-d/2;
  box(model,"granite",x,.34,z,w+.18,.68,d+.18);
  for(const side of [-1,1]) {
    for(let row=0;row<8;row++) {
      const width=row%2?.37:.53;
      box(model,"dressedStone",x+side*(w/2-width/2+.05),.95+row*.79,front+.06,width,.36,.24);
    }
  }
  box(model,"olderCopper",x,5.52,z,w+.26,.13,d+.26);
  box(model,"tarredPine",x,7.76,z,w+.40,.10,d+.40);
  for(let i=0;i<12;i++) {
    const a=i*Math.PI/6, tick=r=>[x+r*Math.cos(a),6.78+r*Math.sin(a),front-.084];
    strut(model,"iron",tick(.62),tick(i%3===0?.745:.70),i%3===0?.047:.024);
  }
  // Recessed shutters at quay level, framed by a hipped copper hood.
  for(const side of [-1,1]) box(model,"enamel",x+side*.42,1.52,front-.06,.82,2.22,.095);
  for(const y of [.56,1.18,2.44])box(model,"tarredPine",x,y,front-.13,1.68,.08,.08);
  face(model,"olderCopper",[[x-1.27,2.78,front-.48],[x+1.27,2.78,front-.48],[x+.95,3.08,front],[x-.95,3.08,front]]);
}

function outerQuays(model) {
  // Beyond the playable boundary the banks turn out into the harbour. The side
  // street sees backs of warehouses across the channel rather than an empty horizon.
  for(const sign of [-1,1]) {
    const bank=sign*4.5, outside=sign*70, edge=sign*35;
    for(const [near,far] of [[-58,-34],[34,61]]) {
      floorFlag(model,"setts",Math.min(bank,outside),Math.max(bank,outside),near,far,-.018);
    }
    floorFlag(model,"setts",Math.min(edge,outside),Math.max(edge,outside),-34,34,-.018);
    for(const [x,z,w,d,h,mat] of [
      [sign*36,45,7.4,7.2,8.7,"ochre"],[sign*44,46,7.6,7.4,7.15,"rose"],
      [sign*53,44,8.1,9.1,9.2,"butter"],[sign*42,28,6.1,7.1,6.4,"butter"],
      [sign*42,12,6.9,8.7,7.5,"ochre"],[sign*39,-6,6.8,8.5,8.6,"rose"],
      [sign*39,-24,7.2,7.7,6.8,"ochre"]]) {
      box(model,mat,x,h/2,z,w,h,d);
      const n=z-d/2-.06,f=z+d/2+.06,l=x-w/2-.18,r=x+w/2+.18,rise=2.05;
      for(const end of [n,f])face(model,mat,[[l,h,end],[x,h+rise,end],[r,h,end]]);
      face(model,"roof",[[l,h,n],[l,h,f],[x,h+rise,f],[x,h+rise,n]]);
      face(model,"roof",[[r,h,n],[r,h,f],[x,h+rise,f],[x,h+rise,n]]);
      box(model,"brick",x-.24*w,h+1.75,z+.22*d,.49,1.67,.56);
      for(const px of [x-w*.28,x,x+w*.28])for(let y=1.65;y<h-.6;y+=2.23) {
        face(model,"glass",[[px-.35,y-.63,n],[px+.35,y-.63,n],[px+.35,y+.63,n],[px-.35,y+.63,n]]);
      }
    }
  }
}

export function marketArchitecture(layout) {
  const model=mesh("stockholm-exchange-and-chandlery");
  for(const door of layout.doors) jambs(model,door);
  dockCanopy(model);
  ridgeLantern(model);
  washRoom(model,layout.blocks);
  const counter=layout.blocks.find(b=>b.kind==="counter");
  auctionScale(model,counter);
  fishTray(model,counter);
  const northHouse=layout.blocks.find(b=>b.id==="north-west");
  chandleryFront(model,northHouse);
  gableEnd(model,northHouse,5);
  clockMasonry(model,layout.blocks.find(b=>b.kind==="tower"));
  outerQuays(model);
  return model;
}
