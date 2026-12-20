import {hallLights,withGullwing} from "./gullwing.js";
import {quayRain} from "./rain.js";
import {withBreakline} from "./breakline.js";
import {tugFaces} from "./rescue-tug.js";
import {withFender} from "./fender.js";
import {withTidemark} from "./tidemark.js";
import {withSelvedge} from "./selvedge.js";
import {withCityStreetDetail} from "../city-street-details.js";
import layout from "../../maps/cape-town.json" with {type:"json"};
import {box, face, instance, mesh, solid, strut} from "../../depot/geometry.js";
import {applyCapeTownEnvironment} from "./environment.js";
import {buildSailmakersHouse} from "./sailmakers-house.js";
import {applySailmakerFurnishings} from "./sailmakers-furnishings.js";
import {applyRepairLoft} from "./repair-loft.js";
import {buildIceHouse, iceHouseMaterials} from "./ice-house.js";
import {buildIceFittings, iceFittingsMaterials} from "./ice-fittings.js";
import {createSceneLightLookup} from "../../../world-surfaces.js";

const colours = {
  granite:"#9d9992", mortar:"#777b76", paving:"#c0ada0", brick:"#a66f56",
  salt:"#f0e2c7", cornice:"#d4c8b4", shade:"#50616a", zinc:"#337477",
  timber:"#885c42", ochre:"#e2af52", rose:"#cf7877", mint:"#8eb69f",
  cobalt:"#628da8", ocean:"#4b8998", foam:"#a8c9c4", brass:"#e3b566",
  mountain:"#798492", ravine:"#677482", foothill:"#8e9994", slate:"#56666b"
};
const materials = Object.fromEntries(Object.entries(colours).map(([name,color])=>[name,{color}]));
const streets = mesh("cape-streets");
const buildings = mesh("cape-buildings");
const hillside = mesh("cape-contour-road");
const harbour = mesh("cape-harbour");

// The renderer samples cast light at vertices. A single wall or paving quad
// otherwise blends its four corners across a whole warehouse or market aisle.
function samplePanelLight(model, exposure, defaultSpacing, materialSpacing={}) {
  const faces=[];
  for(const polygon of model.faces) {
    if(polygon.indices.length!==4) { faces.push(polygon); continue; }
    const spacing=materialSpacing[polygon.material] ?? defaultSpacing;
    const [a,b,c,d]=polygon.indices.map(i=>model.vertices[i]);
    const along=b.map((n,i)=>n-a[i]), across=d.map((n,i)=>n-a[i]);
    const length=Math.hypot(...along), width=Math.hypot(...across);
    if(Math.min(length,width)<.6 || Math.max(length,width)<=spacing) {
      faces.push(polygon);
      continue;
    }
    const columns=Math.ceil(length/spacing), rows=Math.ceil(width/spacing);
    const nx=along[1]*across[2]-along[2]*across[1];
    const ny=along[2]*across[0]-along[0]*across[2];
    const nz=along[0]*across[1]-along[1]*across[0];
    const normalLength=Math.hypot(nx,ny,nz);
    if(!normalLength) { faces.push(polygon); continue; }
    const bias=.06/normalLength;
    const grid=[], light=[];
    for(let row=0;row<=rows;row++) {
      const v=row/rows;
      for(let col=0;col<=columns;col++) {
        const u=col/columns;
        const point=a.map((value,i)=>(1-v)*(value+u*along[i])+v*(d[i]+u*(c[i]-d[i])));
        grid.push(point);
        light.push(exposure(point[0]+bias*nx,point[2]+bias*nz,point[1]+bias*ny));
      }
    }
    if(light.every(value=>value===light[0])) { faces.push(polygon); continue; }
    // A uniformly lit strip interpolates exactly like one quad, regardless of its length.
    const stride=columns+1;
    const singleShade=i=>light[i]===light[i+1] && light[i]===light[i+stride] && light[i]===light[i+stride+1];
    const first=model.vertices.length;
    for(const point of grid) model.vertices.push(point);
    for(let row=0;row<rows;row++) {
      for(let col=0;col<columns;) {
        const start=row*stride+col;
        let end=start+1;
        if(singleShade(start)) {
          while(end<row*stride+columns && singleShade(end)) end++;
        }
        faces.push({material:polygon.material,indices:[first+start,first+end,first+end+stride,first+start+stride]});
        col=end-row*stride;
      }
    }
  }
  model.faces=faces;
}

function paving(model, material, x0, z0, x1, z1, y) {
  face(model,material,[[x0,y,z0],[x0,y,z1],[x1,y,z1],[x1,y,z0]]);
}

paving(streets,"granite",-23,-36,36,36,-0.025);
paving(streets,"paving",-14,-31,10,-8,-0.014);
paving(streets,"brick",-7,-8,7,8,0.008);
paving(streets,"paving",-13,9,10,15,-0.012);
paving(streets,"slate",-14,-31,-11,32,-0.007);
for (let z=-30; z<32; z+=2.5) {
  paving(streets,"mortar",-13.9,z,-11.1,z+0.055,0.003);
}

// Street gradients use the very same footprints and endpoint heights as the server.
function roadDeck(s) {
  const x0=s.x-s.width/2, x1=s.x+s.width/2, z0=s.z-s.depth/2, z1=s.z+s.depth/2;
  const corners=[[x0,z0],[x1,z0],[x1,z1],[x0,z1]];
  const top=corners.map(([x,z])=>{
    const t=s.axis==="x"?(x-x0)/s.width:(z-z0)/s.depth;
    return [x,s.startY+(s.endY-s.startY)*t,z];
  });
  face(hillside,"paving",top.slice().reverse());
  for (let i=0;i<4;i++) {
    const a=top[i], b=top[(i+1)%4];
    face(hillside,"granite",[[a[0],-.035,a[2]],[b[0],-.035,b[2]],b,a]);
  }
  if(s.startY===s.endY)return;
  // Pale drainage courses across the incline make its rise legible from either end.
  for(let i=1;i<s.depth;i+=2) {
    const z=z0+i, y=s.startY+(s.endY-s.startY)*i/s.depth;
    const dy=(s.endY-s.startY)*.09/s.depth;
    face(hillside,"cornice",[[x0+.15,y+.012,z],[x0+.15,y+dy+.012,z+.09],
      [x1-.15,y+dy+.012,z+.09],[x1-.15,y+.012,z]]);
  }
}
layout.walkSurfaces.filter(s=>!s.id?.startsWith("sailmaker-") && !s.id?.startsWith("repair-loft-")).forEach(roadDeck);

function promenadeHeight(z) {
  const s = layout.walkSurfaces.find(p=>Math.abs(z-p.z)<=p.depth/2);
  return s ? s.startY+(s.endY-s.startY)*((z-s.z)/s.depth+.5) : 0;
}

const railPosts=new Set();
function terraceRail(b) {
  const alongZ=b.d>b.w, extent=alongZ?b.d:b.w, count=Math.ceil(extent/2.5);
  const point=t=>{
    const x=b.x+(alongZ?0:t*extent), z=b.z+(alongZ?t*extent:0);
    return [x,b.id.startsWith("terrace-")?3.2:promenadeHeight(z),z];
  };
  for(let i=0;i<=count;i++) {
    const [x,y,z]=point(i/count-.5);
    const post=x.toFixed(3)+","+z.toFixed(3);
    if(!railPosts.has(post)) {
      railPosts.add(post);
      box(hillside,"slate",x,y+.51,z,.10,1.02,.10);
    }
    if(i===count)continue;
    const [nx,ny,nz]=point((i+1)/count-.5);
    for(const h of [.42,.97])strut(hillside,"zinc",[x,y+h,z],[nx,ny+h,nz],.075);
  }
}

function house(b) {
  const colour=b.id.slice("slope-house-".length);
  box(buildings,colour==="sunflower"?"ochre":colour,b.x,b.h/2,b.z,b.w,b.h,b.d);
  const front=b.x-b.w/2;
  box(buildings,"cornice",b.x,b.h-.12,b.z,b.w+.12,.24,b.d+.15);
  const level=promenadeHeight(b.z);
  for(const offset of [-1.55,1.55]) {
    box(buildings,"salt",front-.025,level+2.12,b.z+offset,.10,1.55,1.05);
    box(buildings,"shade",front-.095,level+2.12,b.z+offset,.055,1.28,.85);
    box(buildings,"cornice",front-.13,level+2.12,b.z+offset,.04,.08,.86);
  }
  box(buildings,"timber",front-.04,level+1.04,b.z,.10,2.08,.92);
}

for (const b of layout.blocks) {
  if(b.id.startsWith("sailmaker-") || b.id.startsWith("repair-loft-") || b.id.startsWith("ice-house-"))continue;
  if(b.id.startsWith("slope-house-")) {house(b);continue;}
  if(b.id.startsWith("ramp-")||b.id.startsWith("terrace-")) {terraceRail(b);continue;}
  const material=b.id.startsWith("market-")?"salt":b.id.includes("counter")||b.id==="bench-quay"?"timber":
    b.id==="clock-base"?"brick":"granite";
  box(buildings,material,b.x,b.h/2,b.z,b.w,b.h,b.d);
}

// The two openings face different streets. Their transoms begin above player head height.
box(buildings,"zinc",0,3.95,-8,4,.90,.5);
box(buildings,"zinc",7,3.95,3,.5,.90,4);

// The jambs follow the two clear edges recorded by the collision map.
function dressMarketDoor(door) {
  const south=door.axis==="x";
  function stone(material, along, height, offset, width, rise, depth) {
    box(buildings,material,
      door.x+(south?along:offset),height,door.z+(south?-offset:along),
      south?width:depth,rise,south?depth:width);
  }
  // The artist's basalt-and-clay paving already crosses the southern doorway.
  if(!south) {
    const stones=[-.5,-.34,-.10,.10,.32,.5].map(f=>f*door.width);
    for(let i=1;i<stones.length;i++) {
      const width=stones[i]-stones[i-1]-.014;
      stone(i%2?"capeArt-quayStone":"capeArt-stoneLight",(stones[i]+stones[i-1])/2,.012,0,width,.024,.74);
    }
  }
  for(const side of [-1,1]) {
    for(let course=south?1:0;course<7;course++) {
      const rise=door.height/7;
      const along=side*(door.width/2+.097);
      stone(course%3===1?"capeArt-stoneLight":"capeArt-saltPatina",along,(course+.5)*rise,0,.19,rise-.014,.54);
    }
  }
}
layout.doors.filter(d=>d.id==="quay-entry"||d.id==="street-exit").forEach(dressMarketDoor);

const eave=4.5, ridge=6.8;
for(const side of [-1,1]) {
  const x=side*7.45;
  solid(buildings,"zinc",[[0,ridge-.15,-8.4],[x,eave-.15,-8.4],[x,eave,-8.4],[0,ridge,-8.4],
    [0,ridge-.15,8.4],[x,eave-.15,8.4],[x,eave,8.4],[0,ridge,8.4]]);
  // Catch runoff at both sides of UX05's folded roof, clear of the east exit.
  box(buildings,"capeArt-roofEdge",x,eave-.09,0,.15,.13,16.85);
  // The eastern rainwater channel runs in the masonry beside the open
  // shutter. Its folded wall and clips must stay inside the sightline.
  const street=side>0, drainX=street ? 7.215 : -7.29, drainZ=street ? 7.40 : 6.70;
  const width=street ? .080 : .105;
  strut(buildings,"capeArt-dustyIron",[x,eave-.12,drainZ],[drainX,4.02,drainZ],width);
  box(buildings,"capeArt-dustyIron",drainX,2.13,drainZ,width,3.82,.105);
  for(const y of [.80,2.16,3.52])
    box(buildings,"capeArt-roofEdge",drainX,y,drainZ,street ? .081 : .122,.055,.126);
}
for(const z of [-7.7,-2,3.7,7.7]) {
  strut(buildings,"timber",[-7,4.32,z],[0,6.48,z],.13);
  strut(buildings,"timber",[0,6.48,z],[7,4.32,z],.13);
  box(buildings,"timber",0,4.38,z,14,.14,.18);
}

// Cape harbour clock tower with an octagonal lantern above its square brick stage.
const cx=-9, cz=22;
box(buildings,"salt",cx,10.45,cz,3.68,.24,3.68);
box(buildings,"salt",cx,11.95,cz,3.78,.3,3.78);
for(let i=0;i<8;i++){
  const a=i*Math.PI/4, b=(i+1)*Math.PI/4;
  const p=[cx+1.72*Math.cos(a),12.15,cz+1.72*Math.sin(a)];
  const q=[cx+1.72*Math.cos(b),12.15,cz+1.72*Math.sin(b)];
  face(buildings,"slate",[p,q,[cx,14.55,cz]]);
}
for(const side of [-1,1]) {
  const z=cz+side*1.72;
  const rim=Array.from({length:16},(_,i)=>[cx+.83*Math.cos(i*Math.PI/8),10.98+.83*Math.sin(i*Math.PI/8),z]);
  face(buildings,"salt",side>0?rim:rim.reverse());
  strut(buildings,"slate",[cx,10.98,z+side*.035],[cx,11.57,z+side*.035],.07);
  strut(buildings,"slate",[cx,10.98,z+side*.035],[cx+.38,10.82,z+side*.035],.07);
}
// From the hillside the east clock face is seen through the sailmaker's west window.
const dialX=cx+1.72;
const dial=Array.from({length:20},(_,i)=>[dialX,10.98+.83*Math.cos(i*Math.PI/10),cz+.83*Math.sin(i*Math.PI/10)]);
face(buildings,"salt",dial);
for(let i=0;i<12;i++){
  const a=i*Math.PI/6;
  strut(buildings,"slate",[dialX+.02,10.98+.66*Math.cos(a),cz+.66*Math.sin(a)],
    [dialX+.02,10.98+.77*Math.cos(a),cz+.77*Math.sin(a)],.045);
}
strut(buildings,"slate",[dialX+.035,10.98,cz],[dialX+.035,11.56,cz],.07);
strut(buildings,"slate",[dialX+.035,10.98,cz],[dialX+.035,10.82,cz+.38],.07);

paving(harbour,"ocean",-72,-47,-23.1,47,-.42);
for(let i=0;i<24;i++) {
  const x=-25-(i*13%25), z=-35+(i*17%70);
  paving(harbour,"foam",x,z,x+.09,z+1.8+i%3,-.4);
}
const meshes=[streets,buildings,hillside,harbour,buildSailmakersHouse(layout),buildIceHouse(layout),buildIceFittings()];
// Resolve the smaller shadows from stalls, benches and door jambs along the market route.
const cityWithoutStreetDetail =applyRepairLoft(applySailmakerFurnishings(applyCapeTownEnvironment({
  skylineUrl:new URL("./harbour-skyline.webp",import.meta.url).href,
  skyline360:true,
  materials:{...materials,...iceHouseMaterials,...iceFittingsMaterials},meshes,instances:meshes.map(m=>instance(m.id,0,0,0))
})),layout);
const quay = withSelvedge(withCityStreetDetail(cityWithoutStreetDetail, "cape-town"));
const harbourFront = withGullwing(withBreakline(withFender(withTidemark(quay,layout))));
export const worldScene = {...harbourFront,drawRain:quayRain(layout),viewFaces(camera,eye,context){
  const faces=harbourFront.viewFaces(camera,eye,context);
  if(context?.player?.gull && !context.active)return faces.concat(hallLights(context.player.gull));
  return context?.player?.tug && !context.active ? faces.concat(tugFaces(camera,context)) : faces;
}};
const exposure=createSceneLightLookup(worldScene);
samplePanelLight(streets,exposure,4,{brick:.85,paving:.85});
samplePanelLight(buildings,exposure,1.75);
samplePanelLight(hillside,exposure,2.4);
