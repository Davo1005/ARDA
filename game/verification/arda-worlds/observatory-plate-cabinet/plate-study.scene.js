// Study module for the field cabinet north of the instrument service house.
import {worldScene as observatory} from "/assets/worlds/observatory/scene.js?base";
import {box,face,instance,mesh,strut} from "/assets/depot/geometry.js";

const finish={
  plateCase:"#506669",plateEdge:"#a6b7b1",plateSeal:"#2d4046",plateGlass:"#233747",
  plateSilver:"#f2e7c6",plateFaint:"#9eafb1",plateBrass:"#c69b59",plateSnow:"#e0e9e5",
  plateWood:"#825f45",platePaper:"#d8c8a3"
};
const centerX=-6.25, planeZ=6.05, plateY=1.55;
const fixedStars=[
  [-.75,.67,.021],[-.36,.82,.013],[-.15,.38,.028],[.27,.66,.017],[.74,.77,.025],
  [-.83,.14,.032],[-.48,.22,.016],[-.30,-.14,.025],[.12,.25,.015],[.74,.14,.022],
  [-.76,-.58,.018],[-.40,-.70,.029],[.00,-.47,.016],[.38,-.62,.023],[.81,-.38,.013]
];

// The left-hand comparator accepts either exposure in the same registered frame.
export function plateComparisonScene(firstExposure) {
  if (firstExposure!==1 && firstExposure!==2) throw new RangeError("Choose photographic exposure I or II.");
  const cabinet=mesh("observatory-blink-plate-study");
  function silverImage(material,x,y,r) {
    // Front faces point toward the observer in the south aisle.
    const vertices=Array.from({length:10},(_,i)=>{
      const angle=-i*Math.PI/5;
      return [x+r*Math.cos(angle),y+r*Math.sin(angle),planeZ-.015];
    });
    face(cabinet,material,vertices);
  }

  function plate(cx,epoch,exposure=epoch) {
    box(cabinet,"plateCase",cx,plateY,planeZ+.15,1.76,1.76,.18);
    box(cabinet,"plateSeal",cx,plateY,planeZ+.060,1.61,1.61,.075);
    box(cabinet,"plateGlass",cx,plateY,planeZ+.009,1.50,1.50,.019);
    for(const [x,y,radius] of fixedStars) {
      silverImage(radius<.019 ? "plateFaint":"plateSilver",cx+x*.71,plateY+y*.71,radius);
    }
    const drift=exposure===1 ? [.27,-.03] : [.52,-.15];
    silverImage("plateSilver",cx+drift[0]*.71,plateY+drift[1]*.71,.026);
    for(const s of [-1,1]){
      for(const t of [-1,1]){
        strut(cabinet,"plateBrass",[cx+s*.60,plateY+t*.68,planeZ-.019],[cx+s*.68,plateY+t*.68,planeZ-.019],.012);
        strut(cabinet,"plateBrass",[cx+s*.68,plateY+t*.60,planeZ-.019],[cx+s*.68,plateY+t*.68,planeZ-.019],.012);
      }
    }
    box(cabinet,"plateWood",cx,.54,planeZ+.045,.5,.12,.10);
    for(let n=0;n<epoch;n++)box(cabinet,"platePaper",cx+(n-(epoch-1)/2)*.07,.54,planeZ-.010,.018,.082,.015);
  }

  box(cabinet,"plateEdge",centerX,.09,6.28,4.45,.18,.73);
  for(const s of [-1,1]){
    box(cabinet,"plateCase",centerX+s*1.91,.85,6.30,.13,1.47,.30);
    box(cabinet,"plateWood",centerX+s*1.91,.14,6.3,.29,.22,.45);
  }
  box(cabinet,"plateEdge",centerX,1.45,6.4,4.26,2.12,.19);
  box(cabinet,"plateCase",centerX,2.55,6.25,4.50,.12,.65);
  box(cabinet,"plateSnow",centerX,2.627,6.26,4.45,.045,.61);
  plate(centerX-1.02,1,firstExposure);
  plate(centerX+1.02,2);
  return {...observatory,
    materials:{...observatory.materials,...Object.fromEntries(Object.entries(finish).map(([k,color])=>[k,{color}]))},
    meshes:[...observatory.meshes,cabinet],instances:[...observatory.instances,instance(cabinet.id,0,0,0)]};
}

export const worldScene=plateComparisonScene(1);
