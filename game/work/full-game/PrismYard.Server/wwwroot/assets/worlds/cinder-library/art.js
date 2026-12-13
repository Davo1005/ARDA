import {box, face, instance, mesh, strut} from "../../depot/geometry.js";
import plan from "../../maps/cinder-library.json" with {type:"json"};

// GAME-LEGAL-03 · UX/UI 04, Prism Yard. The cases, folio, vault, courtyard
// and palette are original procedural artwork. Only the project's geometry
// primitives and instance format are reused. Distances below are metres.
const palette = {
  clChar: "#383a3e", clIron: "#56585a", clAsh: "#92918b",
  clPaper: "#e7d8b5", clVellum: "#f6e7c8", clOchre: "#c39a57",
  clClay: "#b57657", clBrick: "#9c5e4a", clPlaster: "#ccba9f",
  clSage: "#76877a", clGreen: "#4c6864", clCloth: "#80575a",
  clOak: "#90705a", clStone: "#c3b9a6", clShadow: "#68686a"
};
const materials = Object.fromEntries(Object.entries(palette).map(([name,color]) => [name,{color}]));
const entryDoor=plan.doors.find(door=>door.id==="entry");
const courtyardDoor=plan.doors.find(door=>door.id==="courtyard-exit");
const readingTurn=plan.rooms.find(room=>room.id==="reading-hall");
const courtyard=plan.rooms.find(room=>room.id==="open-courtyard");

// The local front of a bookcase is +Z. Each case is fixed to a solid wall;
// the shallow reading ledge doubles as a display for an open volume.
const bookcase = mesh("cl-reading-bay");
box(bookcase,"clOak",0,1.66,0,2.58,3.16,.12);
box(bookcase,"clPlaster",0,.95,.075,2.43,1.40,.07);
for (const x of [-1.25,1.25]) {
  box(bookcase,"clChar",x,1.63,.09,.09,3.22,.23);
}
for (const y of [.24,1.48,2.08,2.68,3.20]) {
  box(bookcase,"clIron",0,y,.13,2.58,.085,.28);
}
const bindings = ["clBrick","clGreen","clPaper","clOak","clCloth","clAsh"];
for (let row=0; row<3; row++) {
  let x=-1.17;
  for (let n=0; n<11; n++) {
    const w=.12+.024*((3*n+row)%5);
    const h=.28+.036*((5*n+2*row)%6);
    const bottom=1.53+.60*row;
    box(bookcase,bindings[(n+2*row)%bindings.length],x+w/2,bottom+h/2,.142,w,h,.14);
    if (n%3===0) box(bookcase,"clOchre",x+w/2,bottom+h*.72,.215,w*.72,.029,.014);
    x+=w+.018;
  }
}
box(bookcase,"clOak",0,.96,.18,2.48,.10,.43);
for (const side of [-1,1]) {
  face(bookcase,"clVellum",[[0,1.06,.12],[side*.37,1.09,.10],
    [side*.41,1.09,.37],[0,1.05,.40]]);
}

const vault = mesh("cl-lantern-vault");
// A shallow barrel roof with a bright ridge lantern identifies the reading hall.
// Shelves and door signs sit below the springing line.
const ribs = [[-12.06,4.16],[-10,4.87],[-7.3,5.40],[-3.5,5.70],
  [-.5,5.70],[3.3,5.40],[6,4.87],[8.06,4.16]];
for (let i=1; i<ribs.length; i++) {
  const [a,ay]=ribs[i-1], [b,by]=ribs[i];
  for (let bay=0; bay<5; bay++) {
    const z=-10+4*bay;
    const lining = i===4 ? "clVellum" : (bay%2 ? "clPlaster" : "clPaper");
    face(vault,lining,[[a,ay,z],[b,by,z],[b,by,z+4],[a,ay,z+4]]);
  }
  for (const z of [-9.88,-6,-2,2,6,9.88]) {
    strut(vault,"clIron",[a,ay-.06,z],[b,by-.06,z],.13,.12);
  }
}
for (const x of [-3.5,-.5]) box(vault,"clOchre",x,5.64,0,.075,.10,20);

const portal = mesh("cl-courtyard-folio");
// The open folio presents a different silhouette from the square entrance.
// It is double-sided so a player can also recognise the doorway from the court.
function folio(x) {
  const spine=[x,3.44,4];
  for (const s of [-1,1]) {
    const page=[[x,3.44,4],[x,3.70,4+s*.55],[x,3.72,4+s*1.04],
      [x,4.23,4+s*1.04],[x,4.20,4+s*.55],[x,3.98,4]];
    face(portal,"clVellum",page);
    strut(portal,"clChar",spine,page[1],.08);
    strut(portal,"clChar",page[1],page[2],.08);
    strut(portal,"clOchre",page[2],page[3],.085);
    strut(portal,"clOchre",page[3],page[4],.065);
    strut(portal,"clOchre",page[4],page[5],.065);
  }
}
folio(7.68);
folio(8.33);
for (const z of [1.72,6.28]) {
  box(portal,"clChar",8,1.73,z,.61,3.46,.20);
  box(portal,"clOchre",8,1.73,z,.65,3.46,.065);
}
// The pergola projects out into daylight. Its brackets are entirely overhead.
for (const z of [.45,2.20,4,5.80,7.55]) {
  strut(portal,"clIron",[8.18,4.54,z],[12.18,3.73,z],.14);
  strut(portal,"clClay",[8.18,3.73,z],[12.18,3.73,z],.13);
}
for (const x of [8.7,9.5,10.3,11.1,11.9]) {
  box(portal,"clOak",x,3.77,4,.17,.10,7.42);
}

const grounds = mesh("cl-aisle-and-court");
function slab(mat,x0,x1,z0,z1,y) {
  face(grounds,mat,[[x0,y,z0],[x0,y,z1],[x1,y,z1],[x1,y,z0]]);
}
// A continuous runner takes the 90-degree bend from the south door to the court.
slab("clGreen",entryDoor.x-1.04,entryDoor.x+1.04,entryDoor.z-.17,readingTurn.z+1.04,.012);
slab("clGreen",readingTurn.x+1.04,courtyardDoor.x+.18,courtyardDoor.z-1.04,courtyardDoor.z+1.04,.012);
for (const x of [-6.91,-5.17]) {
  slab("clPaper",x,x+.08,-10.15,x<-6?4.91:3.09,.019);
}
slab("clPaper",-6.91,8.18,4.83,4.91,.019);
slab("clPaper",-5.17,8.18,3.09,3.17,.019);
slab("clStone",8.18,23,-3.6,11.6,-.018);
for (const z of [-2.65,-.8,1.05,2.9,4.75,6.6,8.45,10.3]) {
  slab("clAsh",8.19,23,z,z+.045,-.009);
}
for (const x of [10,12,14,16,18,20,22]) slab("clAsh",x,x+.045,-3.59,11.59,-.008);
for (const z of [2.96,4.91]) slab("clBrick",8.18,15.2,z,z+.12,.003);
// A ground-level compass of folded pages marks the court destination at (16,4).
const {x:courtX,z:courtZ}=courtyard;
for (let i=0; i<12; i++) {
  const a=i*Math.PI/6, b=(i+1)*Math.PI/6, mid=(a+b)/2;
  const at=(angle,r)=>[courtX+r*Math.cos(angle),.009,courtZ+r*Math.sin(angle)];
  face(grounds,i%2?"clClay":"clPaper",[at(mid,.43),at(a,1.14),at(mid,1.76),at(b,1.14)]);
}
for (const z of [-2.80,10.80]) {
  slab("clBrick",9.0,22.1,z-.63,z+.63,-.004);
  slab("clSage",9.2,21.9,z-.45,z+.45,.005);
  for (let i=0;i<16;i++) {
    const x=9.52+.77*i;
    face(grounds,"clGreen",[[x-.26,.013,z-.23],[x,.19,z+.02],
      [x+.26,.035,z+.25],[x+.10,.013,z-.09]]);
  }
}

const shelfPositions = [
  ...[-6.45,-2.95,.55,4.05,7.55].map(z=>[-11.74,z,Math.PI/2]),
  ...[-9.1,-5.6,-2.1,1.4,4.9].map(x=>[x,9.74,Math.PI]),
  ...[-6.1,-2.55].map(z=>[7.74,z,-Math.PI/2])
];
const stationary=[vault,grounds];
export const authoredArt = {
  materials,
  meshes:[bookcase,portal,...stationary],
  instances:[...shelfPositions.map(([x,z,yaw])=>instance(bookcase.id,x,0,z,yaw)),
    instance(portal.id,courtyardDoor.x-8,courtyardDoor.height-3.2,courtyardDoor.z-4),
    ...stationary.map(model=>instance(model.id,0,0,0))]
};
