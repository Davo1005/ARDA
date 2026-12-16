import {withCityStreetDetail} from "../city-street-details.js";
import plan from "../../maps/marrakesh.json" with {type:"json"};
import {box, face, instance, mesh, strut} from "../../depot/geometry.js";
import {finishHouse, layTerrace} from "./architecture.js";
import layout from "./district-layout.json" with {type:"json"};
import {applyDistrict} from "./district.js";
import {dyeMaterials, makeDyeCourt} from "./dye-court.js";
import {materials} from "./materials.js";
import {furnishRiad, homeMaterials} from "./dyers-riad.js";
import {buildLoomHouse} from "./loom-house.js";
import {buildLoomFittings, loomFittingsMaterials} from "./loom-house-fittings.js";
import {loomWayfinding} from "./loom-wayfinding.js";
import {buildSquareFrontage, finishMarketFront, layMarketRoute} from "./route-art.js";

const streets=mesh("marrakesh-courts");
const buildings=mesh("marrakesh-earth-and-lime");
const market=mesh("marrakesh-dyers-souk");
const gallery=mesh("marrakesh-riad-and-terrace");
const skyline=mesh("marrakesh-lantern-and-ridges");

function paving(model, material, left, near, right, far, y) {
  face(model,material,[[left,y,near],[left,y,far],[right,y,far],[right,y,near]]);
}

function star(model,x,y,z,radius,material) {
  // Eight separate kites leave a crisp eight-point zellige star at every scale.
  for (let i=0;i<8;i++) {
    const angle=i*Math.PI/4;
    const point=(a,r)=>[x+Math.cos(a)*r,y,z+Math.sin(a)*r];
    face(model,material,[[x,y,z],point(angle+.34,radius*.52),point(angle,radius),point(angle-.34,radius*.52)]);
  }
}

// Profile radii describe a turned pot or a shallow dish, including its lip and interior.
function pottery(model,x,y,z,profile) {
  const point=(side,r,h)=>[x+r*Math.cos(side*Math.PI/6),y+h,z+r*Math.sin(side*Math.PI/6)];
  for(let band=1;band<profile.length;band++) {
    const [bottom,low]=profile[band-1], [top,high,finish]=profile[band];
    for(let side=0;side<12;side++) {
      face(model,finish,[point(side,bottom,low),point(side,top,high),
        point(side+1,top,high),point(side+1,bottom,low)]);
    }
  }
}

paving(streets,"sand",-28,-28,28,28,-.045);
layMarketRoute(streets);
for (const side of [-1,1]) {
  // A low parapet just outside the arena gives the perimeter a visible edge.
  box(streets,"rose",side*28.25,.91,0,.5,1.82,57);
  box(streets,"clay",0,.91,side*28.25,56,1.82,.5);
}
for(const z of [-18,18]) {
  paving(streets,"chalk",-12,z-.20,12,z+.20,-.019);
  for (let x=-10;x<=10;x+=2) star(streets,x,-.008,z,.16,"ink");
}

for(const block of plan.blocks) {
  if(block.kind.startsWith("dye-court-") || block.id.startsWith("loom-")) continue;
  if(["home-west","home-divan","home-tea-table","home-hearth"].includes(block.id)) continue;
  finishHouse(buildings,block);
  if(block.id==="dyers-house" || block.id==="thread-hall") finishMarketFront(buildings,block);
}
const isHomeSurface=surface=>surface.id?.startsWith("home-");
layTerrace(gallery,plan.walkSurfaces.filter(surface=>!isHomeSurface(surface)));
buildSquareFrontage(buildings);

// Racks of folded dyes, hanging carpets and peaked cloth roofs mark the low route.
for(let bay=0;bay<4;bay++) {
  const z=-11.25+bay*3.38;
  const near=z-1.40, far=z+1.40, ridge=-6.8;
  const colors=["madder","linen","indigo","saffron"];
  for(let strip=0;strip<6;strip++) {
    const z0=near+(far-near)*strip/6, z1=near+(far-near)*(strip+1)/6;
    const cloth=strip===1||strip===4?"linen":colors[bay];
    for(const [edge,edgeY] of [[-10.1,4.05],[-3.76,3.94]]) {
      const panel=[[edge,edgeY,z0],[edge,edgeY,z1],[ridge,4.53,z1],[ridge,4.53,z0]];
      face(market,cloth,edge<ridge?panel:panel.reverse());
    }
  }
  strut(market,"cedar",[-10.04,4.03,near],[-3.75,3.95,near],.13);
  // The fourth awning shelters the open weaving-room door. Its sample hangs on the jamb.
  if(bay===3) continue;
  const rugX=-10+.055;
  box(market,colors[(bay+2)%4],rugX,2.02,z,.07,2.29,1.67);
  for(const dy of [-.79,.79]) box(market,"linen",rugX+.05,2.02+dy,z,.045,.12,1.65);
  for(let row=0;row<3;row++) {
    const u=z-.43+row*.43;
    face(market,"saffron",[[rugX+.08,2.02,u-.18],[rugX+.08,2.35,u],[rugX+.08,2.02,u+.18],[rugX+.08,1.69,u]]);
  }
}
for(const id of ["west-dye-apron","east-spice-apron"]) {
  const block=plan.blocks.find(value=>value.id===id);
  for(let row=0;row<3;row++) for(let col=0;col<3;col++) {
    const x=block.x+(row-1)*block.w*.28, z=block.z+(col-1)*block.d*.28;
    const finish=["saffron","apricot","plum"][(row+2*col)%3];
    box(market,"umber",x,block.h+.07,z,.42,.14,.42);
    for(let side=0;side<4;side++) {
      const point=i=>[x+Math.cos(i*Math.PI/2+Math.PI/4)*.29,block.h+.14,z+Math.sin(i*Math.PI/2+Math.PI/4)*.29];
      face(market,finish,[point(side+1),point(side),[x,block.h+.43,z]]);
    }
  }
}

// A tiled basin marks the second courtyard.
box(gallery,"ivory",-11,.47,7,2.33,.09,2.33);
paving(gallery,"water",-12.02,5.98,-9.98,8.02,.523);
pottery(gallery,-11,.523,7,[[.42,0],[.31,.16,"jade"],[.16,.26,"ivory"],[.16,.52,"jade"],
  [.56,.62,"jade"],[.66,.78,"ivory"],[.55,.78,"ink"],[.23,.66,"water"]]);
for(const [x,z,height] of [[-11.2,-9.5,.8],[-11.1,-8.55,.57],[-3.58,-4.8,.72]]) {
  pottery(market,x,1.04,z,[[.19,0],[.31,height*.32,"clay"],[.33,height*.57,"ochre"],
    [.24,height*.77,"clay"],[.16,height*.86,"jade"],[.18,height,"jade"],[.13,height,"ivory"],[.10,height*.82,"umber"]]);
}
// A carved cedar screen and glazed dado break the larger courtyard wall into human-scale bays.
for(const z of [5.55]) {
  box(gallery,"chalk",-13.58,2.18,z,.12,2.2,2.20);
  box(gallery,"umber",-13.49,2.19,z,.08,1.82,1.81);
  for(const offset of [-.60,-.30,0,.30,.60]) {
    box(gallery,"cedar",-13.42,2.19,z+offset,.08,1.80,.08);
    box(gallery,"cedar",-13.415,2.19+offset,z,.09,.07,1.80);
  }
  box(gallery,"lime",-13.43,1.12,z,.28,.14,2.35);
}
// The renderer samples sunlight at mesh vertices. Divide this patch of plaster
// so each projecting rafter can interrupt the light independently.
const sunlight=[-.64,.67,-.38];
const wallX=-.41;
const columns=62, rows=34;
const firstVertex=gallery.vertices.length;
for(let row=0;row<=rows;row++) {
  const y=.89+(4.5-.89)*row/rows;
  // Align sampling seams with the shadow of a horizontal rafter on this wall.
  const slant=(y-2.65)*sunlight[2]/sunlight[1];
  for(let col=0;col<=columns;col++) {
    let z=4.3+7.4*(col-1)/(columns-2)+slant;
    if(col===0) z=2.6;
    if(col===columns) z=13.4;
    gallery.vertices.push([wallX,y,z]);
  }
}
for(let row=0;row<rows;row++) {
  for(let col=0;col<columns;col++) {
    const i=firstVertex+row*(columns+1)+col;
    gallery.faces.push({material:"lime",indices:[i,i+1,i+columns+2,i+columns+1]});
  }
}

// Four open cedar rafters on a wall plate over the riad's tiled dado.
// The outer brass band describes the same profile from either end of the court.
const shade=mesh("marrakesh-cedar-sunshade");
box(shade,"cedar",wallX-.10,2.88,8.35,.20,.39,3.55);
for(const z of [7.0,7.9,8.8,9.7]) {
  const depth=1.27;
  const tip=wallX-depth;
  box(shade,"cedar",wallX-depth/2,2.91,z,depth,.21,.23);
  box(shade,"copper",tip+.10,2.91,z,.12,.223,.243);
  box(shade,"chalk",tip-.012,2.91,z,.024,.15,.15);
}
box(shade,"cedar",wallX-.95,3.055,8.35,.15,.10,3.33);
for(const z of [7.0,9.7]) {
  box(shade,"jade",wallX-.09,2.13,z,.18,.34,.32);
  strut(shade,"cedar",[wallX-.12,2.18,z],[wallX-1.11,2.81,z],.14,.16);
}
box(gallery,"seaGlaze",-.418,.52,8.0,.028,.71,9.0);
for(const height of [.205,.835]) box(gallery,"deepGlaze",-.438,height,8.0,.017,.072,9.0);
for(let bay=0;bay<15;bay++) {
  const z=3.8+bay*.60;
  const diamond=(y,halfZ,halfY,x,material)=>face(gallery,material,
    [[x,y,z-halfZ],[x,y+halfY,z],[x,y,z+halfZ],[x,y-halfY,z]].reverse());
  diamond(.52,.28,.22,-.449,"warmWhite");
  diamond(.52,.135,.112,-.455,bay%5===2?"honeyGlaze":"deepGlaze");
}

// Octagonal lantern over a green pyramidal crown, visible from the high walk.
const tower=plan.blocks.find(block=>block.id==="lantern-tower");
const {x:tx,z:tz,h:th}=tower;
for(const side of [-1,1]) {
  box(skyline,"jade",tx,th-1.76,tz+side*2.035,3.62,.85,.09);
  box(skyline,"jade",tx+side*2.035,th-1.76,tz,.09,.85,3.62);
  for(let k=-1;k<=1;k++) {
    box(skyline,"ivory",tx+k,th-1.76,tz+side*2.09,.26,.55,.035);
    box(skyline,"ivory",tx+side*2.09,th-1.76,tz+k,.035,.55,.26);
  }
}
box(skyline,"lime",tx,14.24,tz,4.3,.41,4.3);
box(skyline,"rose",tx,15.04,tz,2.25,1.2,2.25);
for(let i=0;i<8;i++) {
  const ring=(step,y,r)=>[tx+r*Math.cos(step*Math.PI/4),y,tz+r*Math.sin(step*Math.PI/4)];
  face(skyline,i%2?"jade":"ink",[ring(i,15.64,1.8),ring(i,16.95,.46),ring(i+1,16.95,.46),ring(i+1,15.64,1.8)]);
  strut(skyline,"brass",ring(i,16.95,.46),ring(i,17.89,.36),.11);
  face(skyline,"copper",[ring(i,17.89,.47),[tx,18.6,tz],ring(i+1,17.89,.47)]);
}
for(let layer=0;layer<2;layer++) {
  const peaks=layer===0?[3,7,5,10,9,13,8,10,3]:[4,11,8,16,13,18,15,12,7];
  const farZ=layer===0?46:65, spread=layer===0?10:14;
  for(let i=0;i<peaks.length-1;i++) {
    const left=(i-4)*spread, right=left+spread;
    face(skyline,layer===0?"horizon":"farRidge",[[left,-1,farZ],[left,peaks[i],farZ],[right,peaks[i+1],farZ],[right,-1,farZ]]);
  }
}
const house=furnishRiad(plan.walkSurfaces.filter(isHomeSurface),pottery);
const meshes=[streets,buildings,market,gallery,shade,skyline,house,makeDyeCourt(plan,pottery),
  buildLoomHouse(plan),buildLoomFittings()];
const cityWithoutStreetDetail =applyDistrict({
  explorePlace:{name:"Indigo Dye Court", x:25, z:-17.2, yaw:Math.atan2(-2.5,8.9)},
  materials:{...materials,...homeMaterials,...dyeMaterials,...loomFittingsMaterials}, meshes, instances:meshes.map(part=>instance(part.id,0,0,0)),
  surfaceAtlas:{url:new URL("./route-finishes.png",import.meta.url).href},
  lighting:{direction:sunlight,color:"#ffdda6",ambient:"#ebd4ca"}
},layout);

export const worldScene = withCityStreetDetail(loomWayfinding(cityWithoutStreetDetail), "marrakesh");
