// Intercept the Gyumri scene for this trial; ?wheel-base serves its unchanged city.
import {worldScene as city} from "/assets/worlds/gyumri/scene.js?wheel-base";
import {box,face,instance,mesh,strut} from "/assets/depot/geometry.js";
import study from "./route-study.json" with {type:"json"};

const palette={ash:"#bc925d",wood:"#9d6e43",warm:"#a9804a",light:"#d3a86b",tenon:"#e1bd80",end:"#cca26c",
  cutWall:"#986e48",socket:"#4a3931",hub:"#8e603d",heart:"#ad7b4f",endRing:"#b28a59",bole:"#4d4439",
  tire:"#414b4e",edge:"#78837e",weld:"#a1a390",trestle:"#6d5848",peg:"#857c61",stone:"#bd9a7d",cap:"#d2b99c"};
const key=name=>"wright-"+name;
const materials=Object.fromEntries(Object.entries(palette).map(([name,color])=>[key(name),{color}]));
const sectors=12,delta=2*Math.PI/sectors,hubRadius=.258,hubLip=.153,tenonDepth=.091;
const mouth=[[-.055,-.069],[.055,-.069],[.048,.069],[-.048,.069]];
const base=mouth.map(([t,d])=>[t*.77,d*.77]);
function wheelSpace(x,y,z,tilt){
  const cos=Math.cos(tilt),sin=Math.sin(tilt);
  return (u,v,d)=>[x+u*cos-d*sin,y+v,z+u*sin+d*cos];
}
function spokeSpace(wheel,angle){
  const cs=Math.cos(angle),sn=Math.sin(angle);
  return (r,t,d)=>wheel(cs*r-sn*t,sn*r+cs*t,d);
}
function plate(m,k,verts){face(m,key(k),verts)}
function shell(m,finish,a,b){
  for(let i=0;i<a.length;i++){const n=(i+1)%a.length;plate(m,finish,[a[i],a[n],b[n],b[i]]);}
}
function toroid(m,wheel,inner,outer,d0,d1,steps,finish,edge){
  for(let i=0;i<steps;i++){
    const at=(j,r,d)=>wheel(r*Math.cos(2*Math.PI*j/steps),r*Math.sin(2*Math.PI*j/steps),d);
    const n=i+1;
    for(const d of [d0,d1])plate(m,edge,[at(i,inner,d),at(i,outer,d),at(n,outer,d),at(n,inner,d)]);
    for(const r of [inner,outer])plate(m,finish,[at(i,r,d0),at(n,r,d0),at(n,r,d1),at(i,r,d1)]);
  }
}
function hub(m,wheel){
  const tangent=hubRadius*Math.tan(delta/2),outer=[[-tangent,-hubLip],[tangent,-hubLip],[tangent,hubLip],[-tangent,hubLip]];
  for(let i=0;i<sectors;i++){
    const at=spokeSpace(wheel,i*delta);
    const ring=(r,section)=>section.map(([t,d])=>at(r,t,d));
    const opening=ring(hubRadius,mouth),root=ring(hubRadius-tenonDepth,base);
    shell(m,i%2?"heart":"hub",ring(hubRadius,outer),opening);
    shell(m,"cutWall",opening,root);plate(m,"socket",root);
    // Turned ends have an actual open axle eye through the hub.
    for(const side of [-1,1]){
      const sections=[[hubRadius,hubLip],[.218,.181],[.197,.217],[.197,.240],[.115,.246],[.082,.246]];
      for(let j=0;j<sections.length-1;j++){
        const [a,da]=sections[j],[b,db]=sections[j+1],t=Math.tan(delta/2);
        plate(m,["hub","heart","edge","endRing","heart"][j],[at(a,-a*t,side*da),at(a,a*t,side*da),at(b,b*t,side*db),at(b,-b*t,side*db)]);
      }
    }
    const r=.082,t=r*Math.tan(delta/2);
    plate(m,"bole",[at(r,-t,-.246),at(r,t,-.246),at(r,t,.246),at(r,-t,.246)]);
  }
}
function octagon(w,d){
  return [[-w*.62,-d],[w*.62,-d],[w,-d*.53],[w,d*.53],[w*.62,d],[-w*.62,d],[-w,d*.53],[-w,-d*.53]];
}
function spoke(m,at){
  const section=(r,s)=>s.map(([t,d])=>at(r,t,d));
  const keyBase=section(hubRadius-tenonDepth,base),keyMouth=section(hubRadius,mouth);
  plate(m,"end",keyBase);shell(m,"tenon",keyBase,keyMouth);
  const shoulder=section(hubRadius+.001,[[-.071,-.081],[.071,-.081],[.071,.081],[-.071,.081]]);
  shell(m,"end",keyMouth,shoulder);
  const flare=section(hubRadius+.050,[[-.065,-.078],[.065,-.078],[.065,.078],[-.065,.078]]);
  shell(m,"wood",shoulder,flare);
  // Four long drawknife cuts ease the square shoulder into the oval shaft.
  const oct=section(.360,octagon(.060,.062));
  for(let i=0;i<4;i++){
    const j=(i+1)%4;
    plate(m,"warm",[flare[i],flare[j],oct[2*i+1],oct[2*i]]);
    plate(m,"light",[flare[j],oct[2*j],oct[2*i+1]]);
  }
  let previous=oct;
  for(const [r,w,d] of [[.565,.050,.045],[.765,.038,.037],[.827,.035,.036]]){
    const next=section(r,octagon(w,d));
    for(let i=0;i<8;i++){const j=(i+1)%8;plate(m,["ash","light","warm","wood","warm","ash","wood","warm"][i],[previous[i],previous[j],next[j],next[i]]);}
    previous=next;
  }
  plate(m,"end",previous);
}
function felloe(m,wheel,start,end){
  // Two spokes per bent felloe. Small radial joints remain visible under the iron tyre.
  for(let i=0;i<8;i++){
    const a=start+(end-start)*i/8,b=start+(end-start)*(i+1)/8;
    const rim=(r,angle,d)=>wheel(r*Math.cos(angle),r*Math.sin(angle),d);
    for(const d of [-.063,.063])plate(m,"ash",[rim(.79,a,d),rim(.854,a,d),rim(.854,b,d),rim(.79,b,d)]);
    for(const r of [.79,.854])plate(m,"wood",[rim(r,a,-.063),rim(r,b,-.063),rim(r,b,.063),rim(r,a,.063)]);
    if(i===0||i===7){
      const t=i===0?a:b;
      plate(m,"end",[rim(.79,t,-.063),rim(.854,t,-.063),rim(.854,t,.063),rim(.79,t,.063)]);
    }
  }
}
function trestle(m,x,z){
  for(const hand of [-1,1]){
    const top=[x+hand*.37,.54,z];
    for(const dz of [-.22,.22])strut(m,key("trestle"),[x+hand*.44,.025,z+dz],top,.095);
  }
  box(m,key("warm"),x,.555,z,1.06,.09,.20);
  for(const u of [-.25,.25])box(m,key("peg"),x+u,.610,z,.082,.068,.14);
  strut(m,key("trestle"),[x-.46,.23,z+.13],[x+.46,.23,z+.13],.055);
}
export function buildWheelBank(block){
  const m=mesh("gyumri-wheelwright-study"),x=block.x,z=block.z;
  for(const whole of [false,true]){
    const cx=x+(whole?1.31:-1.32),cy=1.415,cz=z+.06;
    const wheel=wheelSpace(cx,cy,cz,whole?.13:.59);
    trestle(m,cx,cz);hub(m,wheel);
    // A half-fitted rim leaves the workmanship at the outer hub wall in view.
    for(let i=0;i<sectors;i++)if(whole||i<=3||i>=9)spoke(m,spokeSpace(wheel,i*delta));
    for(let i=-1;i<5;i++)if(whole||i===-1||i===0||i===1)felloe(m,wheel,(2*i-.5)*delta+.004,(2*i+1.5)*delta-.004);
    if(whole){
      toroid(m,wheel,.855,.885,-.069,.069,60,"tire","edge");
      for(const r of [.866,.878])plate(m,"weld",[[-.025,-.069],[.014,-.069],[.022,-.035],[-.016,-.035]].map(([u,d])=>wheel(u,r,d)));
    }else{
      const loose=wheelSpace(cx-.21,cy-.24,cz-.31,-.31);
      spoke(m,spokeSpace(loose,Math.PI));
      // Two notched supports hold the detached shaft beside its empty mortise.
      for(const r of [.40,.71]){
        const top=loose(-r,-.059,0);
        box(m,key("trestle"),top[0],top[1]/2,top[2],.060,top[1],.077);
        box(m,key("warm"),top[0],top[1]-.034,top[2],.105,.071,.11);
      }
    }
  }
  // The trestle feet are sawn level where the splayed uprights bear on the paving.
  for(const vertex of m.vertices)vertex[1]=Math.max(0,vertex[1]);
  return m;
}
const b=study.addedBlocks.find(b=>b.id==="wheelwright-wheel-bank"),wheel=buildWheelBank(b),yard=mesh("gyumri-wheelwright-study-curbs");
for(const w of study.addedBlocks.filter(item=>item.kind==="wheel-yard")){
  box(yard,key("stone"),w.x,w.h/2,w.z,w.w,w.h,w.d);
  box(yard,key("cap"),w.x,w.h-.048,w.z,w.w,.096,w.d);
}
const add=s=>({...s,materials:{...s.materials,...materials},meshes:[...s.meshes,yard,wheel],instances:[...s.instances,instance(yard.id,0,0,0),instance(wheel.id,0,0,0)]});
export const worldScene=add(city);
if(city.prepareBackground)worldScene.prepareBackground=async()=>add(await city.prepareBackground());

