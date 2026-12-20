import {tugSignal} from "./sounding.js";
import {keelPaint,paintLoft} from "./keel.js";
import {dockFender,fenderMaterials,netWatch,paintCrossing} from "./fenders.js";
import plan from "../../maps/harbor.json" with {type:"json"};
import {buildMendingShed, mendingShedMaterials} from "./mending-shed.js";
import {buildMendingNets, mendingNetMaterials} from "./mending-nets.js";
import {buildLandingShell,landingShellMaterials} from "./pilot-landing.js";
import {buildRaisedStaff,buildTideWitness,tideMaterials} from "./tide-staff.js";
import {westQuay,withDrawdown} from "./drawdown.js";
import {withLandmark} from "./scenic-detail.js";
import {box, face, instance, mesh, strut} from "../../depot/geometry.js";

// Metres, Y up. The waterline is 1.7 m below the walkable pier.
const waterLevel = -1.7;
const materials = {};
function palette(colors, roughness, metalness = 0) {
  for (const [id, color] of Object.entries(colors)) materials[id] = {color, roughness, metalness};
}
palette({granite:"#8f9290", graniteWarm:"#a69c88", graniteCold:"#818d8b", mortar:"#686e69",
  tideLine:"#526760", lime:"#ebdfc4", grass:"#89977b", basalt:"#5a6768", ochre:"#d5a56a"}, .95);
palette({timber:"#ab8a65", boardLight:"#b99c79", boardGrey:"#a39883", wetPine:"#776c57",
  grain:"#7e6e59", endGrain:"#947752", cedar:"#ac6450", cedarShade:"#935744", trim:"#eedcbb"}, .85);
palette({zinc:"#799195", patina:"#507776", iron:"#354c53",
  vermilion:"#bc503c", oxide:"#944937", brass:"#bd9560", rope:"#ccaf7c"}, .57, .48);
palette({glass:"#9abebc", glassDeep:"#608c92", lens:"#fff1ad", teal:"#467f83",
  water:"#538c91", waterDeep:"#447e87", distantWater:"#405e64", glint:"#8db8b0"}, .38);

function floorPatch(m, mat, x0, x1, z0, z1, y) {
  face(m, mat, [[x0,y,z0],[x0,y,z1],[x1,y,z1],[x1,y,z0]]);
}

function ring(r, y, sides) {
  return Array.from({length:sides}, (_, i) => {
    const a = 2 * Math.PI * i / sides;
    return [r * Math.cos(a), y, r * Math.sin(a)];
  });
}

function frustum(m, mat, y0, y1, r0, r1, sides = 24) {
  const lower = ring(r0, y0, sides), upper = ring(r1, y1, sides);
  for (let i = 0; i < sides; i++) {
    const next = (i + 1) % sides;
    face(m, mat, [lower[i], upper[i], upper[next], lower[next]]);
  }
  if (r1 > 0) face(m, mat, upper.slice().reverse());
}

function lighthouse() {
  const m = mesh("north-breakwater-light");
  frustum(m, "basalt", 0, .55, 2.50, 2.50);
  frustum(m, "graniteWarm", .55, .88, 2.32, 2.17);
  // The limewashed shaft tapers continuously through its two vermilion daymarks.
  const bands = [[.88,2.04,"lime"],[3.65,1.79,"vermilion"],[5.03,1.67,"lime"],
    [7.83,1.43,"vermilion"],[9.22,1.31,"lime"],[10.75,1.18,"lime"]];
  for (let i = 1; i < bands.length; i++) {
    const [y0,r0,mat] = bands[i-1], [y1,r1] = bands[i];
    frustum(m, mat, y0, y1, r0, r1);
  }
  frustum(m, "trim", 10.75, 11.02, 1.18, 1.74);
  frustum(m, "iron", 11.02, 11.17, 1.79, 1.79);
  // Leave the glass bays open on the seaward and landward axes to expose the Fresnel lens.
  const base = ring(1.10, 11.21, 8), top = ring(1.10, 12.57, 8);
  for (let i = 0; i < base.length; i++) {
    const n = (i+1)%8;
    strut(m, "iron", base[i], top[i], .085);
    strut(m, "iron", top[i], top[n], .085);
    if (i === 0 || i === 4) face(m, "glass", [base[i],top[i],top[n],base[n]]);
  }
  frustum(m, "brass", 11.19, 11.47, .36, .40, 12);
  frustum(m, "lens", 11.47, 11.89, .34, .57, 16);
  frustum(m, "lens", 11.89, 12.25, .57, .29, 16);
  for (const y of [11.67,11.83,11.99]) frustum(m, "brass", y, y+.025, .51, .51, 16);
  const rail = ring(1.64,11.87,16);
  for (let i=0;i<16;i++) {
    const n = (i+1)%16;
    strut(m,"iron",rail[i],rail[n],.045);
    if (i%2===0) strut(m,"iron",[rail[i][0],11.16,rail[i][2]],rail[i],.045);
  }
  frustum(m, "patina", 12.56, 13.40, 1.43, .13, 8);
  frustum(m, "brass", 13.40, 13.94, .10, .035, 8);
  box(m, "iron", 0, 1.69, -1.98, .84, 1.67, .17);
  for (const [y,r] of [[2.95,1.85],[6.23,1.55],[9.72,1.27]]) {
    box(m,"graniteWarm",0,y,-r,.51,.72,.15);
    box(m,"glassDeep",0,y,-r-.085,.34,.52,.042);
  }
  return m;
}

function serviceHouse() {
  const m = mesh("harbormasters-net-loft");
  box(m,"graniteCold",0,.24,0,6,.48,7);
  box(m,"cedar",0,1.86,0,5.92,2.82,6.92);
  // The ridge runs along X. Both Z faces have sash windows, the pier-facing gable a loft door.
  for (const x of [-2.96,2.96]) {
    const gable=[[x,3.26,-3.46],[x,3.26,3.46],[x,4.85,0]];
    face(m,"cedar",x>0?gable.slice().reverse():gable);
  }
  for (const z of [-3.5,3.5]) {
    const ridge=4.85, eave=3.25;
    const panel=[[-3,eave,z],[-3,ridge,0],[3,ridge,0],[3,eave,z]];
    face(m,"patina",z<0?panel:panel.slice().reverse());
    for(let x=-2.8;x<3;x+=.49) strut(m,"zinc",[x,eave+.025,z],[x,ridge+.025,0],.035);
    box(m,"trim",0,3.22,z,5.99,.14,.07);
    for (const x of [-1.82,0,1.82]) {
      box(m,"trim",x,1.98,z*.992,1.14,1.34,.10);
      box(m,"glassDeep",x,2,z, .96,1.14,.07);
      box(m,"trim",x,1.99,z*1.008,.045,1.12,.035);
      box(m,"trim",x,2.09,z*1.008,.96,.05,.035);
    }
  }
  for (const x of [-2.98,2.98]) {
    const sign=Math.sign(x);
    for(let z=-3.1;z<=3.11;z+=.36) box(m,"cedarShade",x,1.82,z,.035,2.69,.028);
    box(m,"iron",x,1.28,0,.035,2.0,1.47);
    box(m,"teal",x+sign*.012,1.28,0,.041,1.91,1.34);
    for(const z of [-.69,.69]) box(m,"trim",x,1.28,z,.045,2.04,.072);
    box(m,"trim",x,2.30,0,.048,.10,1.48);
    box(m,"glassDeep",x,3.52,0,.05,.56,.67);
    for(const z of [-2.15,2.15]) box(m,"glass",x,1.95,z,.05,.98,.84);
  }
  paintLoft(m);
  return m;
}

function pilotLadderHatch() {
  const m=mesh("stowed-pilot-ladder-hatch");
  const rect=(left,right,near,far)=>[[left,near],[left,far],[right,far],[right,near]];
  function plate(material,outline,y) {
    face(m,material,outline.map(([x,z])=>[x,y,z]));
  }
  function rim(material,outer,outerY,inner,innerY) {
    for(let i=0;i<outer.length;i++) {
      const j=(i+1)%outer.length;
      face(m,material,[[outer[i][0],outerY,outer[i][1]],[outer[j][0],outerY,outer[j][1]],
        [inner[j][0],innerY,inner[j][1]],[inner[i][0],innerY,inner[i][1]]]);
    }
  }
  // The cast frame is let into the last stone flag. A folded ring sits in a
  // finger pocket; the two tapered hinge straps point toward the water hinge.
  const edge=rect(-.34,.34,-.21,.21), bezel=rect(-.325,.325,-.195,.195);
  const lid=rect(-.30,.30,-.17,.17), pocket=rect(.018,.257,-.095,.093);
  rim("iron",edge,-.011,bezel,.002);
  rim("iron",bezel,.002,lid,.001);
  rim("zinc",lid,.001,pocket,.001);
  const bottom=rect(.031,.244,-.082,.080);
  rim("patina",pocket,.001,bottom,-.007);
  plate("iron",bottom,-.007);
  const pull=[[.056,-.048],[.056,.018],[.081,.052],[.190,.052],[.216,.018],[.216,-.048]];
  const grip=[[.079,-.027],[.079,.009],[.092,.028],[.179,.028],[.193,.009],[.193,-.027]];
  rim("brass",pull,-.001,grip,-.001);
  for(const x of [-.213,.173]) {
    plate("iron",[[x-.028,-.164],[x-.023,-.103],[x,-.080],[x+.023,-.103],[x+.028,-.164]],.004);
    plate("brass",rect(x-.044,x+.044,-.188,-.160),.007);
  }
  // A painted ladder tally identifies the stowed gear even when the lid is shut.
  for(const x of [-.241,-.129]) plate("ochre",rect(x,x+.023,-.056,.126),.004);
  for(const z of [-.033,.024,.081]) plate("ochre",rect(-.218,-.129,z,z+.019),.004);
  return m;
}

function workingPier() {
  const m=mesh("granite-quay-and-timber-pier");
  box(m,"tideLine",-9,-1.18,0,12,2.25,30);
  floorPatch(m,"mortar",-15,-3,-15,15,-.047);
  // Half-bond stone flags end at the continuous sill of the planked quay.
  for (let iz=0;iz<18;iz++) {
    const z=-15+iz*30/18;const shift=iz%2===0?0:1.23;
    for(let i=-1;i<6;i++){
      const left=Math.max(-15,-15+i*2.46+shift),right=Math.min(-3,-15+(i+1)*2.46+shift);
      if(right-left>.05)floorPatch(m,["granite","graniteWarm","graniteCold"][(i+2*iz+9)%3],
        left+.012,right-.012,z+.012,z+30/18-.012,-.012);
    }
  }
  box(m,"wetPine",6,-.215,0,18,.37,30);
  const plankColors=["timber","boardGrey","timber","boardLight","boardGrey","timber","boardLight"];
  for(let i=0;i<100;i++) {
    const z=-15+i*.30;
    for(let j=0;j<4;j++){
      const x=-3+j*4.5;
      floorPatch(m,plankColors[(i*3+j*2)%7],x+.014,x+4.486,z+.009,z+.291,-.004);
      if((i+2*j)%7===0)floorPatch(m,"grain",x+.4,x+1.64,z+.093,z+.101,-.002);
    }
  }
  for(const z of [-14.5,-9.5,-4.5,.5,5.5,10.5,14.5]){
    for(const x of [-2.6,5.8,14.65]){
      box(m,"wetPine",x,-1.16,z,.39,2.38,.43);
      box(m,"iron",x,-.61,z,.43,.13,.47);
    }
  }
  box(m,"endGrain",14.92,-.23,0,.16,.45,30);
  // The inside face of this narrow rail is exactly the server's x=15 water boundary.
  for(const z of [-15,-12,-9,-6,-3,0,3,6,9,12,15]){
    box(m,"iron",15.035,.53,z,.07,1.06,.075);
    if(z<15) for(const y of [.54,.97])strut(m,"zinc",[15.035,y,z],[15.035,y,z+3],.045);
  }
  return m;
}

function harborWater() {
  const m=mesh("tidal-basin");
  floorPatch(m,"waterDeep",-102,102,-102,102,waterLevel-.035);
  // Meet the photographic sea at the horizon, beyond the water mesh's perspective edge.
  const distant=ring(94,1.33,32);
  for (let i=0;i<distant.length;i++){
    const a=distant[i],b=distant[(i+1)%distant.length];
    face(m,"distantWater",[a,b,[b[0],waterLevel-.05,b[2]],[a[0],waterLevel-.05,a[2]]]);
  }
  // Shallow, broken bands of reflected sky follow the wind, away from the quay.
  for(let iz=-15;iz<=15;iz++)for(let ix=-11;ix<=11;ix++){
    const x=ix*3.65+Math.sin(iz*7.2+ix)*1.25, z=iz*2.98+Math.cos(ix*5+iz)*1.15;
    if(Math.abs(x)<15.4 && Math.abs(z)<15.4)continue;
    const len=.64+1.19*(1+Math.sin(ix*17.1+iz*4.7));
    const y=waterLevel+.008*Math.sin(ix*iz);
    face(m,(ix+iz)%4===0?"glint":"water",[[x-len,y,z],[x-.26*len,y,z+.15],
      [x+len,y,z+.12],[x+.23*len,y,z-.04]]);
  }
  return m;
}

function breakwater() {
  const m=mesh("granite-breakwater");
  box(m,"tideLine",0,-.87,0,5.9,1.90,24);
  for(let iz=0;iz<12;iz++)for(let ix=0;ix<3;ix++){
    const x=-1.87+ix*1.86, z=-11+iz*2;
    box(m,["granite","graniteCold","graniteWarm"][(2*iz+ix)%3],x,.09,z,1.83,.30,1.96);
  }
  // Sloping armour stones connect the low-water face to the crest.
  for(const side of [-1,1])for(let j=0;j<16;j++){
    const z=-11.3+j*1.49, x=side*(3.00+.25*Math.sin(j*3));
    const y=-.66+.18*Math.cos(j*7);
    face(m,"basalt",[[x-side*.52,.17,z-.73],[x-side*.44,.12,z+.76],
      [x+side*1.5,y-.56,z+.80],[x+side*1.67,y-.45,z-.70]]);
  }
  return m;
}

function pilotBoat() {
  const m=mesh("moored-pilot-boat");
  // Hull stations define a flared bow and a blunt working stern. The keel sits below the tide.
  const stations=[[-4.85,.10,.76],[-4.0,1.08,.53],[-2.5,1.51,.38],[.4,1.57,.36],[3.1,1.39,.42],[4.1,1.12,.48]];
  for(let i=1;i<stations.length;i++){
    const [za,wa,ya]=stations[i-1], [zb,wb,yb]=stations[i];
    for(const side of [-1,1]){
      const a=[side*wa,ya,za], b=[side*wb,yb,zb];
      const al=[side*wa*.93,ya-.23,za], bl=[side*wb*.93,yb-.23,zb];
      const ak=[side*wa*.60,-.59,za], bk=[side*wb*.60,-.59,zb];
      face(m,"trim",[a,b,bl,al]);face(m,"teal",[al,bl,bk,ak]);
      strut(m,"wetPine",a,b,.08);
    }
    face(m,"timber",[[-wa,ya,za],[-wb,yb,zb],[wb,yb,zb],[wa,ya,za]]);
  }
  face(m,"teal",[[-1.12,.48,4.1],[1.12,.48,4.1],[.67,-.59,4.1],[-.67,-.59,4.1]]);
  box(m,"oxide",0,.87,.03,2.14,1.04,2.5);
  box(m,"trim",0,1.75,.10,2.05,.78,2.02);
  for(const x of [-1.024,1.024]){
    for(const z of [-.43,.43]) box(m,"glassDeep",x,1.79,.10+z,.035,.48,.68);
  }
  for(const z of [-.914,1.114]){
    for(const x of [-.46,.46]) box(m,"glassDeep",x,1.79,z,.72,.5,.036);
  }
  box(m,"trim",0,2.18,.1,2.28,.14,2.27);
  box(m,"iron",.53,2.47,.49,.26,.55,.28);
  strut(m,"ochre",[0,.49,-1.62],[0,4.41,-1.79],.105);
  strut(m,"ochre",[-1.02,3.25,-1.75],[1.02,3.25,-1.75],.073);
  for(const x of [-1.28,1.28]) strut(m,"rope",[x,.49,-1.07],[0,4.25,-1.78],.027);
  strut(m,"rope",[0,.76,-4.62],[0,4.25,-1.78],.025);
  for(const side of [-1,1])for(const z of [-1.87,1.54]){
    box(m,"iron",side*1.51,.19,z,.21,.57,.31);
    strut(m,"rope",[side*1.37,.55,z],[side*1.50,.32,z],.025);
  }
  return m;
}

function netCrate(){
  const m=mesh("net-locker");
  box(m,"wetPine",0,.78,0,2.36,1.51,1.96);
  for (const z of [-.98,.98]) {
    box(m,"teal",0,.79,z,2.34,1.22,.032);
    for(let i=-1;i<=1;i++) box(m,"endGrain",i*.88,.78,z, .082,1.53,.043);
    strut(m,"rope",[-1.1,.21,z],[1.1,1.36,z],.045);
  }
  box(m,"timber",0,1.50,0,2.40,.10,2);
  return m;
}

const stage=mesh("shore-and-channel");
box(stage,"graniteCold",-26,-1.28,0,22,2.30,36);
for (const side of [-1,1]) {
  // Outside the playing square, a stone return and wooden coping mark the end of the pier.
  for(let x=-13.8;x<15;x+=2.5)box(stage,"graniteWarm",x,.125,side*15.23,2.43,.25,.44);
}
westQuay(stage);

// Server contract. All solid props inside the playable square use exactly these plan bounds.
export const harborLayout={
  id:"harbor", halfSize:15,
  spawns:{cyan:{x:0,z:-8,yaw:0},amber:{x:0,z:8,yaw:Math.PI}},
  additionalSpawnPairs:[{x:-4,cyanZ:-10,amberZ:10},{x:4,cyanZ:-10,amberZ:10}],
  blocks:plan.blocks.map(({x,z,w,d,h})=>({x,z,w,d,h})),
  clearLanes:[-4,0,10],waterEdge:{x:15,z:0}
};
const models=[workingPier(),harborWater(),breakwater(),lighthouse(),serviceHouse(),netCrate(),netWatch(),pilotBoat(),stage,pilotLadderHatch()];
const originalScene={
  dockFender,paintCrossing,
  materials:{...materials,...fenderMaterials,...keelPaint},meshes:models,
  instances:[
    instance("granite-quay-and-timber-pier",0,0,0),instance("tidal-basin",0,0,0),
    instance("granite-breakwater",5.3,0,26.8),instance("north-breakwater-light",5.3,.24,26.8),
    instance("harbormasters-net-loft",-10,0,0),instance("net-locker",6,0,-5),instance("net-locker",6,0,5),
    instance("harbor-net-watch",6,0,5),
    instance("shore-and-channel",0,0,0),instance("moored-pilot-boat",-2.3,waterLevel+.36,-22.8,1.08),
    instance("stowed-pilot-ladder-hatch",-8.75,0,-14.2)
  ],
  lighting:{direction:[-.52,.71,-.47],color:"#ffe4ba",ambient:"#c8dedd"},
  skylineUrl:new URL("./skyline.webp",import.meta.url).href
};

const harbor=withLandmark(originalScene);
function withMendingShed(scene){
  const walls=["mending-west-wall","mending-display-wall","mending-south-left","mending-south-right","mending-north-left","mending-north-right"];
  if(!plan.rooms?.some(r=>r.id==="net-mending-shed")||!walls.every(id=>plan.blocks.some(b=>b.id===id)))return scene;
  const shed=buildMendingShed(plan),nets=buildMendingNets();
  return {...scene,
    materials:{...scene.materials,...mendingShedMaterials,...mendingNetMaterials},
    meshes:[...scene.meshes,shed,nets],
    instances:[...scene.instances,instance(shed.id,0,0,0),instance(nets.id,0,0,0)],
    explorePlace:{name:"Net Mending Shed",x:10,z:-5.4,yaw:0,
      arrivalClue:"Follow the painted floats through the shed. Compare the torn net with the red-twine repair."}
  };
}
function withPilotLanding(scene){
  if(!plan.rooms?.some(r=>r.id==="pilot-landing"))return scene;
  const guide=plan.blocks.find(b=>b.id==="pilot-gauge-guide");
  const surface=id=>plan.walkSurfaces?.find(s=>s.id===id);
  const main=surface("pilot-main-gangway"),deck=surface("pilot-landing-deck"),east=surface("pilot-east-return");
  const railIds=["pilot-seaward-guard","pilot-west-guard","pilot-deck-north-guard","pilot-gangway-west","pilot-gangway-east","pilot-return-north","pilot-return-south"];
  const rails=railIds.map(id=>plan.blocks.find(b=>b.id===id&&b.kind==="rail"));
  if(!guide||!main||!deck||!east||rails.some(b=>!b))return scene;
  const pieces=[buildLandingShell(main,deck,east,rails),buildRaisedStaff(guide),buildTideWitness()];
  const landing={...scene,
    materials:{...scene.materials,...landingShellMaterials,...tideMaterials},
    meshes:[...scene.meshes,...pieces],instances:[...scene.instances,...pieces.map(m=>instance(m.id,0,0,0))]
  };
  if(scene.explorePlace)landing.explorePlace={...scene.explorePlace,
    arrivalClue:scene.explorePlace.arrivalClue+" Outside the south door, follow the quay south to the PILOT rails."};
  return landing;
}
export const worldScene={...withDrawdown(withPilotLanding(withMendingShed(harbor))),viewFaces:tugSignal};
