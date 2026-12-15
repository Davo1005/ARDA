import {box, face, instance, mesh, strut} from "../../depot/geometry.js";
import {paintLetters} from "./painted-letters.js";

const plaque = mesh("lisbon-upper-square-direction-tiles");
const width = 2.22, height = 1.64;
const tile = "wayfindingGlaze", blue = "wayfindingIndigo", green = "wayfindingBottle";
const gold = "wayfindingHoney", clay = "wayfindingBody";

function paint(color, points, z) {
  face(plaque, color, points.map(([x,y])=>[x,y,z]));
}

function rectangle(color, l,b,r,t,z) {
  paint(color,[[l,b],[l,t],[r,t],[r,b]],z);
}

// The blue-and-white border is fired as a band of small lozenges, like the stair tiles.
box(plaque,clay,0,0,0,width,height,.09);
rectangle(blue,-1.10,-.81,1.10,.81,-.046);
rectangle(tile,-1.058,-.766,1.058,.766,-.049);
for(const y of [-.714,.714]){
  rectangle(blue,-1.02,y-.015,1.02,y+.015,-.053);
  for(let i=0;i<17;i++){
    const x=-.96+i*.12;
    paint(i%2===0?blue:gold,[[x-.039,y],[x,y+.036],[x+.039,y],[x,y-.036]],-.056);
  }
}
for(const y of [-.64,.64])for(const x of [-.985,.985]){
  paint(gold,[[x-.024,y],[x,y+.025],[x+.024,y],[x,y-.025]],-.056);
}
rectangle(blue,-.97,-.018,.97,.018,-.053);
paint(gold,[[-.054,0],[0,.046],[.054,0],[0,-.046]],-.057);

// Both faces orient the arrows in world space: west for the funicular, east for the stair.
function arrow(x,y,direction,color){
  const back=x-direction*.18,neck=x+direction*.003;
  rectangle(color,Math.min(back,neck),y-.035,Math.max(back,neck),y+.035,-.061);
  const head=[[neck,y-.106],[neck,y+.106],[x+direction*.174,y]];
  paint(color,direction===1?head:head.reverse(),-.061);
}
arrow(-.77,.31,-1,green);
arrow(.77,-.33,1,blue);
paintLetters(plaque,"ASCENSOR",.20,.223,-.060,.164,green);
paintLetters(plaque,"ESCADA",-.19,-.317,-.060,.178,blue);
paintLetters(plaque,"DA COSTURA",-.19,-.54,-.060,.117,blue);

// A little ochre car repeats the silhouette painted on the shelter's departure board.
const carY=.487;
paint(green,[[-.14,carY-.043],[-.14,carY+.085],[.145,carY+.085],[.145,carY+.003]],-.062);
for(const x of [-.111,-.025,.061])rectangle(tile,x,carY+.017,x+.055,carY+.065,-.067);
paint(gold,[[-.17,carY-.096],[-.17,carY-.069],[.168,carY-.017],[.168,carY-.044]],-.064);

export function upperSquareDirections(scene) {
  const angle=.435, halfWidth=width/2, midX=.1;
  const offset=Math.cos(angle)*halfWidth, z=30.55+Math.sin(angle)*halfWidth;
  // The cabinet projects from the sealed north frontage, across the non-walkable gap
  // beyond the upper paving. The open belvedere and the route around it stay clear.
  const cabinet=mesh("lisbon-upper-square-direction-case");
  const tip=[midX,30.55],left=[midX-2*offset,31.53],right=[midX+2*offset,31.53];
  for(const y of [4.49,6.13]){
    face(cabinet,clay,[left,tip,right].map(([x,z])=>[x,y,z]));
  }
  // Two cast brackets tie the projecting corner back to the rendered masonry.
  for(const x of [midX-.60,midX+.60]){
    strut(cabinet,"iron",[x,4.46,30.85],[x,4.46,31.51],.056);
    strut(cabinet,"iron",[x,4.46,30.85],[x,4.02,31.50],.045);
    box(cabinet,clay,x,4.20,31.51,.11,.65,.055);
  }
  return {...scene,materials:{...scene.materials,
    wayfindingGlaze:{color:"#f7efd7"},wayfindingIndigo:{color:"#234c75"},
    wayfindingBottle:{color:"#205348"},wayfindingHoney:{color:"#cc873a"},wayfindingBody:{color:"#ad7851"}
  },meshes:[...scene.meshes,plaque,cabinet],instances:[...scene.instances,
    instance(cabinet.id,0,0,0),
    instance(plaque.id,midX-offset,5.31,z,angle),
    instance(plaque.id,midX+offset,5.31,z,-angle)
  ]};
}
