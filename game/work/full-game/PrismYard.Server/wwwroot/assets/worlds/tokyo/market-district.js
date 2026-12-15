import layout from "../../maps/tokyo.json" with {type: "json"};
import {box, face, instance, mesh, strut} from "../../depot/geometry.js";
import {buildPrintHall, printHallMaterials} from "./print-hall.js";

const district = layout.district;
const hasLanternCourt = layout.rooms.some(room => room.id === "lantern-court");
const portalHeight = 2.55;

function floor(model, material, x0, z0, x1, z1, height = -.035) {
  face(model, material, [[x0,height,z0],[x0,height,z1],[x1,height,z1],[x1,height,z0]]);
}

function streetNetwork(model) {
  floor(model, "asphalt", 26, 1.35, 30, 4.65, -.04);
  floor(model, "asphalt", 30, -14, 59, 18);
  floor(model, "asphalt", 30, 18, 34, 28.7);
  // The northern cross street and the railway passage already have paving.
  for (const [x0,z0,x1,z1] of [[31,4.8,53.4,15.3],[32.8,-10.3,45.2,1.25]]) {
    floor(model, "stone", x0,z0,x1,z1, .018);
    for (let x = x0 + .65; x < x1; x += 1.2) floor(model,"joint",x,z0,x+.018,z1,.019);
    for (let z = z0 + .7; z < z1; z += 1.4) floor(model,"joint",x0,z,x1,z+.018,.019);
  }
  for (let x = 32; x < 53; x += 4) floor(model,"stripe",x,2.94,x+1.25,3.04,.023);
  for (const x of [30.4,32.6]) {
    for (let z = 19; z < 28; z += 2.4) floor(model,"stripe",x,z,x+.09,z+1.1,.005);
  }
}

function perimeter(model, wall) {
  const {x,z,w,d,h} = wall;
  const horizontal = w > d;
  const length = horizontal ? w : d;
  const count = Math.ceil(length / 2.8);
  box(model, "beamEdge", x,h-.07,z, horizontal ? w : .085,.095,horizontal ? .085 : d);
  box(model, "steel", x,.49,z,horizontal ? w : .05,.06,horizontal ? .05 : d);
  for (let index = 0; index <= count; index++) {
    const offset = length * (index / count - .5);
    box(model,"steelDark",x+(horizontal?offset:0),h/2,z+(horizontal?0:offset),.11,h,.11);
  }
}

function roomStructure(model, shop) {
  const {x0,x1,z0,z1,height,accent} = shop;
  const x = (x0+x1)/2, z = (z0+z1)/2;
  floor(model, shop.id === "tea-house" ? "wood" : "stone", x0,z0,x1,z1,.026);
  box(model,"cedarDark",x,height+.08,z,x1-x0+.9,.16,z1-z0+.9);
  const ridge = height + 1.35;
  for (const sign of [-1,1]) {
    const edge = z + sign*((z1-z0)/2+.52);
    const roof = [[x0-.48,height+.17,edge],[x1+.48,height+.17,edge],[x1+.48,ridge,z],[x0-.48,ridge,z]];
    face(model,accent,sign === 1 ? roof : roof.reverse());
    for (let r = x0; r < x1; r += .72) strut(model,"beamEdge",[r,height+.21,edge],[r,ridge+.03,z],.045,.035);
  }
  for (const side of shop.open) {
    const door = layout.doors.find(d => d.id === "market-"+shop.id+"-"+side);
    const alongX = door.axis === "x";
    const width = door.width;
    const post = shift => [door.x+(alongX ? shift : 0),door.z+(alongX ? 0 : shift)];
    for (const sign of [-1,1]) {
      const [px,pz] = post(sign*(width/2+.04));
      box(model,"cedarDark",px,portalHeight/2,pz,.15,portalHeight,.15);
    }
    box(model,"cedarDark",door.x,(height+portalHeight)/2,door.z,
      alongX?width:.24,height-portalHeight,alongX?.24:width);
    // A short split curtain and a sign sit above a player's clear eye line.
    for (let i = -1; i <= 1; i++) {
      const [px,pz] = post(i*.80);
      box(model,accent,px,2.37,pz,alongX?.77:.055,.36,alongX?.055:.77);
      box(model,"cream",px,2.38,pz,alongX?.08:.062,.17,alongX?.062:.08);
    }
    for (const sign of [-1,1]) {
      const [px,pz] = post(sign*(width/2+.37));
      box(model,"lamp",px,2.15,pz,.25,.38,.25);
      box(model,"charcoal",px,2.37,pz,.27,.06,.27);
    }
  }
}

function counters(model, item) {
  const {x,z,w,d,h} = item;
  box(model,"cedarDark",x,h/2,z,w,h,d);
  box(model,"stoneTread",x,h+.055,z,w+.12,.11,d+.12);
  for (let i = -1; i <= 1; i++) {
    if (item.id.endsWith("tea-counter")) {
      box(model,"sandClay",x,h+.22,z+i*.76,.23,.24,.23);
      box(model,"indigo",x,h+.37,z+i*.76,.25,.055,.25);
    } else if (item.id.endsWith("print-bench")) {
      box(model,"cream",x+i*.9,h+.15,z,.65,.085,.53);
      box(model,"vermilion",x+i*.9+.12,h+.202,z,.20,.018,.24);
    } else {
      box(model,"wood",x,h+.18,z+i*1.35,.85,.22,1.10);
      // Lantern Court supplies the fish and ice for the live market walk.
      if (!hasLanternCourt) for (const offset of [-.22,.22]) {
        box(model,"steel",x,h+.32,z+i*1.35+offset,.57,.09,.19);
      }
    }
  }
}

function loadingDeck(model, area) {
  const {x0,x1,rampStart,deckStart,deckEnd,rampEnd,rise} = area;
  const profile = [[rampStart,0],[deckStart,rise],[deckEnd,rise],[rampEnd,0]];
  for (let i=1; i<profile.length; i++) {
    const [near,y0] = profile[i-1], [far,y1] = profile[i];
    face(model,"stoneTread",[[x0,y0,near],[x0,y1,far],[x1,y1,far],[x1,y0,near]]);
    for (const x of [x0,x1]) {
      face(model,"steelDark",[[x,y0,near],[x,y1,far],[x,-.04,far],[x,-.04,near]]);
      strut(model,"beamEdge",[x,y0+.97,near],[x,y1+.97,far],.065,.065);
      const posts = Math.ceil((far-near)/2.5);
      for (let j=0; j<posts; j++) {
        const t = j/posts;
        box(model,"steel",x,y0+(y1-y0)*t+.48,near+(far-near)*t,.08,.96,.08);
      }
    }
  }
}

// The old north-east skyline tower now straddles a playable cross street.
// Retain its roof and upper floors and remove just the ground-level passage.
function openNorthPassage(model) {
  if (model.id !== "tokyo-rooftops") return model;
  const rebuilt = {...model,vertices:[...model.vertices],faces:[]};
  const planes = [[0,22.8,1],[0,31.2,-1],[2,29.2,1],[2,33.1,-1],[1,3.55,-1]];
  for (const polygon of model.faces) {
    let remaining = polygon.indices.map(i=>model.vertices[i]);
    if (planes.some(([axis,edge,sign])=>remaining.every(p=>(p[axis]-edge)*sign<0))) {
      rebuilt.faces.push(polygon);
      continue;
    }
    for (const [axis,edge,sign] of planes) {
      const inside=[],outside=[];
      for (let i=0; i<remaining.length; i++) {
        const a=remaining[i], b=remaining[(i+1)%remaining.length];
        const da=(a[axis]-edge)*sign, db=(b[axis]-edge)*sign;
        if (da>=0) inside.push(a);
        if (da<0) outside.push(a);
        if ((da<0 && db>0) || (da>0 && db<0)) {
          const cross=a.map((n,j)=>n+(b[j]-n)*da/(da-db));
          inside.push(cross);outside.push(cross);
        } else if (da===0 && (db<0 || (remaining[(i+remaining.length-1)%remaining.length][axis]-edge)*sign<0)) {
          outside.push(a);
        }
      }
      if (outside.length>=3) face(rebuilt,polygon.material,outside);
      remaining=inside;
      if (remaining.length<3) break;
    }
  }
  // Model the two reveals and the ceiling left by the opening in the solid tower.
  for (const z of [29.2,33.1]) {
    const sign = z<31 ? -1 : 1;
    box(rebuilt,"siding",27,1.77,z+sign*.045,6.59,3.54,.09);
    box(rebuilt,"steelDark",27,.32,z+sign*.035,6.60,.64,.09);
  }
  box(rebuilt,"steelDark",27,3.59,31.15,6.61,.09,3.92);
  for (const x of [24.1,27,29.9]) {
    box(rebuilt,"beamEdge",x,3.49,31.15,.15,.12,3.9);
    box(rebuilt,"lamp",x,3.415,31.15,.12,.025,.86);
  }
  return rebuilt;
}

export function applyMarketDistrict(scene) {
  const streets = mesh("tokyo-district-streets");
  const halls = mesh("tokyo-district-halls");
  streetNetwork(streets);
  for (const block of layout.blocks) {
    if (block.kind === "district-railing") perimeter(streets, block);
    if (block.kind === "district-counter") counters(halls, block);
    if (block.kind === "district-wall" && block.id !== "market-print-workshop-south") {
      box(halls,"plaster",block.x,block.h/2,block.z,block.w,block.h,block.d);
      box(halls,"wood",block.x,.35,block.z,block.w+.025,.70,block.d+.025);
    }
  }
  for (const shop of district.shops) roomStructure(halls,shop);
  const printHall = buildPrintHall(district.shops.find(shop=>shop.id==="print-workshop"));
  loadingDeck(streets,district.loadingDeck);
  return {...scene, materials:{...scene.materials,...printHallMaterials},
    meshes:[...scene.meshes.map(openNorthPassage),streets,halls,printHall],
    instances:[...scene.instances,instance(streets.id,0,0,0),instance(halls.id,0,0,0),instance(printHall.id,0,0,0)]};
}
