// Kestrel Cableway · UX/UI 02 · signed drawing 2026-12-11 09:40:12 UTC.
import plan from "../../maps/kestrel-cableway.json" with {type:"json"};
import {box, face, instance, mesh} from "../../depot/geometry.js";
import {winchHall} from "./station.js";
import {windingGear} from "./machinery.js";
import {southSill} from "./south-sill.js";

const materials={};
function finish(colors,kind,cell,metres,strength,roughness,specular){
  for (const [id,color] of Object.entries(colors))
    materials[id]={color,surface:{kind,cell,metres,strength,roughness,specular}};
}
finish({chalk:"#e0d5bd",formJoint:"#b4a995",footing:"#afa797",flint:"#c7bdab",lintel:"#d0c3ab",
  limeWear:"#c6b99e",sill:"#aca58f",slab:"#c3bba8",slabCool:"#b4af9f"},"limestone",0,2.22,.50,.91,.10);
finish({timber:"#4e4031",heartwood:"#71563c",soffit:"#675746",agedOak:"#a18c6e",greyOak:"#ae9c82"},
  "limestone",1,1.58,.48,.86,.12);
finish({cinnabar:"#ce482c",rimLight:"#f08351",rimShade:"#883e32",oxide:"#77523f",
  pin:"#a39c87",iron:"#554f43",cable:"#42423a",rope:"#797462",zinc:"#737971",zincLip:"#9b9b88",carrierWear:"#e9dcc0"},
  "brushed-metal",2,1.24,.69,.46,.47);
finish({scree:"#c9b99d",gravel:"#bead91",rubble:"#ac977e",ledge:"#a38b71",
  shale:"#b6a086",dust:"#d1c0a4",dryGrass:"#c1aa78"},"limestone",3,2.27,.50,.91,.07);
finish({sillGneiss:"#737e7f",sillSmoke:"#80898a",sillSilver:"#8b9391",sillLichen:"#858b80",
  sillGrey:"#798482",sillEdge:"#606c6c",sillJoint:"#585e59",sillWorn:"#c5c6b5",sillRub:"#a5aaa0"},
  "limestone",0,1.67,.58,.77,.13);

function paving(model,material,left,right,near,far,y) {
  face(model,material,[[left,y,near],[left,y,far],[right,y,far],[right,y,near]]);
}

function escarpment(model,cx,cz,radius,height,rotation) {
  const contours=[],count=18;
  for(const [scale,level] of [[1,0],[.93,.22],[.88,.24],[.80,.61],[.70,.64],[.60,.95]]){
    const ring=[];
    for(let i=0;i<count;i++){
      const a=i*2*Math.PI/count+rotation,flute=1+.09*Math.sin(7*a)+.18*Math.cos(3*a+.6);
      ring.push([cx+radius*scale*flute*Math.cos(a),height*(level-.075+.045*Math.cos(3*a)),
        cz+radius*.66*scale*flute*Math.sin(a)]);
    }
    contours.push(ring);
  }
  for(let j=1;j<contours.length;j++)for(let i=0;i<count;i++){
    const k=(i+1)%count;
    face(model,["","ledge","dust","shale","dust","ledge"][j],
      [contours[j-1][i],contours[j][i],contours[j][k],contours[j-1][k]]);
  }
  for(let i=0;i<count;i++)face(model,"shale",[[cx,height*.93,cz],contours.at(-1)[(i+1)%count],contours.at(-1)[i]]);
}

function stationYard(halfSize) {
  const yard=mesh("kestrel-cliff-and-yard");
  paving(yard,"scree",-halfSize,halfSize,-halfSize,halfSize,-.070);
  paving(yard,"gravel",-11.2,12.2,-12.5,10.5,-.048);
  paving(yard,"slabCool",-9.22,9.23,-8.26,8.23,-.026);
  for(let z=-8;z<8;z+=4)for(let x=-9;x<9;x+=3){
    paving(yard,(x+z)%5===0?"slabCool":"slab",x+.012,x+2.984,z+.015,z+3.982,-.012);
  }
  for(const z of [1.01,2.35,3.68]){
    paving(yard,"slab",9.2,11.46,z,z+1.306,-.008);
  }
  // Shale terraces descend outside the travel boundary. Between them, small
  // ledges catch the light rather than competing with the red headgear.
  for(let i=0;i<16;i++){
    const z=-58+i*7, bend=-50.5+1.7*Math.sin(i*1.7), next=-50.5+1.7*Math.sin((i+1)*1.7);
    const high=1.8+1.5*Math.sin(i*.76), highNext=1.8+1.5*Math.sin((i+1)*.76);
    for(let layer=0;layer<3;layer++){
      const k=layer*.80;
      face(yard,layer%2?"ledge":"shale",[[bend-k,high-k,z],[next-k,highNext-k,z+7],
        [next-k-1.25,highNext-k-.75,z+7],[bend-k-1.25,high-k-.75,z]]);
    }
    face(yard,"dust",[[bend-5,high+.36,z],[next-5,highNext+.36,z+7],
      [next,highNext,z+7],[bend,high,z]]);
  }
  escarpment(yard,-37,64,19,12,.4);
  escarpment(yard,-58,49,13,9,.8);
  escarpment(yard,31,68,21,6,.12);
  escarpment(yard,66,-23,14,10,.68);
  // Sparse scours run with the wind; the route itself stays clear and level.
  let seed=171421;
  function sample(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;}
  for(let i=0;i<370;i++){
    const x=(sample()-.5)*94,z=(sample()-.5)*94;
    if(Math.abs(x)<9.6&&Math.abs(z)<8.7)continue;
    const size=.04+sample()*.26,y=-.042+sample()*.008;
    face(yard,i%4?"rubble":"dust",[[x,y,z],[x+size*.25,y,z+size*.40],
      [x+size*2.7,y,z+size*.54],[x+size*.9,y,z+.04*size]]);
    if(i%8===0 && (Math.abs(z)>13||Math.abs(x)>17)) {
      for(let j=0;j<5;j++){
        const length=.22+sample()*.50, dx=sample()*.24;
        face(yard,"dryGrass",[[x+dx,y,z+j*.028],[x+dx+length,y+length*.66,z+.19+j*.034],
          [x+dx+.032,y,z+j*.028]]);
      }
    }
  }
  // The yard drainage rake and bolted guide plates sit flush with both approaches.
  for(let i=0;i<13;i++)box(yard,"iron",-5.44,.006,-9.8+i*.117,.42,.012,.033);
  for(let i=0;i<10;i++)box(yard,"iron",10.1+i*.125,.006,5.39,.044,.012,.43);
  return yard;
}

const meshes=[stationYard(plan.halfSize),winchHall(plan),...windingGear(plan),
  southSill(plan.doors.find(door=>door.id==="south-entry"))];
export const worldScene={
  materials,meshes,instances:meshes.map(model=>instance(model.id,0,0,0)),
  skylineUrl:new URL("./skyline.webp",import.meta.url).href,
  surfaceAtlas:{url:new URL("./surfaces.webp",import.meta.url).href},
  lighting:{direction:[-.52,.69,-.505],color:"#ffe2b0",ambient:"#d3dad9"}
};
