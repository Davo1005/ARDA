import {serviceRail} from "./shutterfin.js";
import {shelter} from "./shelter.js";
import {fishGatePrint, gillMaterials} from "./gillmark.js";
import {lanternSeal} from "./lantern-seal.js";
import {buildUmbrellaSpecimens, umbrellaSpecimenMaterials} from "./umbrella-specimens.js";
import {box, face, instance, mesh, strut} from "../../depot/geometry.js";

const finishes = {
  kasaLime:"#c6bb9f", kasaTimber:"#684e3b", kasaCut:"#a7835a", kasaBase:"#76776a",
  kasaTile:"#4d5c60", kasaSlate:"#7b8580", kasaStone:"#adab96", kasaPaver:"#c3bc9e",
  kasaFlag:"#39566a", kasaIvory:"#f2dfb3", kasaSeal:"#ad5843", kasaIron:"#434c4c"
};
export const umbrellaYardMaterials=Object.fromEntries(Object.entries(finishes).map(([k,color])=>[k,{color}]));

function tile(m, color, x0, x1, z0, z1, y) {
  face(m,color,[[x0,y,z0],[x0,y,z1],[x1,y,z1],[x1,y,z0]]);
}

// A split curtain carries the same umbrella emblem as the two approaches.
// Axis is the outward normal; u runs along the street elevation.
function gateMark(m, at, centre, size) {
  const [u,y]=centre;
  const p=(a,b)=>at(u+size*a,y+size*b);
  const xs=[-.5,-.35,-.17,0,.17,.35,.5];
  const brim=[0,.045,0,.05,0,.045,0];
  for(let i=0;i<6;i++)face(m,"kasaIvory",[p(0,.31),p(xs[i],brim[i]),p(xs[i+1],brim[i+1])]);
  strut(m,"kasaIvory",p(0,.026),p(0,-.245),.031*size);
  strut(m,"kasaIvory",p(0,-.245),p(-.10,-.262),.031*size);
}

function yardGate(m,door) {
  const direction=door.id.endsWith("fish-gate")?-1:1;
  const at=(u,y,v=0)=>[door.x+direction*v,y,door.z+u];
  const part=(mat,u,y,v,w,h,d)=>box(m,mat,...at(u,y,v),d,h,w);
  for(const sign of [-1,1]) {
    const u=sign*(door.width/2+.041);
    // At the south fish post the outside edge meets the wall at x 45.36.
    // Shorten only that face. The yard face and the opening stay put.
    const inset=sign<0 && direction<0 ? .0015 : 0;
    part("kasaTimber",u,1.36,-inset/2,.082,2.72,.183-inset);
    part("kasaBase",u,.095,0,.12,.19,.20);
    part("kasaCut",u,2.38,0,.14,.135,.228);
  }
  part("kasaTimber",0,2.77,0,door.width+.27,.18,.21);
  part("kasaTile",0,2.908,0,door.width+.41,.095,.35);
  for(const side of [-1,1]) {
    part("kasaCut",0,2.803,.117*side,door.width+.21,.037,.026);
    const z=side*.130;
    for(const u of [-.306,0,.306]) {
      part("kasaFlag",u,2.579,z,.285,.32,.023);
      part("kasaIvory",u,2.45,z+.021*side,.263,.018,.012);
    }
    gateMark(m,(u,y)=>at(u,y,z+.020*side),[0,2.615],.66);
  }
}

function sideScreen(m,wall) {
  const {x,z,w,d,h}=wall, alongX=w>d, length=alongX?w:d;
  const part=(mat,u,y,v,width,height,depth)=>box(m,mat,x+(alongX?u:v),y,z+(alongX?v:u),
    alongX?width:depth,height,alongX?depth:width);
  part("kasaLime",0,h/2,0,length,h,.155);
  part("kasaBase",0,.23,0,length,.46,.181);
  const count=Math.max(1,Math.ceil(length/.82));
  for(let i=0;i<count;i++) {
    const u=(i+.5)*length/count-length/2;
    part("kasaTimber",u-length/count/2+.035,h/2,0,.060,h,.174);
    part("kasaCut",u,1.03,0,length/count-.043,.068,.174);
  }
  part("kasaTimber",0,h-.115,0,length,.14,.179);
  part("kasaTile",0,h-.012,0,length+.04,.084,.231);
}

function lanePlaque(m, x, z, nx, nz, arrow, lower=0) {
  const at=(u,y,depth)=>[x+u*nz+depth*nx,y-lower,z-u*nx+depth*nz];
  function plate(col,u,y,depth,w,h,t) {
    box(m,col,...at(u,y,depth),nx?t:w,h,nx?w:t);
  }
  plate("kasaTimber",0,1.65,.021,.90,.61,.042);
  plate("kasaFlag",0,1.65,.049,.848,.553,.019);
  for(const u of [-.371,.371])for(const y of [1.421,1.875])plate("kasaCut",u,y,.064,.024,.024,.015);
  gateMark(m,(u,y)=>at(u,y,.067),[-arrow*.113,1.655],.55);
  const tail=at(arrow*.106,1.65,.07), tip=at(arrow*.308,1.65,.07);
  strut(m,"kasaIvory",tail,tip,.024);
  for(const v of [-1,1])strut(m,"kasaIvory",tip,at(arrow*.233,1.65+v*.067,.07),.026);
}

export function buildUmbrellaYardShell(walls,doors,fishWall,courtWall) {
  const m=mesh("tokyo-umbrella-yard");
  for(const wall of walls)sideScreen(m,wall);
  for(const door of doors)yardGate(m,door);
  // Flat floor over the market asphalt. Shallow ties and the staggered joints keep the walking strip legible.
  const x0=45.36,x1=52.14,z0=-13.87,z1=-9.951;
  tile(m,"kasaSlate",x0,x1,z0,z1,.027);
  for(let row=0;row<7;row++) {
    const lo=z0+.025+row*.558, hi=Math.min(z1-.017,lo+.539);
    for(let n=0;n<9;n++){
      const start=x0-.46*(row%2)+.94*n;
      const l=Math.max(x0+.020,start+.015),r=Math.min(x1-.020,start+.915);
      if(r>l)tile(m,(n+row*3)%5===0?"kasaPaver":"kasaStone",l,r,lo,hi,.030);
    }
  }
  for(const x of [45.45,52.05]) {
    tile(m,"kasaBase",x-.13,x+.13,-12.34,-10.38,.034);
    for(let z=-12.25;z< -10.42;z+=.16)tile(m,"kasaTile",x-.090,x+.090,z,z+.029,.036);
  }
  // These picture signs are mounted on the existing fish hall and court wall, away from their doors.
  if(fishWall)lanePlaque(m,fishWall.x-.50,fishWall.z-fishWall.d/2-.006,0,-1,-1);
  if(courtWall)lanePlaque(m,courtWall.x+courtWall.w/2+.012,courtWall.z+1.38,1,0,1,.65);
  return m;
}

export function withUmbrellaYard(scene,plan) {
  const room=plan.rooms?.find(r=>r.id==="umbrella-repair-yard");
  const block=id=>plan.blocks?.find(b=>b.id===id);
  const doors=["umbrella-yard-fish-gate","umbrella-yard-lantern-gate"].map(id=>plan.doors?.find(d=>d.id===id));
  const walls=["south","west-south","west-north","east-south","east-north"]
    .map(name=>block("umbrella-yard-"+name));
  if(!room || !block("umbrella-bamboo-frame") || !block("umbrella-paper-canopy")
      || walls.some(w=>!w) || doors.some(d=>!d))return scene;
  const shell=buildUmbrellaYardShell(walls,doors,block("market-fish-hall-south-right"),block("lantern-court-east-south"));
  const exhibits=buildUmbrellaSpecimens();
  const signs=[...lanternSeal(),...shelter(),fishGatePrint(doors[0])];
  const counter=block("lantern-court-counter");
  if(counter)signs.push(serviceRail(counter));
  const decorate=base=>({...base,
    materials:{...base.materials,...umbrellaYardMaterials,...umbrellaSpecimenMaterials,...gillMaterials},
    meshes:[...base.meshes,shell,exhibits,...signs],
    instances:[...base.instances,instance(shell.id,0,0,0),instance(exhibits.id,0,0,0),...signs.map(m=>instance(m.id,0,0,0))]
  });
  const yard=decorate(scene);
  if(scene.prepareBackground)yard.prepareBackground=async()=>decorate(await scene.prepareBackground());
  return yard;
}
