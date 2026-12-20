import {mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const sea="swEnamel",ink="swPitch",gold="swSun",cream="iwIce",copper="swEdge";
const paper="planPaper",pine="swPine",ice="swTip",red="iwSeal",shadow="swClay";

// Print in centimetres on the exchange brickwork and the shop's boarded wing.
// Horizontal coordinates run left to right for a viewer facing the wall.
function board(id,x,y,z,side,w,h){
  const m=mesh("inkferry-"+id);
  m.decoration=true;
  const p=panel(m,point=>point,-1);
  const shape=(c,d,...points)=>p.patch(c,points.map(([u,v])=>[u,v,d]));
  // The exchange is visible across the canal. Give its enamel layers enough
  // separation to remain distinct at the relay and lock.
  function finish(){
    m.vertices=m.vertices.map(([u,v,d])=>[
      x+side*(side>0?.0025*(d+1):.00065+d*.00022),y+v*.01,z+side*u*.01
    ]);
    return m;
  }
  const cut=(c,d,g,t)=>shape(c,d,[g+t,g],[w-g-t,g],[w-g,t+g],[w-g,h-t-g],
    [w-t-g,h-g],[t+g,h-g],[g,h-t-g],[g,t+g]);
  cut(sea,2,4,7);
  cut(copper,1,2,8);
  cut(ink,0,0,9);
  for(const u of [10,w-10])for(const v of [10,h-10])p.disk(copper,u,v,3,1.9,6);
  return {...p,shape,finish};
}

// A hook-shaped island and three register crosses match the print on the table.
function proof(p,x,y,s){
  const tile=(c,d,...points)=>p.shape(c,d,...points.map(([u,v])=>[x+s*u,y+s*v]));
  const bar=(c,u,v,d,w,h)=>p.rect(c,x+u*s,y+v*s,d,w*s,h*s);
  bar(ink,0,-12,3,88,72);
  bar(paper,-4,-8,4,88,72);
  bar(cream,0,-4,5,88,72);
  bar("chartSea",-18,-29,6,29,2);
  tile(sea,6,[-29,1],[-23,13],[-3,16],[-5,-3],[-7,-13],[-19,-15],[-27,-10]);
  tile(sea,6,[-3,16],[14,9],[4,0],[-5,-3]);
  tile(sea,6,[14,9],[24,-2],[19,-7],[4,0]);
  for(const [u,v] of [[-35,21],[34,14],[15,-29]]){
    bar(sea,u,v,6,10,2.4);
    bar(sea,u,v,6,2.4,10);
  }
  // A hand brayer finishing the top of the impression.
  bar(copper,0,36,7,62,5);
  for(const u of [-29,29])bar(copper,u,27,7,4,19);
  bar(ink,0,21,7,54,14);
  bar(red,0,23,8,50,12);
  bar("iwCore",0,26,9,46,2);
  bar(copper,0,40,7,5,13);
  bar(shadow,0,49,8,10,19);
  bar(red,-2,49,9,5,18);
  bar(cream,-2,51,10,2,9);
}

function quay(){
  // The island arrow on the pavilion post leads to the safe opening. This
  // second arrow faces that opening, leaving the exchange arch unobstructed.
  const p=board("turn",-15.78,.86,-12.27,1,280,133);
  proof(p,71,61,1);
  p.rect(gold,164,65,4,98,22);
  p.shape(gold,4,[208,28],[262,65],[208,102]);
  p.shape(sea,5,[223,55],[238,65],[223,75]);
  p.shape("swRay",5,[208,102],[262,65],[249,65],[208,93]);
  p.shape("iwCore",5,[115,70],[208,70],[208,76],[115,76]);
  // A ferry loaded with seedlings rides on the arrow.
  p.shape(cream,4,[127,94],[201,94],[189,81],[139,81]);
  p.rect(copper,164,97,5,57,5);
  for(const u of [146,158,170,182])p.disk(sea,u,88,5,3,8);
  for(const u of [143,164]){
    p.brace(ice,u,98,u,112,2,4);
    p.shape(pine,5,[u,103],[u-8,107],[u-10,116],[u-2,112]);
    p.shape(ice,5,[u,108],[u+2,116],[u+9,119],[u+7,112]);
  }
  p.disk(gold,143,112,6,7,12);
  p.disk(shadow,143,112,7,3.5,10);
  p.rect(copper,187,102,5,3,7);
  for(const [v,w] of [[102,11],[110,8]]){
    p.shape(pine,6,[187-w,v],[187+w,v],[187,v+13]);
    p.shape(ice,7,[187-w,v],[187,v+13],[187,v+5]);
  }
  for(let i=0;i<4;i++){
    const u=117+i*20;
    p.brace("chartSea",u,32,u+10,38,4,4);
    p.brace("chartSea",u+10,38,u+20,32,4,4);
  }
  return p.finish();
}

function jamb(){
  // Past the chest, the paper stack repeats on the last strip of red boards.
  // The leftward arrow on this west-facing wall leads to the adjacent door.
  const p=board("waybill",-8.91,.84,-2.515,-1,98,148);
  proof(p,50,87,.77);
  p.rect(gold,59,32,4,44,11);
  p.shape(gold,4,[38,15],[13,32],[38,49]);
  return p.finish();
}

export function islandTurn(){
  return [quay(),jamb()];
}
