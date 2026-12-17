import {box, face, mesh, strut} from "../../depot/geometry.js";

const eave = 4.66, ridge = 5.94;
// A hipped south apron drops away from the wheel centres as seen by Cyan.
const roofY = (x,z) => eave+(ridge-eave)*Math.max(0,Math.min(1-Math.abs(x)/9.44,(z+8.46)/5.1));

function wallShell(model, wall) {
  const {x,z,w,h,d} = wall;
  const horizontal=w>d;
  box(model,"chalk",x,h/2,z,w,h,d);
  const band = (material,y,height,lift) =>
    box(model,material,x,y,z,w+(horizontal?0:lift),height,d+(horizontal?lift:0));
  band("footing",.26,.52,.04);
  band("flint",.55,.07,.06);
  band("lintel",4.45,.25,.10);
  const length=horizontal?w:d, along=horizontal?x:z;
  for(let offset=-length/2+1.03;offset<length/2-.04;offset+=2.28) {
    const pos=along+offset;
    box(model,"formJoint",horizontal?pos:x,2.48,horizontal?z:pos,
      horizontal?.024:w+.015,3.84,horizontal?d+.015:.024);
    for(const y of [1.24,3.57]) {
      box(model,"footing",horizontal?pos+.13:x,y,horizontal?z:pos+.13,
        horizontal?.048:w+.023,.048,horizontal?d+.023:.048);
    }
  }
  const sign=horizontal?Math.sign(z):Math.sign(x);
  const onWall=(alongOffset,y)=>[horizontal?x+alongOffset:x+sign*(w/2+.012),y,
    horizontal?z+sign*(d/2+.012):z+alongOffset];
  for(let i=0;i<Math.floor(length*1.7);i++){
    const f=(Math.sin((i+17+length)*52.36)*241.02)%1;
    const s=(i+.43)/Math.floor(length*1.7)*length-length/2;
    const y=.61+Math.abs(f)*.48+(i%5===0?2.27:0), r=.09+.20*Math.abs(f);
    const polygon=[[s-r,y+.06],[s-.57*r,y+.10],[s+.09*r,y+.07],[s+.64*r,y+.095],
      [s+r,y],[s+.20*r,y-.04],[s-.47*r,y-.032]].map(([a,b])=>onWall(a,b));
    face(model,i%4?"limeWear":"footing",polygon);
  }
}

function portal(model, door) {
  const acrossX=door.axis==="x", sign=acrossX?-1:1;
  function part(material,offset,height,out,width,tall,depth) {
    box(model,material,door.x+(acrossX?offset:out*sign),height,
      door.z+(acrossX?out*sign:offset),acrossX?width:depth,tall,acrossX?depth:width);
  }
  // The inner jamb faces coincide with the collision opening, including through the reveal.
  const h=door.height;
  part("chalk",0,(4.6+h)/2,0,door.width,4.6-h,.4);
  part("flint",0,h+.21,.16,door.width+.72,.42,.77);
  part("soffit",0,h+.075,.16,door.width,.15,.78);
  part("pin",0,h+.50,.21,door.width+.87,.085,.86);
  for(const side of [-1,1]){
    part("lintel",side*(door.width/2+.17),h/2,.10,.34,h,.65);
    part("flint",side*(door.width/2+.055),h/2,-.153,.11,h,.18);
    part("rimShade",side*(door.width/2+.20),1.12,.453,.12,.65,.03);
    part("rimLight",side*(door.width/2+.20),1.40,.455,.12,.08,.036);
    // Door leaves rest against the outside wall. Diagonal bracing distinguishes
    // the broad timber planes from the light mineral reveal at the opening.
    for(let plank=0;plank<6;plank++){
      const offset=side*(door.width/2+.47+plank*.302);
      part(plank%3===1?"agedOak":"greyOak",offset,1.63,.275,.29,3.18,.11);
    }
    const jambEdge=side*(door.width/2+.36), farEdge=side*(door.width/2+2.10);
    const point=(offset,y)=>[door.x+(acrossX?offset:.352*sign),y,
      door.z+(acrossX?.352*sign:offset)];
    strut(model,"agedOak",point(jambEdge,.22),point(farEdge,3.03),.12,.08);
    for(const y of [.46,2.86])part("iron",(jambEdge+farEdge)/2,y,.354,1.79,.09,.06);
  }
  part("sill",0,.008,.27,door.width,.016,1.10);
}

function truss(model,z) {
  const lower=4.03, tie=4.37;
  strut(model,"timber",[-8.87,lower,z],[8.87,lower,z],.24,.26);
  for(const side of [-1,1]) {
    strut(model,"timber",[side*8.91,tie,z],[0,roofY(0,z)-.19,z],.23,.26);
    strut(model,"heartwood",[side*6.5,lower+.04,z],[side*3.9,roofY(3.9,z)-.25,z],.16,.19);
    strut(model,"timber",[side*3.9,roofY(3.9,z)-.25,z],[0,lower+.07,z],.16,.19);
    strut(model,"iron",[side*3.9,lower,z],[side*3.9,roofY(3.9,z)-.25,z],.055);
    box(model,"oxide",side*8.58,lower,z,.50,.31,.28);
  }
  strut(model,"heartwood",[0,lower,z],[0,roofY(0,z)-.18,z],.17,.20);
}

function roof(model) {
  for(const [x0,x1,z0,z1] of [
    [-9.44,0,-8.46,-3.54],[-9.44,0,-3.54,8.45],[0,9.44,-8.46,-3.54],[0,9.44,1.22,8.45],
    [7.15,9.44,-3.54,1.22]
  ]) {
    const p=(x,z,lift=0)=>[x,roofY(x,z)+lift,z];
    for(let za=z0;za<z1;za+=1){
      const zb=Math.min(za+1,z1);
      for(let xa=x0;xa<x1;xa+=2){
        const xb=Math.min(xa+2,x1);
        face(model,"soffit",[p(xa,za,-.11),p(xb,za,-.11),p(xb,zb,-.11),p(xa,zb,-.11)]);
        face(model,"zinc",[p(xa,za),p(xa,zb),p(xb,zb),p(xb,za)]);
        strut(model,"zincLip",p(xa,za,.01),p(xb,za,.01),.038,.046);
      }
    }
    for(const z of [z0,z1])strut(model,"iron",p(x0,z,-.045),p(x1,z,-.045),.13,.14);
  }
  for(const z of [-8,8]){
    face(model,"lintel",[[-9.14,4.58,z],[9.14,4.58,z],[0,roofY(0,z)-.08,z]]);
    const outside=z+Math.sign(z)*.21;
    for(const side of [-1,1]){
      strut(model,"heartwood",[0,roofY(0,z)-.03,outside],[9.21*side,4.64,outside],.16,.15);
    }
  }
}

export function winchHall(plan) {
  const hall=mesh("kestrel-winch-hall");
  for(const wall of plan.blocks.filter(w=>w.kind==="wall" && !w.id.startsWith("inspection-")))wallShell(hall,wall);
  for(const door of plan.doors.filter(d=>d.id==="south-entry"||d.id==="east-exit"))portal(hall,door);
  for(const z of [-6.7,1.7,6.52])truss(hall,z);
  roof(hall);
  // The south façade carries a small louvred ventilation bank beside the entrance.
  box(hall,"soffit",4.67,2.67,-8.245,3.25,1.16,.08);
  for(let i=0;i<4;i++)box(hall,"zinc",4.67,2.25+i*.245,-8.31,3.14,.085,.15);
  for(const x of [3.10,4.67,6.24])box(hall,"iron",x,2.67,-8.34,.065,1.17,.12);
  // A shallow wall bench, tool hangers and exposed rope guides break the back wall silhouette.
  box(hall,"timber",-1.8,1.04,7.71,6.2,.20,.45);
  for(const x of [-4.48,.92])box(hall,"iron",x,.50,7.68,.16,1,.17);
  for(const x of [-4.15,-3.38,-2.33,-1.43,-.54,.36]){
    box(hall,"pin",x,2.27,7.75,.075,.84,.065);
    box(hall,"heartwood",x+.04,2.65,7.69,.27,.13,.12);
  }
  return hall;
}
