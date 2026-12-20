import {mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const ink="postShadow",blue="postBlue",gold="postGold",wax="postWax",leather="postLeather";
const cream="postIvory",flap="postFlap",red="wagasaPaper",light="wagasaFlame",dark="wagasaRim";
const thread="wagasaCream",patch="wagasaPatch",bamboo="wagasaBamboo",turquoise="postClear";

// The kitchen faces north, the gate faces west. Work in centimetres from
// the left edge of each sign before orienting every layer in world space.
function board(id,x,y,z,w,h,gate=false){
  const m=mesh("goldfold-"+id);
  m.decoration=true;
  const p=panel(m,q=>q,-1);
  const shape=(c,d,...points)=>p.patch(c,points.map(([u,v])=>[u,v,d]));
  function finish(){
    m.vertices=m.vertices.map(([u,v,d])=>{
      // Keep the gate print between the cedar battens and the open aisle.
      const depth=.0014+d*(gate ? .00009 : .00036);
      return gate?[x-depth,y+v*.01,z-u*.01]:[x-u*.01,y+v*.01,z+depth];
    });
    return m;
  }
  const cut=(c,d,g,t)=>shape(c,d,[g+t,g],[w-g-t,g],[w-g,t+g],[w-g,h-t-g],
    [w-t-g,h-g],[t+g,h-g],[g,h-t-g],[g,t+g]);
  cut(ink,2,2.5,5);
  cut(bamboo,1,1.5,5);
  cut(dark,0,0,6);
  for(const u of [6,w-6])for(const v of [6,h-6])p.disk(wax,u,v,3,1.45,6);
  return {...p,shape,finish};
}

// The split chevron is the same impression the couriers use on the van.
function letter(p,x,y,s){
  const at=(c,d,...points)=>p.shape(c,d,...points.map(([u,v])=>[x+u*s,y+v*s]));
  p.rect(blue,x,y-2*s,3,65*s,40*s);
  p.rect(flap,x,y,4,61*s,36*s);
  at(cream,5,[-30,-18],[0,6],[30,-18]);
  at(ink,6,[-30,18],[30,18],[0,-9]);
  at(cream,7,[-30,18],[30,18],[0,-5]);
  p.disk(leather,x,y-4*s,8,12*s,14);
  p.disk(wax,x,y-3*s,9,11*s,14);
  p.disk(gold,x,y-2*s,10,9.5*s,14);
  for(const k of [-1,1]){
    p.brace(leather,x,y-5*s,x+k*5*s,y-.5*s,2.6*s,11);
    p.brace(thread,x+k*9*s,y+4*s,x+k*10*s,y+s,1.1*s,11);
  }
}

function canopy(p,x,y,s){
  const pt=(u,v)=>[x+u*s,y+v*s];
  const rib=(a,b,c,d,w,h,colour)=>p.brace(colour,...pt(a,b),...pt(c,d),w*s,h);
  const tip=pt(0,20);
  rib(0,-22,0,24,3.2,4,bamboo);
  rib(0,-22,7,-24,3,4,bamboo);
  rib(7,-24,10,-20,3,4,bamboo);
  const hem=[[-33,-6],[-22,-2],[-10,-5],[0,-2],[11,-5],[23,-2],[33,-6]];
  for(let i=1;i<hem.length;i++){
    p.shape(i===5?patch:i%2?light:red,5,tip,pt(...hem[i-1]),pt(...hem[i]));
    rib(0,20,...hem[i],1,6,dark);
  }
  p.shape(red,5,tip,pt(-23,15),pt(-33,-6));
  p.shape(dark,5,tip,pt(22,15),pt(33,-6));
  for(let i=0;i<4;i++)rib(4+i*2.1,15-i*4,6+i*2.1,14.5-i*4,1,7,thread);
  p.disk(gold,x,y+20*s,8,2.7*s,8);
}

function kitchen(){
  const p=board("counter",50.84,1.355,-9.704,225,67);
  p.rect(gold,47,48,4,36,9);
  p.shape(gold,4,[31,35],[10,48],[31,61]);
  p.shape(ink,5,[26,44],[20,48],[26,52]);
  p.shape(gold,4,[55,44],[65,44],[65,28],[55,32]);
  p.rect(gold,60,26,4,10,14);
  // A gold trail left by the hand-delivered letter.
  for(let i=0;i<3;i++)p.rect(i===1?cream:bamboo,71+i*2,21+i*13,4,8,1.3);
  for(const u of [18,30,42])p.disk(wax,u,22,4,2,6);
  letter(p,111,37,1.13);
  canopy(p,182,35,1.06);
  for(const u of [150,213]){
    for(const v of [12,46])p.brace(turquoise,u,v,u+2,v+6,1.3,7);
  }
  return p.finish();
}

// A folded paper boat carries the couriers' seal below the scanner.
// The small impression at the side gate repeats the folds on the counter.
function boat(p,x,y,s){
  const fold=(colour,d,...pts)=>p.shape(colour,d,...pts.map(([u,v])=>[x+u*s,y+v*s]));
  fold(cream,4.5,[-23,1],[20,1],[13,-8],[-15,-8]);
  fold(flap,5,[-15,-8],[-23,1],[-4,-2]);
  fold(bamboo,5,[-4,-2],[20,1],[13,-8]);
  fold(cream,6,[-14,0],[-3,14],[8,0]);
  fold(gold,7,[-3,14],[14,0],[1,0]);
  fold(flap,7,[-14,0],[-3,14],[-7,0]);
  fold(ink,8,[-4,-2],[7,0],[3,-4]);
  p.disk(wax,x,y+1.3*s,9,4.5*s,10);
  p.disk(gold,x,y+1.3*s,10,3.6*s,10);
  for(const i of [-1,1])p.brace(leather,x,y-.3*s,x+i*2.1*s,y+1.3*s,.95*s,11);
}

function harbour(){
  const p=board("paper-boat",51.55,.14,-6.445,196,74);
  // Distance marks along the two edges of the print.
  for(const v of [6,68]){
    p.rect(bamboo,98,v,3,160,.58);
    for(const u of [12,184])p.disk(gold,u,v,4,1.5,6);
  }
  for(const x of [30,53,77]){
    const h=18+(x%15);
    p.rect(blue,x,24+h*.5,3,17,h);
    p.rect(bamboo,x,24+h,4,19,1.1);
    for(let i=0;i<3;i++)p.rect(turquoise,x+i*4-4,19+h,4,1.4,3);
  }
  p.shape(blue,3,[98,49],[112,61],[131,61],[144,49],[131,37],[112,37]);
  for(const s of [-1,1]){
    p.brace(turquoise,98,49,121,49+s*12,1.2,4);
    p.brace(turquoise,121,49+s*12,144,49,1.2,4);
  }
  p.disk(turquoise,121,49,5,8.3,16);
  p.disk(ink,121,49,6,6.5,16);
  p.rect(turquoise,121,49,7,2.3,8.3);
  for(const y of [45,49,53])p.brace(turquoise,145,y,155,y,1,4);
  p.brace(wax,154,41,161,57,3,5);
  for(let i=0;i<3;i++)p.brace(gold,168+i*4,51-i,172+i*4,57-i,1.5,5);
  for(let j=0;j<3;j++){
    const y=12+6*j;
    for(let i=0;i<8;i++){
      const x=14+i*21+(j%2)*4;
      p.brace(j===1?patch:blue,x,y,x+11,y+3,2,3);
      p.brace(j===1?patch:blue,x+11,y+3,x+18,y,2,3);
    }
  }
  boat(p,60,32,1.87);
  // Ripples break around the folded keel.
  p.brace(patch,39,16,58,14,.9,6);
  p.brace(patch,59,14,79,16,.9,6);
  for(const [u,v] of [[111,28],[125,28],[139,28]])p.rect(bamboo,u,v,5,9,1.3);
  p.shape(gold,5,[160,28],[149,33],[149,23]);
  return p.finish();
}

function lantern(){
  // The sightline through the gate passes above the low fence.
  const p=board("lantern",52.010,.45,-4.775,94,77,true);
  canopy(p,32,50,.75);
  letter(p,32,25,.72);
  boat(p,73.5,16,.60);
  p.rect(gold,60,32,4,8,28);
  p.rect(gold,64,47,4,16,8);
  p.shape(gold,4,[70,33],[88,47],[70,61]);
  return p.finish();
}

export function lanternSeal(){
  return [kitchen(),lantern(),harbour()];
}
