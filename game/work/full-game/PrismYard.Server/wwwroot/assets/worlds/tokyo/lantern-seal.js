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
      const depth=.0014+d*.00036;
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

function lantern(){
  // The sightline through the gate passes above the low fence.
  const p=board("lantern",51.998,.45,-4.775,94,77,true);
  canopy(p,32,50,.75);
  letter(p,32,25,.72);
  p.rect(gold,60,32,4,8,28);
  p.rect(gold,64,47,4,16,8);
  p.shape(gold,4,[70,33],[88,47],[70,61]);
  return p.finish();
}

export function lanternSeal(){
  return [kitchen(),lantern()];
}
