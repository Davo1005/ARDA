import {withDewmark} from "./dewmark.js";
import {withRill} from "./rill.js";
import {withAfterrain} from "./afterrain.js";
import {buildExchangeYard,exchangeYardMaterials} from "./exchange-yard.js";
import {buildSeedExhibits,seedExhibitMaterials} from "./seed-exhibits.js";
import {withLandmark} from "./scenic-detail.js";
import {box,face,instance,mesh,strut} from "../../depot/geometry.js";
import layout from "../../maps/rain-gardens.json" with {type:"json"};

const palette={
  loam:"#909e85",lawn:"#a0b197",gravel:"#b8b6a3",reed:"#73896c",glint:"#c7d5c2",
  water:"#88aaa4",slate:"#788f89",plaster:"#bfccbb",seedPlaster:"#d2c4a0",
  gauge:"#526c65",wood:"#a78f68",brass:"#b99b63",roof:"#8ba39b",seam:"#526f68",
  trunk:"#655e4b",treeDark:"#597768",treeLight:"#829d78",seed:"#b19068"
};
const materials=Object.fromEntries(Object.entries(palette).map(([k,color])=>[k,{color}]));
const ground=mesh("gardens-rain-court"),shell=mesh("gardens-pavilion"),details=mesh("gardens-room-details");

function paving(mat,x,z,w,d,y) {
  face(ground,mat,[[x-w/2,y,z-d/2],[x-w/2,y,z+d/2],[x+w/2,y,z+d/2],[x+w/2,y,z-d/2]]);
}
const stones=[];
function disk(mat,x,z,r,y,segments=32,inlaid=false) {
  const pts=Array.from({length:segments},(_,i)=>{
    const a=-2*Math.PI*i/segments;
    return [x+r*Math.cos(a),y,z+r*Math.sin(a)];
  });
  face(ground,mat,pts);
  if(inlaid)stones.push(ground.faces.at(-1));
}
paving("loam",0,0,112,112,-.055);
// Flush collecting grates and growing beds leave the exterior circulation traversable.
for(let strip=0;strip<8;strip++){
  paving(strip%2?"lawn":"reed",18+strip*3.25,-31,2.5,23,-.03);
  for(let z=-40;z<=-22;z+=3)paving("glint",18+strip*3.25,z,2.1,.10,-.02);
}
for(const [r,mat,y] of [[12,"slate",-.036],[11.4,"gravel",-.029],[10.6,"water",-.021],[8,"slate",-.016],[7.7,"water",-.013]]){
  disk(mat,-29,33,r,y);
}
// Flush stepping discs lead towards the catch basin. Slotted drains trace the nursery side.
for(const [routeIndex,route] of layout.exteriorRoutes.entries()){
  const basinSide=routeIndex===0,bed=basinSide?"gravel":"slate",width=3.2;
  for(let i=1;i<route.length;i++){
    const a=route[i-1],b=route[i],dx=b.x-a.x,dz=b.z-a.z;
    const length=Math.hypot(dx,dz),ux=dx/length,uz=dz/length;
    paving(bed,(a.x+b.x)/2,(a.z+b.z)/2,Math.abs(dx)||width,Math.abs(dz)||width,-.006);
    for(let t=1.8;t<length-1.5;t+=2.7){
      const x=a.x+t*ux,z=a.z+t*uz;
      if(basinSide){
        disk("slate",x,z,.64,.008,12);
        disk("glint",x,z,.48,.016,12,i===1 && t>6);
      }else{
        for(const side of [-.33,.33]){
          paving("gauge",x+side*ux,z+side*uz,ux===0?2.4:.16,uz===0?2.4:.16,.012);
        }
      }
    }
  }
  for(const bend of route.slice(1,-1)){
    paving(bed,bend.x,bend.z,width,width,.002);
    if(basinSide){
      disk("slate",bend.x,bend.z,1.22,.018);
      disk("water",bend.x,bend.z,.93,.028,32,true);
    }else{
      for(const offset of [-.65,0,.65])paving("glint",bend.x+offset,bend.z,.20,1.95,.022);
    }
  }
}
const gardenSpine=layout.exteriorRoutes[0];
for(const [p,id] of [[gardenSpine[0],"entry"],[gardenSpine.at(-1),"exit"]]){
  const door=layout.doors.find(d=>d.id===id);
  paving("gravel",(p.x+door.x)/2,(p.z+door.z)/2,
    Math.abs(door.x-p.x)||door.width,Math.abs(door.z-p.z)||door.width,.004);
  if(id==="entry"){
    // The two uprights echo the west jambs in the approach pavement.
    for(const z of [-1,1])paving("gauge",(p.x+door.x)/2,door.z+z,2.4,.18,.028);
  }else{
    for(const z of [-.55,0,.55])paving("wood",door.x,(p.z+door.z)/2+z,2.7,.18,.028);
  }
}
for(const sign of [-1,1]){
  box(ground,"slate",sign*56.18,.19,0,.36,.38,112.7);
  box(ground,"slate",0,.19,sign*56.18,112,.38,.36);
}

for(const b of layout.blocks){
  if(b.kind!=="wall" && b.kind!=="partition")continue;
  const mat=b.x>1?"seedPlaster":"plaster";
  box(shell,mat,b.x,b.h/2,b.z,b.w,b.h,b.d);
  box(shell,"slate",b.x,.20,b.z,b.w+.022,.40,b.d+.022);
  box(shell,"wood",b.x,3.40,b.z,b.w+.036,.16,b.d+.036);
}
for(const d of layout.doors){
  const w=d.axis==="x"?d.width:.5,depth=d.axis==="z"?d.width:.5;
  box(shell,"gauge",d.x,(3.6+d.height)/2,d.z,w,3.6-d.height,depth);
}
for(const x of [-7,7]){
  box(shell,x<0?"slate":"gravel",x,-.026,0,13.75,.052,15.75);
  // Paired sloping roof planes drain into a central high-level collection channel.
  for(const side of [-1,1]){
    const edge=x+side*7;
    face(shell,"roof",[[x,3.95,-8.4],[edge,5.12,-8.4],[edge,5.12,8.4],[x,3.95,8.4]]);
    for(let z=-8;z<=8;z+=4)strut(shell,"seam",[x,3.93,z],[edge,5.10,z],.10);
  }
  box(shell,"brass",x,3.85,0,.32,.22,17.2);
}
// Gauge marks above the clear sight band; the seed room uses timber vault ribs instead.
for(let i=0;i<13;i++)box(details,"gauge",-13+i,2.78,-7.72,.075,i%3===0?.55:.24,.07);
for(let x=2;x<14;x+=2.5){
  strut(details,"wood",[x,3.05,-7.55],[x,3.7,-6.4],.15);
  strut(details,"wood",[x,3.05,7.55],[x,3.7,6.4],.15);
}
for(const z of [-5.2,-.8]){
  strut(details,"gauge",[-14.23,2.85,z],[-14.38,4.8,z+(-3-z)*.73],.19);
}
box(details,"wood",8,3.39,8.63,5.1,.24,1.3);
for(const x of [5.7,10.3])box(details,"brass",x,3.61,8.68,.16,.24,1.5);
// The collecting hopper rises above the basin-side corner. The nursery walk follows the
// timber shade fins to the canopy. Both landmarks are carried by the building walls.
const hopperX=-13.6, hopperZ=7.4;
for(let i=0;i<12;i++){
  const rim=(index,r,y)=>[hopperX+r*Math.cos(index*Math.PI/6),y,hopperZ+r*Math.sin(index*Math.PI/6)];
  face(details,"brass",[rim(i,.23,4.75),rim(i,1.16,5.55),rim(i+1,1.16,5.55),rim(i+1,.23,4.75)]);
}
box(details,"gauge",hopperX,4.31,hopperZ,.34,.94,.34);
for(let fin=0;fin<5;fin++){
  const x=10.7+fin*.72;
  strut(details,"wood",[x,3.42,7.85],[x,4.2,9.07],.13,.23);
}

const tree=mesh("gardens-willow");
box(tree,"trunk",0,2.7,0,.72,5.4,.75);
for(const [cx,y,cz,r] of [[0,6.6,0,3.4],[1.8,5.6,-.7,2.5],[-1.8,5.9,1,2.7]]){
  for(let i=0;i<10;i++){
    const a=i*Math.PI/5,b=(i+1)*Math.PI/5;
    const v=(angle,e,h)=>[cx+e*Math.cos(angle),y+h,cz+e*Math.sin(angle)];
    face(tree,i%3===0?"treeLight":"treeDark",[v(a,r,0),v(b,r,0),[cx,y+2.1,cz]]);
    face(tree,"treeDark",[v(b,r,0),v(a,r,0),v(a,r*.73,-1.8),v(b,r*.73,-1.8)]);
  }
}
const meshes=[ground,shell,details,tree],instances=[ground,shell,details].map(m=>instance(m.id,0,0,0));
for(const flank of [-1,1])for(let i=-4;i<=4;i++){
  const k=(i+4)%3,offset=62+k*2,scale=.83+k*.17;
  instances.push(instance(tree.id,flank*offset,0,i*12.5,i*.51,[scale,scale,scale]));
  instances.push(instance(tree.id,i*13,0,flank*(offset+3),i*.77,[scale,scale,scale]));
}
const originalScene={materials,meshes,instances,lighting:{direction:[-.33,.88,.33],color:"#f0f2dc",ambient:"#d6e4df"}};

const garden=withLandmark(originalScene);
const exchange=[buildExchangeYard(),buildSeedExhibits()];
export const worldScene=withAfterrain(withDewmark(withRill({
  ...garden,
  materials:{...garden.materials,...exchangeYardMaterials,...seedExhibitMaterials},
  meshes:[...garden.meshes,...exchange],
  instances:[...garden.instances,...exchange.map(part=>instance(part.id,0,0,0))],
  explorePlace:{
    name:"Seed Exchange",x:23,z:15,yaw:Math.atan2(4.75,2.8),
    arrivalClue:"Match the flower on each seed packet to its trial bed. Follow the timber crossings between the rows."
  }
}),layout,ground,stones));
