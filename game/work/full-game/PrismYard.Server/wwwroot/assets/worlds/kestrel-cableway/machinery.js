import {box, face, mesh, strut} from "../../depot/geometry.js";
import {freightBasket} from "./carrier.js";

// Both wheels face the approach at an angle. Their parallel cheeks and recessed
// iron grooves remain distinct from the yards on either side of the station.
const along = [.907, 0, .421];
const normal = [.421, 0, -.907];
const tau = Math.PI * 2;

function wheelPoint(center, radius, angle, depth) {
  return [
    center[0] + along[0] * radius * Math.cos(angle) + normal[0] * depth,
    center[1] + radius * Math.sin(angle),
    center[2] + along[2] * radius * Math.cos(angle) + normal[2] * depth
  ];
}

function revolvedBand(model, center, profile, segments) {
  for (let i = 0; i < segments; i++) {
    const a = tau * i / segments, b = tau * (i + 1) / segments;
    for (let j = 1; j < profile.length; j++) {
      const [r0, d0] = profile[j - 1], [r1, d1, material] = profile[j];
      face(model, material, [wheelPoint(center,r0,a,d0), wheelPoint(center,r1,a,d1),
        wheelPoint(center,r1,b,d1), wheelPoint(center,r0,b,d0)]);
    }
  }
}

function sheave(center, radius, spokeCount, phase) {
  const model = mesh(spokeCount === 10 ? "kestrel-drive-sheave" : "kestrel-return-sheave");
  const throat = radius - .22;
  revolvedBand(model, center, [
    [throat,-.17], [radius,-.17,"cinnabar"], [radius,-.10,"rimLight"],
    [radius-.09,-.065,"iron"], [radius-.09,.065,"cable"], [radius,.10,"rimShade"],
    [radius,.17,"rimLight"], [throat,.17,"cinnabar"], [throat,-.17,"rimShade"]
  ], 40);
  const hub = radius * .17;
  for (let i = 0; i < spokeCount; i++) {
    const angle = phase + tau * i / spokeCount;
    strut(model, "cinnabar", wheelPoint(center,hub*.65,angle,0),
      wheelPoint(center,throat+.035,angle+.08,0), radius*.065, .17);
    strut(model, "rimLight", wheelPoint(center,hub,angle,.10),
      wheelPoint(center,throat-.07,angle+.08,.10), .028, .027);
  }
  revolvedBand(model, center, [[.025,-.28],[hub,-.28,"rimShade"],[hub,.24,"cinnabar"],
    [hub*.74,.30,"rimLight"],[.025,.30,"iron"]], 20);
  strut(model,"pin",wheelPoint(center,0,0,-.44),wheelPoint(center,0,0,.44),hub*.73,hub*.73);
  return model;
}

function cableRun(model, start, end, sag, width) {
  const point = t => start.map((v,i) => v + (end[i]-v)*t - (i===1 ? 4*t*(1-t)*sag : 0));
  const points=Array.from({length:11},(_,i)=>point(i/10));
  for (let i=1; i<points.length; i++) strut(model,"cable",points[i-1],points[i],width);
  return points;
}

export function windingGear(plan) {
  const pedestal = plan.blocks.find(block => block.id === "sheave-base");
  const top = plan.landmarks.find(mark => mark.baseBlock === pedestal.id).topHeight;
  const {x,y = 0,z,w,d,h} = pedestal;
  const stand = mesh("kestrel-winding-engine");
  box(stand,"footing",x,y+h/2,z,w,h,d);
  box(stand,"flint",x,h-.082,z,w,.13,d);
  const drum = [x,1.58,z];
  revolvedBand(stand,drum,[[.035,-.61],[.72,-.61,"oxide"],[.72,-.53,"pin"],
    [.52,-.53,"iron"],[.52,.53,"cable"],[.72,.53,"oxide"],[.72,.61,"pin"],[.035,.61,"iron"]],28);
  for(let i=0;i<12;i++){
    const depth=-.49+i*.089;
    revolvedBand(stand,drum,[[.514,depth-.03],[.551,depth,"rope"],[.514,depth+.03,"cable"]],20);
  }
  for(const side of [-1,1]){
    const axle=wheelPoint(drum,0,0,side*.71);
    strut(stand,"iron",[axle[0],h,axle[2]],axle,.18,.18);
    box(stand,"pin",axle[0],1.57,axle[2],.27,.23,.26);
    for(const corner of [-1,1]) box(stand,"pin",x+side*.66,h+.035,z+corner*.66,.095,.07,.095);
  }
  const driveRadius=1.98, returnRadius=1.24;
  // The cantilever points toward the rope span. Both hubs land east of the
  // live scoreboard when the south player looks straight through the door.
  const main = [8.42,top-driveRadius,-.40], secondary = [4.10,7.64,-2.48];
  for(const side of [-1,1]){
    const foot=[x+side*.56,h,z+side*.31], crotch=[x+side*.55,4.78,z+side*.4];
    strut(stand,"iron",foot,crotch,.22,.26);
    for(const center of [main,secondary]){
      const bearing=wheelPoint(center,0,0,side*.40);
      strut(stand,"pin",crotch,bearing,.19,.22);
    }
    strut(stand,"iron",wheelPoint(main,0,0,side*.40),wheelPoint(secondary,0,0,side*.40),.13,.19);
    strut(stand,"rope",wheelPoint(drum,.51,Math.PI/2,side*.28),[x+side*.31,5.2,z-.27],.06);
  }
  // The far saddle is outside the walkable plateau; the ropes clear both doorways.
  const saddle=[51,9.4,25];
  for(const side of [-1,1]) {
    strut(stand,"iron",[51+side*1.65,-1,25.6],[51+side*.39,9.3,25],.31);
  }
  box(stand,"pin",51,9.35,25,2.8,.27,.58);
  const haul=cableRun(stand,wheelPoint(main,driveRadius-.09,Math.PI*.55,0),saddle,1.15,.060);
  cableRun(stand,wheelPoint(secondary,returnRadius-.09,Math.PI*.52,0),[50.1,9.25,25],1.6,.051);
  return [stand,sheave(main,driveRadius,10,.07),sheave(secondary,returnRadius,7,.17),freightBasket(haul[2],haul[3])];
}
