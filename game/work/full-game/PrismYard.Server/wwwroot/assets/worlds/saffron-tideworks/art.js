// WORLD-TIDE, original gauge hall by UX/UI 02. First drawing: 2026-12-11 08:05:37 UTC.
import {box, face, instance, mesh, strut} from "../../depot/geometry.js";
import plan from "../../maps/saffron-tideworks.json" with {type:"json"};
import {estuary} from "./estuary.js";
import {instruments,lightPigments} from "./instruments.js";
import {tideFinishes} from "./finish.js";
import {hallwork} from "./hallwork.js";

const palette = {
  plaster:"#e1d6b8", lime:"#f0e3ba", ceramic:"#408e8a", glaze:"#65aba2", bottle:"#2d6466",
  paving:"#b8ab92", sill:"#778d8b", grout:"#b2c2ad", charcoal:"#414d4e",
  ochre:"#aa6d1f", saffron:"#edb23b", nickel:"#9baaa2", roof:"#96aaa0",
  shutterDark:"#354f50", deepGlaze:"#397e80", sunEdge:"#ffd268", ivory:"#f5ebcb",
  copper:"#bf825d", sunTile:"#dbcca2", coolTile:"#9caca3", brine:"#80a9a0",
  brineLight:"#92b6aa", wash:"#c4d6c4", silt:"#948c75", reedBank:"#a4a386", grass:"#b8b59a",
  slabDry:"#beaf93",slabGold:"#c5b599",slabSalt:"#c9bea5",slabShade:"#b6ad98",saltBloom:"#cfc9ae",
  plasterCool:"#b7bfaf",stoneCool:"#96aaa0",fasciaShade:"#aab8a8",dustLight:"#d4cbb2",
  sandstone:"#c8aa78",shellStone:"#d0b588",limestoneLip:"#e5d4a9",woodBlue:"#414847",
  oldWood:"#766047",bronzeDark:"#4c574e",patinaGlass:"#87a99f",silver:"#c1c3ad",
  gaugeDial:"#dfd0a3",agedMetal:"#707a6d",gaugeWater:"#467575",waterSky:"#8da59c",
  waterGlint:"#628d87",wetFlag:"#959d8c",
  ...Object.fromEntries(Array.from({length:8},(_,i)=>["wetOcclusion"+i,
    "#"+[37+4*i,57+8*i,58+8*i].map(c=>c.toString(16).padStart(2,"0")).join("")])),
  ...lightPigments
};
const materials=Object.fromEntries(Object.entries(palette).map(([name,color])=>[name,{color}]));
function surface(names,kind,cell,metres,strength,roughness,specular) {
  for(const name of names)materials[name].surface={kind,cell,metres,strength,roughness,specular};
}
surface(["plaster","lime","plasterCool","stoneCool","fasciaShade","dustLight","shellStone","sandstone","limestoneLip"],
  "limestone",0,3.2,.78,.88,.10);
surface(["ceramic","glaze","deepGlaze"],"wet-tile",1,.86,.84,.24,.57);
surface(["shutterDark","bottle","bronzeDark","agedMetal","copper","nickel","silver","sunEdge","ochre","saffron","ivory","charcoal"],
  "brushed-metal",2,1.28,.65,.39,.47);
surface(["paving","slabDry","slabGold","slabSalt","slabShade","silt","grout"],"limestone",3,3.4,.72,.84,.11);
surface(["sill",...Object.keys(lightPigments)],"wet-tile",3,1.64,.74,.39,.26);
surface(["patinaGlass","gaugeWater",...Object.keys(palette).filter(name=>name.startsWith("wetOcclusion"))],
  "glass",1,1.22,.26,.18,.73);
surface(["wetFlag","brine","brineLight","waterGlint","waterSky"],"wet-tile",3,3.4,.55,.30,.61);
const ground = mesh("tideworks-apron");
const hall = mesh("tideworks-measuring-hall");
const gauge = mesh("tideworks-gauge");
const pier = plan.blocks.find(b => b.id === "gauge-pier");
const walls = plan.blocks.filter(b => b.kind === "wall");

function floor(material,x,z,width,depth,y) {
  face(ground,material,[[x-width/2,y,z-depth/2],[x-width/2,y,z+depth/2],
    [x+width/2,y,z+depth/2],[x+width/2,y,z-depth/2]]);
}
floor("paving",0,0,plan.halfSize*2,plan.halfSize*2,-.06);
floor("sill",-.5,1.5,19,15,-.018);
for (const w of walls) {
  box(hall,"plaster",w.x,w.h/2,w.z,w.w,w.h,w.d);
  const horizontal = w.w>w.d;
  box(hall,"grout",w.x,.45,w.z,w.w+(horizontal?0:.035),.90,w.d+(horizontal?.035:0));
  box(hall,"lime",w.x,.93,w.z,w.w+(horizontal?0:.05),.06,w.d+(horizontal?.05:0));
}
for (const door of plan.doors.filter(d => d.id === "south-entry" || d.id === "east-return")) {
  const alongX=door.axis==="x", h=walls[0].h-door.height;
  box(hall,"plaster",door.x,door.height+h/2,door.z,alongX?door.width:.4,h,alongX?.4:door.width);
  box(hall,"ochre",door.x,door.height+.08,door.z,alongX?door.width:.58,.16,alongX?.58:door.width);
}
const mastTop=pier.h-1.04;
box(gauge,"bottle",pier.x,mastTop/2,pier.z,pier.w,mastTop,pier.d);
// A forked crown frames the float axle above the roof; the cheeks stay inside the pier footprint.
for(const side of [-1,1])box(gauge,"bottle",pier.x+side*.57,pier.h-.50,pier.z,.36,1.0,1.40);
box(gauge,"sunEdge",pier.x,pier.h-.54,pier.z,pier.w,.17,.22);
// Two roof pitches collect the tidal spray. The open well brings the southeastern
// light down one flank of the gauge; the reverse face retains the cool ambient fill.
const profile=[[-6.43,4.66],[-2.9,5.46],[.05,4.71],[3.85,5.12],[7.15,4.88],[9.43,4.64]];
const left=-10.38, right=9.38, wellLeft=pier.x-1.55, wellRight=pier.x+1.55;
for(let i=1;i<profile.length;i++){
  const [za,ya]=profile[i-1],[zb,yb]=profile[i];
  const spans=i===4?[[left,wellLeft],[wellRight,right]]:[[left,right]];
  for(const [a,b] of spans) {
    face(hall,i%2?"roof":"sill",[[a,ya,za],[a,yb,zb],[b,yb,zb],[b,ya,za]]);
    for(let x=Math.ceil(a/2)*2;x<b;x+=2)strut(hall,"nickel",[x,ya+.05,za],[x,yb+.05,zb],.048);
  }
  for(const x of [-10,9]) {
    face(hall,"plaster",[[x,4.59,za],[x,4.59,zb],[x,yb,zb],[x,ya,za]]);
    strut(hall,"bottle",[x,ya,za],[x,yb,zb],.13,.14);
  }
}
for(const [z,y] of [profile[0],profile[1],profile[2],profile.at(-1)])
  box(hall,"bottle",-.5,y+.056,z,right-left,.12,.13);
for(const x of [wellLeft,wellRight])
  strut(hall,"sunEdge",[x,5.13,3.85],[x,4.89,7.15],.11,.13);
for(const [z,y] of [profile[3],profile[4]])box(hall,"nickel",pier.x,y,z,3.2,.13,.16);

const landscape=estuary(plan.halfSize);
const models = [ground,hall,gauge,...instruments(plan),tideFinishes(plan),...hallwork(plan)];
export const worldScene = {
  skylineUrl:new URL("./skyline.webp",import.meta.url).href,
  surfaceAtlas:{url:new URL("./surfaces.webp",import.meta.url).href},
  materials,
  meshes:[...models,...landscape.meshes],
  instances:[...models.map(m=>instance(m.id,0,0,0)),...landscape.instances],
  lighting:{direction:[.52,.71,-.475],color:"#ffe7b5",ambient:"#ddeae5"}
};
