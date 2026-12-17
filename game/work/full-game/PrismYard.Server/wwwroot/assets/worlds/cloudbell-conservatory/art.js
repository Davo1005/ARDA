import {nurseryPlant, rainColours, wetFrames} from "./glass-hall.js";
import plan from "../../maps/cloudbell-conservatory.json" with {type:"json"};
import {box, face, instance, mesh, strut} from "../../depot/geometry.js";
import {rainCollector} from "./collector.js";
import {drainageSump, finishPalette, glassAndStoneDetails, stoneFinish} from "./finishes.js";

// WORLD-CLOUDBELL · UX/UI 04, 2026-12-11. Original geometry and colour studies
// from tasks/engineering/ux/full-game/cloudbell-conservatory/01-first-plan.svg.
const palette={
  basalt:"#354b50", wetBasalt:"#435c61", basaltEdge:"#637a7b", deepWater:"#334e56",
  skyGlint:"#a2b8b3", mortar:"#647877", seedTile:"#c1bc9f", seedTileShade:"#a0a68e",
  zinc:"#637c78", paleZinc:"#c1d0bb", darkFrame:"#405956", glass:"#9fbfb6",
  mistGlass:"#b7d1c6", glassEdge:"#dfecdb", leaf:"#738f70", leafShade:"#4e7567",
  seedGold:"#c3a56e", clay:"#a47c63", patina:"#719789", patinaLight:"#90aea0",
  patinaDeep:"#557c72", bellInside:"#405e5b", seam:"#8f9f81", brass:"#c6a567",
  brassLight:"#e0c58b", hillsFar:"#91a9a6", hillsNear:"#768f8c", ...finishPalette, ...rainColours
};
const court=mesh("cloudbell-wet-basalt-courts"), hall=mesh("cloudbell-glass-seed-hall");
const nursery=mesh("cloudbell-seed-presses"), horizon=mesh("cloudbell-rain-uplands");

function patch(model,material,x0,x1,z0,z1,y) {
  face(model,material,[[x0,y,z0],[x0,y,z1],[x1,y,z1],[x1,y,z0]]);
}
const half=plan.halfSize;
patch(court,"basalt",-half,half,-half,half,-.11);
// The wet approaches use jointed stone and broad sky reflections. Thin,
// asymmetric glints stay attached to the puddles as the observer moves.
function basaltCourt(cx,cz) {
  patch(court,"mortar",cx-10,cx+10,cz-7.5,cz+7.5,-.074);
  for(let row=0;row<10;row++) {
    const z=cz-7.5+row*1.5;
    for(let col=-1;col<8;col++) {
      const a=cx-10+col*2.9+(row%2)*1.45;
      const x0=Math.max(cx-10,a)+.032,x1=Math.min(cx+10,a+2.9)-.032;
      if(x1<=x0)continue;
      const index=(row*5+col+13)%7;
      patch(court,index<3?"wetBasalt":"basalt",x0,x1,z+.032,z+1.468,-.056);
      if(index===1 && x1-x0>1.7) {
        face(court,"deepWater",[[x0+.24,-.052,z+.51],[x0+.60,-.052,z+.96],
          [x1-.13,-.052,z+1.06],[x1-.31,-.052,z+.63]]);
        face(court,"skyGlint",[[x0+.51,-.048,z+.75],[x0+.85,-.048,z+.82],
          [x1-.32,-.048,z+.88],[x1-.54,-.048,z+.80]]);
      }
      if(x1-x0>.30) stoneFinish(court,x0,x1,z+.032,z+1.468,index,(cx<0?177:341)+71*row+13*col);
    }
  }
}
basaltCourt(-21.95,-3);
basaltCourt(21.95,3);
patch(hall,"seedTile",-12,12,-9,9,-.023);
for(let x=-11;x<12;x+=2)patch(hall,"seedTileShade",x,x+.026,-9,9,-.017);
for(let z=-8;z<9;z+=2)patch(hall,"seedTileShade",-12,12,z,z+.026,-.016);

// Clear glazing is expressed by edge reflections, occasional misted panes,
// and the visible greenhouse structure beyond. The sill matches the map wall.
function glazedWall(wall) {
  const alongX=wall.w>wall.d,length=alongX?wall.w:wall.d;
  const p=(u,y,v=0)=>alongX?[wall.x+u,y,wall.z+v]:[wall.x+v,y,wall.z+u];
  const bar=(material,u,y,v,w,h,d)=>box(hall,material,...p(u,y,v),alongX?w:d,h,alongX?d:w);
  bar("wetBasalt",0,.52,0,length,1.04,.4);
  bar("paleZinc",0,1.075,0,length,.075,.43);
  const bays=Math.ceil(length/2.6), width=length/bays;
  for(let i=0;i<=bays;i++)bar("darkFrame",i*width-length/2,3.12,0,.094,4.16,.125);
  for (const y of [2.38,4.08,5.14])bar("zinc",0,y,0,length,.085,.133);
  for(let i=0;i<bays;i++) {
    const u=i*width-length/2+.055,v=u+width-.11;
    face(hall,i%3===1?"glass":"mistGlass",[p(u,4.12),p(v,4.12),p(v,5.10),p(u,5.10)]);
    if((i+Math.round(wall.x+wall.z))%3===0) {
      face(hall,"glass",[p(u,1.12),p(v,1.12),p(v,2.33),p(u,2.33)]);
    }
    const offset=(alongX?Math.sign(wall.z):Math.sign(wall.x))*.025;
    face(hall,"glassEdge",[p(u+.12,2.49,offset),p(u+.18,2.48,offset),
      p(v-.20,3.95,offset),p(v-.35,3.87,offset)]);
  }
}
const walls=plan.blocks.filter(block=>block.kind==="wall");
for(const wall of walls)glazedWall(wall);
for(const door of plan.doors.filter(d=>d.id==="west-entry"||d.id==="east-exit")) {
  const halfWidth=door.width/2, x=door.x,z=door.z;
  for(const side of [-1,1]) {
    box(hall,"darkFrame",x,door.height/2,z+side*(halfWidth+.10),.52,door.height,.2);
    box(hall,"brass",x,door.height/2,z+side*(halfWidth+.135),.55,door.height,.045);
  }
  box(hall,"darkFrame",x,door.height+.10,z,.52,.20,door.width+.40);
  box(hall,"glass",x,(5.2+door.height+.2)/2,z,.07,5.2-door.height-.2,door.width);
  box(hall,"paleZinc",x,5.14,z,.18,.085,door.width);
  // A flush fan of inset stones marks the change from basalt to the seed hall.
  for(const d of [.35,.82,1.29]) {
    const at=x+Math.sign(x)*d;
    patch(court,"basaltEdge",at-.055,at+.055,z-halfWidth+.15,z+halfWidth-.15,-.032);
  }
}

// Two shallow roof facets per side catch different shades of diffuse light.
const roofProfile=[[-9.2,5.18],[-4.55,6.94],[0,7.96],[4.55,6.94],[9.2,5.18]];
for(let j=1;j<roofProfile.length;j++) {
  const [za,ya]=roofProfile[j-1], [zb,yb]=roofProfile[j];
  for(let i=0;i<8;i++) {
    const x=-12+3*i, material=(i+j)%3===0?"mistGlass":"glass";
    // Narrow skylights between the broad opal sheets give the roof depth.
    face(hall,material,[[x+.06,ya,za],[x+2.61,ya,za],[x+2.61,yb,zb],[x+.06,yb,zb]]);
  }
  for(let x=-12;x<=12;x+=3)strut(hall,"zinc",[x,ya-.02,za],[x,yb-.02,zb],.14,.12);
  for(const x of [-12,12]) {
    // Fill the gable above both doors with a translucent-looking fanlight.
    face(hall,"mistGlass",[[x,5.14,za],[x,ya,za],[x,yb,zb],[x,5.14,zb]]);
  }
}
for(const [z,y] of roofProfile)box(hall,"paleZinc",0,y-.037,z,24.3,.085,.105);
// Soft, offset patches of daylight suggest the roof bays on the pale floor.
for(let i=0;i<7;i++) {
  const x=-11+3*i;
  face(hall,"seedTileShade",[[x,.001,-6.6],[x+.24,.001,-6.64],
    [x+4.14,.001,6.6],[x+3.90,.001,6.6]]);
}

// Shallow seed drawers and paired folded leaves give the room a conserved
// collection. Two long banks frame the diagonal instead of crossing it.
for(const side of [-1,1]) {
  const back=side*8.78, front=side*8.33;
  for(const cx of [-6.3,6.3]) {
    box(nursery,"clay",cx,.76,(back+front)/2,8.2,.29,.45);
    box(nursery,"brass",cx,.94,(back+front)/2,8.26,.07,.48);
    for(let i=0;i<9;i++) {
      const x=cx-3.62+i*.90,z=(back+front)/2;
      box(nursery,"leafShade",x,1.015,z,.72,.13,.33);
      nurseryPlant(nursery,x,z,i+(cx>0?9:0),side);
      box(nursery,"seedGold",x,1.16,z+.13,.105,.18,.035);
    }
  }
}

// Two original ridgelines sit beyond the 96 m play area. Their low profile
// remains visible through the glass without competing with the rain bell.
for(let band=0;band<2;band++) {
  const r=band===0?80:59, count=56;
  const ridge=i=>{
    const a=2*Math.PI*i/count;
    const y=(band===0?6.8:3.2)+1.65*Math.sin(3*a+.7*band)+1.28*Math.cos(7*a+.3);
    return [r*Math.cos(a),y,r*Math.sin(a)];
  };
  for(let i=0;i<count;i++) {
    const a=ridge(i),b=ridge(i+1);
    face(horizon,band===0?"hillsFar":"hillsNear",[[a[0],-.22,a[2]],a,b,[b[0],-.22,b[2]]]);
  }
}
const models=[court,hall,nursery,rainCollector(),horizon,glassAndStoneDetails(walls),drainageSump(),...wetFrames(walls)];
// Cell layout in the original 2x2 atlas: basalt, rain glass, cast metal, seed tile.
// metres is the physical repeat length; broader metal highlights follow the viewer.
const materials=Object.fromEntries(Object.entries(palette).map(([id,color])=>[id,{color}]));
function surface(ids,kind,cell,metres,strength,roughness,specular) {
  for(const id of ids) materials[id].surface={kind,cell,metres,strength,roughness,specular};
}
surface(["basalt","basaltCool","basaltOxide","mortar"],"limestone",0,1.18,.72,.78,.15);
surface(["wetSkin","wetSeam","wetBasalt","basaltEdge","deepWater","wetCore","wetEdge"],"wet-tile",0,1.36,.74,.32,.60);
surface(["film","filmEdge","filmShade","waterBead","glass","mistGlass","glassEdge","condensation"],"glass",1,1.85,.40,.24,.43);
surface(["patina","patinaDeep","patinaLight","seam","bellInside"],"brushed-metal",2,1.32,.68,.48,.65);
surface(["brass","brassLight","agedBrass"],"brushed-metal",2,.92,.39,.35,.73);
surface(["zinc","paleZinc","darkFrame","windowPutty"],"brushed-metal",2,1.14,.25,.69,.26);
surface(["seedTile","seedTileShade","tileShade","tilePenumbra"],"limestone",3,1.10,.55,.82,.10);
export const worldScene={
  materials, surfaceAtlas:{url:new URL("./surfaces.webp",import.meta.url).href},
  meshes:models,instances:models.map(model=>instance(model.id,0,0,0)),
  lighting:{direction:[-.58,.74,.34],color:"#f0e5c7",ambient:"#dce9e6"}
};
