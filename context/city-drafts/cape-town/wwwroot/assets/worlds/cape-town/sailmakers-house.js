import {box, face, mesh, strut} from "../../depot/geometry.js";

const lower = 3.2, upper = 5.65, eaves = 8.4;
const oak = "capeArt-oak", lime = "capeArt-lime", iron = "capeArt-dustyIron";
const cloth = "capeArt-ticketIvory", shutter = "capeArt-launchBlue";

function shell(m, blocks) {
  for (const id of ["south", "north", "east", "door-south", "window-sill"]) {
    const b = blocks[id];
    box(m,"mint",b.x,b.h/2,b.z,b.w,b.h,b.d);
  }
  // The west face is built around a through doorway and an unglazed window.
  box(m,"mint",18.12,lower/2,17,.24,lower,1.75);
  box(m,"mint",18.12,(5.55+eaves)/2,17,.24,eaves-5.55,1.75);
  const sill=blocks["window-sill"].h, head=8.04;
  for (const [z0,z1] of [[17.875,18.01],[19.56,19.9]]) {
    box(m,"mint",18.12,(sill+head)/2,(z0+z1)/2,.24,head-sill,z1-z0);
  }
  box(m,"mint",18.12,(head+eaves)/2,18.8875,.24,eaves-head,2.025);
  box(m,lime,18.10,sill,18.785,.40,.12,1.68);
  box(m,lime,18.10,head,18.785,.37,.11,1.68);
  for(const z of [18.00,19.57])box(m,oak,18.12,(head+sill)/2,z,.25,head-sill,.065);
  // Open shutters project from their hinges, giving a recognisable side profile.
  for(const [hinge,side] of [[18.01,-1],[19.56,1]]) {
    const tail=hinge+side*.34;
    const leaf=[[17.975,sill+.07,hinge],[17.66,sill+.07,tail],
      [17.66,head-.06,tail],[17.975,head-.06,hinge]];
    face(m,shutter,leaf);face(m,shutter,leaf.slice().reverse());
    for(let y=sill+.15;y<head-.08;y+=.135)
      strut(m,"capeArt-netGreen",[17.955,y,hinge],[17.64,y,tail],.032);
    strut(m,shutter,[17.66,sill+.05,tail],[17.66,head-.04,tail],.064);
  }
  for (const z of [16.105,17.895])box(m,lime,18.04,4.39,z,.34,2.38,.13);
  box(m,lime,18.02,5.56,17,.37,.16,1.97);
  // Roof boards and exposed rafters stay above both walkable rooms.
  box(m,oak,21,8.39,17,6.18,.13,5.94);
  box(m,"zinc",21,8.52,17,6.4,.13,6.12);
  for(let x=18.16;x<24;x+=.70)box(m,"capeArt-roofEdge",x,8.61,17,.05,.065,6.12);
  for(const z of [14.65,16.08,17.48,19.16])box(m,oak,21,8.23,z,5.77,.19,.12);
  for(const faceX of [17.94,24.03])box(m,lime,faceX,8.23,17,.16,.21,5.94);
}

function floorsAndStairs(m, surfaces, blocks) {
  for (const s of surfaces) {
    if(s.id==="sailmaker-stairs")continue;
    const bridge=s.id==="sailmaker-bridge",loft=s.id==="sailmaker-loft";
    const thickness=bridge ? .21 : .14;
    box(m,loft?oak:"capeArt-warmPaver",s.x,s.startY-thickness/2,s.z,s.width,thickness,s.depth);
    const pitch=loft ? .24 : .52;
    for(let z=s.z-s.depth/2+pitch;z<s.z+s.depth/2-.02;z+=pitch)
      box(m,loft?"timber":"mortar",s.x,s.startY+.003,z,s.width,.006,.014);
  }
  const stairs=surfaces.find(s=>s.id==="sailmaker-stairs");
  const start=stairs.z-stairs.depth/2, count=14, run=stairs.depth/count;
  const rise=(stairs.endY-stairs.startY)/count;
  for(let i=0;i<count;i++){
    const z=start+(i+.5)*run;
    const height=stairs.startY+(i+.5)*rise;
    box(m,"timber",stairs.x,height-.064,z,stairs.width,.128,run+.016);
    box(m,oak,stairs.x,height-rise/2,z-run/2+.014,stairs.width,rise,.04);
  }
  const edge=blocks["stair-rail"];
  for(const x of [edge.x,23.77]) {
    strut(m,oak,[x,lower-.06,start],[x,upper-.06,start+stairs.depth],.12,.20);
    strut(m,oak,[x,lower+.80,start],[x,upper+.80,start+stairs.depth],.086);
    for(let i=0;i<=count;i+=2){
      box(m,iron,x,lower+i*rise+.36,start+i*run,.048,.83,.048);
    }
  }
  const beam=blocks["loft-edge"];
  box(m,"capeArt-whitewash",beam.x,(lower+upper)/2,beam.z,beam.w,upper-lower,.14);
  box(m,oak,beam.x,upper+.77,beam.z,beam.w,.09,.10);
  for(let x=18.18;x<22.25;x+=.51)box(m,iron,x,upper+.37,beam.z,.047,.76,.047);
}

function yard(m,b) {
  const south=b["yard-pole-s"],north=b["yard-pole-n"];
  for(const pole of [south,north]){
    box(m,"capeArt-quayStone",pole.x,lower+.10,pole.z,.29,.20,.29);
    box(m,oak,pole.x,(lower+pole.h)/2,pole.z,pole.w,pole.h-lower,pole.d);
  }
  strut(m,oak,[south.x,5.56,south.z-.12],[north.x,5.56,north.z+.12],.09);
  const folds=[[18.71,15.9,4.48],[19.02,15.84,4.24],[19.31,15.96,4.33],[19.62,15.85,4.67],[19.94,15.91,5.19]];
  for(let i=1;i<folds.length;i++){
    const [za,xa,ya]=folds[i-1],[zb,xb,yb]=folds[i];
    const panel=[[15.9,5.53,za],[15.9,5.53,zb],[xb,yb,zb],[xa,ya,za]];
    const mat=i%2===0?"capeArt-lime":cloth;
    face(m,mat,panel);face(m,mat,panel.slice().reverse());
  }
}

export function buildSailmakersHouse(layout) {
  const m=mesh("slope-house-mint");
  const blocks=Object.fromEntries(layout.blocks.filter(b=>b.id.startsWith("sailmaker-"))
    .map(b=>[b.id.slice("sailmaker-".length),b]));
  shell(m,blocks);
  floorsAndStairs(m,layout.walkSurfaces.filter(s=>s.id?.startsWith("sailmaker-")),blocks);
  yard(m,blocks);
  return m;
}
