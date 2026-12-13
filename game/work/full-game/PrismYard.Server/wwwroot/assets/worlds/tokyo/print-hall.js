import {box, face, mesh, strut} from "../../depot/geometry.js";

// The drying room admits side light through a high bank of paper screens.
// Both street doors stay full width underneath the projecting timber frames.
export const printHallMaterials = {
  printLime: {color:"#ccb58c",surface:{kind:"limestone",cell:0,metres:1.8,strength:.49,roughness:.89,specular:.08}},
  printShade: {color:"#767a6d",surface:{kind:"limestone",cell:0,metres:1.8,strength:.39,roughness:.90,specular:.07}},
  printPaper: {color:"#efd7a2",surface:{kind:"limestone",cell:3,metres:.62,strength:.16,roughness:.88,specular:.06}},
  printSun: {color:"#bca678",surface:{kind:"limestone",cell:0,metres:1.32,strength:.51,roughness:.81,specular:.11}}
};

// A short penumbra below each eave follows its sloping edge. Keep the same
// mineral surface on each strip so the grain continues through the shadow.
const eaveTones=["#cbbd9f","#c1b39a","#b3a890","#a39d89","#959582","#8a8c7d","#7e8276"];
for(const [index,color] of eaveTones.entries()){
  printHallMaterials["printEave"+index]={...printHallMaterials.printLime,color};
}

// The same sill stones extend from daylight under the canopy into the room.
// Each strip uses the same grain scale on both sides of the cast shadow.
const sillTones = ["#c4b69d", "#b8ad96", "#a59e8c", "#938f80", "#817f74"];
for (const [index, color] of sillTones.entries()) {
  printHallMaterials["printSill" + index] = {
    color, surface: {kind:"limestone", cell:1, metres:1.38, strength:.38, roughness:.84, specular:.12}
  };
}

function sillPaving(model, x, z, side) {
  // Local distance increases toward the room. A diagonal shadow cuts across
  // the five flags; narrow open joints keep their individual edges visible.
  for (let row = -2; row <= 2; row++) {
    const nearZ = row * .61 - .29, farZ = row * .61 + .29;
    const shadowAt = zz => -.66 + .20 * zz;
    const bands = [-.17, -.075, .045, .15];
    for (let i = 0; i < sillTones.length; i++) {
      const start = zz => i === 0 ? -1.25 : shadowAt(zz) + bands[i-1];
      const end = zz => i === bands.length ? .43 : shadowAt(zz) + bands[i];
      const top = (d, zz) => [x - side*d, .066, z+zz];
      const corners = [top(start(nearZ),nearZ),top(end(nearZ),nearZ),
        top(end(farZ),farZ),top(start(farZ),farZ)];
      face(model, "printSill"+i, side === 1 ? corners : corners.reverse());
    }
  }
}

function plasterReturns(model,shop,side) {
  const wallX=side===1?shop.x1:shop.x0, x=wallX+side*.128;
  const midZ=(shop.z0+shop.z1)/2;
  for(const [a,b] of [[shop.z0,midZ-1.40],[midZ+1.40,shop.z1]]){
    const lowAt=z=>2.16+.115*(z-shop.z0);
    const edges=[0,.07,.15,.26,.41,.64];
    for(let i=0;i<eaveTones.length;i++){
      const lower=z=>i===0?.71:lowAt(z)+edges[i-1];
      const upper=z=>i===eaveTones.length-1?shop.height:lowAt(z)+edges[i];
      const band=[[x,lower(a),a],[x,upper(a),a],[x,upper(b),b],[x,lower(b),b]];
      face(model,"printEave"+i,side===1?band:band.reverse());
    }
    const postZ=a===shop.z0?a+.37:b-.37;
    box(model,"cedarDark",x,2.21,postZ,.11,3.63,.13);
    box(model,"bearingPlate",x+side*.062,.88,postZ,.027,.25,.17);
  }
}

function southScreens(model, shop) {
  const {x0,x1,z0,height}=shop;
  const centre=(x0+x1)/2, width=x1-x0;
  const sill=1.95, head=3.45, edge=.59;
  box(model,"printLime",centre,sill/2,z0,width,sill,.24);
  box(model,"wood",centre,.35,z0,width+.025,.70,.265);
  box(model,"printShade",centre,(height+head)/2,z0,width,height-head,.24);
  for(const x of [x0+edge/2,x1-edge/2]) box(model,"printLime",x,(sill+head)/2,z0,edge,head-sill,.24);
  box(model,"cedarEnd",centre,sill+.025,z0,width-.5,.10,.49);
  box(model,"cedarDark",centre,head-.03,z0,width-.5,.13,.38);

  const pitch=(width-2*edge)/6;
  for(let bay=0;bay<6;bay++){
    const x=x0+edge+pitch*(bay+.5);
    // The screen and sash sit behind the outer nose of the sill. The interior
    // has the same jambs and the same divisions as the street elevation.
    box(model,"printPaper",x,(sill+head)/2,z0+.045,pitch-.06,head-sill-.12,.034);
    box(model,"cedarDark",x-pitch/2,(sill+head)/2,z0,.072,head-sill,.27);
    box(model,"cedarEnd",x,(sill+head)/2,z0+.045,.035,head-sill-.1,.080);
    for(const y of [2.40,2.92]) box(model,"cedarEnd",x,y,z0+.045,pitch-.06,.033,.080);
    // Angled pools of light lead across the floor beneath these six bays.
    const begin=x-.40;
    face(model,"printSun",[[begin,.043,z0+.17],[begin+.735,.043,z0+.17],
      [begin+.99,.043,z0+1.76],[begin+.33,.043,z0+1.76]]);
  }
}

function doorCanopy(model, shop, side) {
  const x=side===1?shop.x1:shop.x0, z=(shop.z0+shop.z1)/2;
  const outer=x+side*1.24, inner=x-side*.09;
  const front=outer+side*.025, span=2.22;
  for(const dz of [-span,span]){
    strut(model,"cedarDark",[x,2.55,z+dz],[outer,3.34,z+dz],.14,.15);
    strut(model,"cedarEnd",[x,3.47,z+dz],[outer,3.36,z+dz],.14,.13);
    box(model,"bearingPlate",x+side*.15,2.71,z+dz,.15,.39,.22);
  }
  // A folded standing-seam hood marks the door from loading-gallery height.
  for(const sign of [-1,1]){
    const edgeZ=z+sign*(span+.15);
    face(model,"ironWeb",[[inner,3.52,edgeZ],[outer,3.38,edgeZ],[outer,4.70,z],[inner,4.85,z]]);
    strut(model,"ironLip",[front,3.38,edgeZ],[front,4.70,z],.095,.095);
    face(model,"cedarDark",[[front,3.37,edgeZ],[front,3.37,z],[front,4.70,z]]);
  }
  // Each paper panel is cut to fit the pitched head of the drying-room door.
  for(let i=-4;i<=4;i++){
    const dz=i*.43, panelHeight=1.02-.45*Math.abs(dz);
    box(model,"printPaper",front+side*.035,3.45+panelHeight/2,z+dz,.031,panelHeight,.36);
  }
  box(model,"cedarEnd",front,3.355,z,.14,.11,2*span+.30);
  for(const dz of [-1.66,1.66]){
    box(model,"cedarEnd",x+side*.17,1.49,z+dz,.31,2.98,.21);
    box(model,"stepBed",x+side*.18,.18,z+dz,.38,.36,.30);
  }
  box(model,"stepBed",x+side*.41,.031,z,1.70,.050,3.12);
  sillPaving(model,x,z,side);
}

export function buildPrintHall(shop) {
  const model=mesh("tokyo-print-hall-architecture");
  southScreens(model,shop);
  for(const side of [-1,1]){
    plasterReturns(model,shop,side);
    doorCanopy(model,shop,side);
  }
  const z=(shop.z0+shop.z1)/2;
  // The repeated overhead frames give the far door a receding edge from either end.
  for(const x of [shop.x0+.38,(shop.x0+shop.x1)/2,shop.x1-.38]){
    box(model,"cedarDark",x,3.55,z,.17,.21,shop.z1-shop.z0-.2);
    for(const sign of [-1,1]){
      const wallZ=z+sign*3.80;
      strut(model,"cedarEnd",[x,2.81,wallZ],[x,3.49,wallZ-sign*.84],.11,.13);
    }
  }
  return model;
}
