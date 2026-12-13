import {box, face, instance, mesh, strut} from "../../depot/geometry.js";
import layout from "../../maps/kiln-arcade.json" with {type:"json"};

const materials = {
  bakedBrick: {color:"#aa6750"}, peachSalt: {color:"#d0a182"}, kilnBand: {color:"#784f41"},
  charcoal: {color:"#434c49"}, warmIron: {color:"#746457"}, rolledGlass: {color:"#97bfbc"},
  clayStamp: {color:"#9c7560"}, glazedSlip: {color:"#d6b997"}, linenShade: {color:"#d7cec1"},
  drainStone: {color:"#95887b"}, blueShard: {color:"#688f8f"}
};

function groundStrip(model, material, x, z, w, d, y=.006) {
  const l=x-w/2, r=x+w/2, s=z-d/2, n=z+d/2;
  face(model, material, [[l,y,s],[l,y,n],[r,y,n],[r,y,s]]);
}

// Tapered masonry courses. The skyline furnaces stand beyond the physical yard edge.
function course(model, x, y, z, lower, upper, height, material) {
  for(let i=0;i<12;i++){
    const point=(k,r,h)=>[x+r*Math.cos(k*Math.PI/6),y+h,z+r*Math.sin(k*Math.PI/6)];
    face(model,material,[point(i,lower,0),point(i,upper,height),point(i+1,upper,height),point(i+1,lower,0)]);
  }
}

const furnaces=mesh("kiln-courtyard-furnaces");
for(const [x,z,h] of [[-31,-53,16],[-17,-56,12],[27,-54,21]]){
  box(furnaces,"bakedBrick",x,2.5,z,9,5,8);
  course(furnaces,x,5,z,3.35,1.32,h-5,"bakedBrick");
  for(const portion of [.22,.55,.86]){
    const radius=3.35-2.03*portion+.07;
    course(furnaces,x,5+(h-5)*portion,z,radius,radius-.04,.28,"kilnBand");
  }
  course(furnaces,x,h,z,1.48,1.48,.56,"peachSalt");
}

const sheds=mesh("kiln-courtyard-cooling-sheds");
for(const side of [-1,1]){
  const x=side*27,z=54;
  box(sheds,"charcoal",x,1,z,18,2,7);
  for(let bay=-8;bay<=8;bay+=4){
    for(const dz of [-3,3])box(sheds,"warmIron",x+bay,4.8,z+dz,.24,7.6,.24);
    strut(sheds,"charcoal",[x+bay,7.9,z-3],[x+bay,9.5,z+2.4],.21);
    strut(sheds,"rolledGlass",[x+bay,2.4,z-2.8],[x+bay+1.4,6.8,z-2.8],.35,.15);
  }
  face(sheds,"linenShade",[[x-9,7.94,z-3.4],[x-9,9.76,z+2.8],[x+9,9.76,z+2.8],[x+9,7.94,z-3.4]]);
}

const paving=mesh("kiln-courtyard-stamped-walks");
// East uses kiln pavers and pale cross joints; west uses two steel cart rails.
function paveKilnLeg(start,end,east){
  const dx=end.x-start.x, dz=end.z-start.z;
  const length=Math.hypot(dx,dz), ux=dx/length, uz=dz/length;
  const cx=(start.x+end.x)/2, cz=(start.z+end.z)/2, width=2.8;
  groundStrip(paving,east?"bakedBrick":"drainStone",cx,cz,Math.abs(dx)||width,Math.abs(dz)||width);
  if(east){
    for(let t=1;t<length;t+=2){
      groundStrip(paving,"glazedSlip",start.x+ux*t,start.z+uz*t,
        ux===0?width:.10,uz===0?width:.10,.022);
    }
  }else{
    for(const offset of [-.68,.68]){
      groundStrip(paving,"warmIron",cx-uz*offset,cz+ux*offset,
        Math.abs(dx)||.16,Math.abs(dz)||.16,.022);
    }
  }
}
for(const [index,route] of layout.exteriorRoutes.entries()){
  const east=index===0;
  for(let i=1;i<route.length;i++)paveKilnLeg(route[i-1],route[i],east);
  for(const turn of route.slice(1,-1)){
    groundStrip(paving,east?"bakedBrick":"drainStone",turn.x,turn.z,2.8,2.8,.016);
    // A square of fired clay or twin iron keys identifies a change in direction.
    for(const x of east?[0]:[-.45,.45]){
      groundStrip(paving,east?"peachSalt":"charcoal",turn.x+x,turn.z,east ? .9 : .22,.9,.033);
    }
  }
}
const kilnSpine=layout.exteriorRoutes[0];
for(const [point,id] of [[kilnSpine[0],"entry"],[kilnSpine.at(-1),"exit"]]){
  const door=layout.doors.find(d=>d.id===id);
  groundStrip(paving,"glazedSlip",door.x,(point.z+door.z)/2,door.width,Math.abs(door.z-point.z),.027);
  const mid=(point.z+door.z)/2;
  if(id==="entry"){
    for(let step=0;step<3;step++)groundStrip(paving,"kilnBand",door.x,mid+(step-1)*.38,1.7-step*.42,.18,.042);
  }else{
    for(const x of [-.48,.48])groundStrip(paving,"blueShard",door.x+x,mid,.22,2.2,.042);
  }
}
for(let lane=0;lane<6;lane++){
  groundStrip(paving,"clayStamp",-28+lane*2.1,-30,1.7,12);
  groundStrip(paving,"blueShard",22+lane*2.1,31,1.4,12);
}

const signs=mesh("kiln-courtyard-portal-signs");
// Roofline landmarks are visible along the flanks while the doorway is still around the corner.
// The east glass monitor and west drying stack sit on the existing building.
for(let bay=0;bay<3;bay++){
  const z=6.1+bay*1.65;
  box(signs,"charcoal",7.45,4.42,z,.82,.84,1.45);
  box(signs,"rolledGlass",7.88,4.44,z,.07,.52,1.13);
  box(signs,"peachSalt",-7.42,4.42+bay*.14,z,1.04,.84+bay*.28,1.43);
  box(signs,"kilnBand",-7.42,4.91+bay*.28,z,1.15,.16,1.53);
}
// Silhouette above the opening: a stepped firing profile at the south and paired cooling fins at the north.
for(const dx of [-.95,-.48,0,.48,.95]){
  const h=.28+(1-Math.abs(dx))*.44;
  box(signs,"kilnBand",dx,4.02+h/2,-12.06,.43,h,.23);
}
for(const x of [-.55,.55]){
  box(signs,"charcoal",x,4.42,12.02,.45,.84,.24);
  box(signs,"rolledGlass",x,4.45,12.17,.23,.61,.06);
}
const meshes=[furnaces,sheds,paving,signs];
export const kilnCourtyard={materials,meshes,instances:meshes.map(part=>instance(part.id,0,0,0))};
