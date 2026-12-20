import {face,instance,mesh,strut} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const tau=2*Math.PI;
function signalBench(){
  const m=mesh("kitewire-station");
  m.decoration=true;
  const p=panel(m,([u,v,d])=>[-5.798+d*.0012,1.52+v,-6.65+u],-1);
  const edge="wpAmber",ink="wpInk",light="wpLight",surf="wpSurf";
  for(const [i,mat] of [ink,edge,"wpDeep",surf,ink].entries())
    p.rect(mat,0,0,i,2.96-i*.052,1.54-i*.052);
  for(const s of [-1,1]){
    for(const f of [-1,1]){
      p.disk(light,s*1.313,f*.601,5,.028,8);
      p.brace(surf,s*1.24,f*.58,s*.62,f*.58,.026,5);
      for(let i=0;i<3;i++)p.rect(edge,s*(.44+.062*i),f*.58,5,.035,.05);
    }
    for(let i=0;i<4;i++)p.rect(surf,0,s*(.4+.067*i),5,.5-i*.119,.024);
  }
  // Cloth pattern between the drum and the wind vane.
  const tip=[0,.331,5],foot=[0,-.326,5];
  for(const s of [-1,1]){
    p.patch(s<0?"wpCoral":"wpRed",[tip,[.28*s,.046,5],foot]);
    p.brace(light,0,.331,.28*s,.046,.019,6);
    p.brace(light,.28*s,.046,0,-.326,.019,6);
  }
  p.brace(light,0,.331,0,-.326,.015,6);
  p.brace(light,-.28,.046,.28,.046,.015,6);
  for(const x of [-.788,.764]){
    for(const [i,mat] of ["wpSky",light,ink].entries())p.disk(mat,x,0,5+i,.505-i*.035,28);
    for(let i=0;i<24;i++){
      const c=Math.cos(tau*i/24),s=Math.sin(tau*i/24),r=i%3?.373:.334;
      p.brace(i%3?surf:light,x+r*c,r*s,x+.417*c,.417*s,.021,8);
    }
  }
  for(const s of [-1,1]){
    p.rect("wpSky",-.788,s*.245,9,.44,.063);
    p.rect("wpFoam",-.788,s*.263,10,.41,.014);
  }
  p.rect("wpPlum",-.788,0,10,.639,.418);
  p.rect(edge,-.788,0,11,.591,.365);
  for(const x of [-.91,-.666]){
    p.disk(light,x,0,12,.103,18);
    p.disk(ink,x,0,13,.086,18);
  }
  p.disk("wpSky",.764,0,9,.307,24);
  p.disk(ink,.764,0,10,.264,24);
  p.rect(edge,.688,0,11,.542,.085);
  for(const s of [-1,1])p.brace(edge,.401,s*.116,.522,0,.063,11);
  p.patch(edge,[[1.143,0,12],[.871,.194,12],[.871,-.194,12]]);
  p.disk(light,.764,0,13,.093,14);
  p.disk(ink,.764,0,14,.052,14);
  return m;
}

const navy=[14,26,52],gold=[255,189,50],ivory=[255,250,207],red=[224,37,53],
  ruby=[150,16,58],peach=[255,99,48],plum=[77,23,64],blue=[48,117,133];
const ease=n=>n<=0?0:n>=1?1:n*n*(3-2*n);
// Orthogonal basis along the viaduct, in metres from the overlook.
const span=(u,v,d)=>[14.45-.99549*u-.09486*d,12.83+v,22+.09486*u-.99549*d];

function flight(m,stage,clock){
  const t=stage==="safe"?5:clock;
  const won=stage==="soar" || stage==="safe";
  const pull=won?ease(t/3.5):0,slip=stage==="stall"?ease(t/2.6):0;
  const wind=Math.sin(2.4*t);
  const x=-5.74+5.11*pull-1.4*slip+.37*wind;
  const y=-.82+2.65*pull-2.12*slip+.31*Math.sin(3*t)+1.35*Math.sin(Math.PI*pull);
  const depth=26+6*pull+2*slip;
  const a=.14*wind-.12-.28*Math.sin(Math.PI*pull)+.76*slip;
  const c=Math.cos(a),s=Math.sin(a);
  // Bow the sail away from the spine. The tapered panels meet on the spars.
  const sail=(u,v,d=0)=>span(x+u*c-v*s,y+v*c+u*s,depth+.38*Math.abs(u)-.23*v-d);
  const paint=(mat,...pts)=>face(m,mat,pts.map(p=>sail(...p)));
  const tips=[[0,2.52],[2.37,.38],[0,-2.74],[-2.37,.38]];
  for(let i=0;i<4;i++){
    const [u,v]=tips[i],[U,V]=tips[(i+1)%4];
    const edge=(k,l)=>[(u*k+U*(1-k))*l,(v*k+V*(1-k))*l];
    paint([red,ruby,red,peach][i],[0,0],edge(0,.84),edge(1,.84));
    for(const [l,h,mat] of [[.84,.895,ivory],[.895,.975,i%2?gold:red],[.975,1,navy]])
      paint(mat,edge(1,l),edge(0,l),edge(0,h),edge(1,h));
    strut(m,plum,sail(0,0,.04),sail(u,v,.04),.034);
  }
  // The five-point signal opens once the line takes the wind.
  const reveal=won?ease((t-.46)/1.04):0;
  const badge=panel(m,([u,v,d])=>sail(u,v+.075,.12+d*.019+.38*Math.abs(u)),-1);
  for(const [i,mat] of [navy,gold,red].entries())badge.disk(mat,0,0,i,.27+reveal*.981-i*.066,30);
  if(reveal>.01){
    const ray=i=>{
      const a=tau*i/10,r=(i%2?.447:1.077)*reveal;
      return [r*Math.sin(a),r*Math.cos(a),3];
    };
    for(let i=0;i<10;i++)badge.patch(i%2?gold:ivory,[[0,0,3],ray(i),ray(i+1)]);
  }
  // A bowed tether and two fabric streamers with travelling ripples.
  const tether=k=>span(x*(1-k),y-(y+5.2)*k-2.3*(.4+slip)*k*(1-k),depth*(1-.85*k)-.24);
  for(let i=0;i<10;i++)strut(m,navy,tether(i/10),tether((i+1)/10),.026-.0019*i);
  for(const side of [-1,1]){
    const silk=(i,f)=>{
      const k=i/20,r=t*4-10*k+side;
      return sail(k*(-3.23+side*.81+Math.sin(r)*.54)+f*(.066+.044*Math.cos(r)),
        -2.74-k*(3.2+side*.52)+k*Math.sin(r*.73)*.68+.054*f,k*(.84+Math.cos(r)));
    };
    for(let i=0;i<20;i++)face(m,i%6===2?ivory:side===1?red:gold,
      [silk(i,1),silk(i,-1),silk(i+1,-1),silk(i+1,1)]);
  }
  const droneX=-9.4+4*pull-.3*Math.cos(t*2),droneY=2.74+.31*wind+.7*pull;
  const lens=panel(m,([u,v,d])=>span(droneX+u,droneY+v,33-d*.061),-1);
  for(const f of [-1,1]){
    lens.brace(navy,0,0,1.38*f,.43,.203,0);
    lens.rect(navy,f*1.19,.45,1,.525,.36);
    lens.rect(red,f*1.19,.45,2,.27,.127);
    lens.rect(navy,f*1.19,.72,2,.64+.41*Math.abs(Math.cos(10*t)),.055);
  }
  // Once the crew confirms the star, the watch lens follows the sail
  // instead of the path. The outer rim stays fixed to the drone.
  const lock=stage==="safe"?ease(clock/.68):0;
  const iris=(from,to)=>from.map((v,i)=>Math.round(v+(to[i]-v)*lock));
  const glint=[navy,blue,navy,iris(red,gold),iris(peach,ivory),iris(ivory,navy)];
  for(const [i,mat] of glint.entries()){
    const pupil=i>2;
    lens.disk(mat,pupil ? .102+.096*lock:0,pupil ? -.082-.053*lock:0,
      3+i,.754-i*.121+(i===5 ? .054*lock:0),18);
  }
  if(stage==="safe"){
    // Place the reflections in the air between the eye and the near spar.
    // The two layers have different depths, so follow the actual endpoints.
    const start=span(droneX,droneY,33),end=sail(-2.37,.38);
    for(let i=0;i<3;i++){
      const lit=ease((clock-.33-.21*i)/.28);
      if(lit<.02)continue;
      const k=.41+.204*i;
      const point=start.map((v,j)=>v+(end[j]-v)*k);
      const flash=panel(m,([u,v,d])=>[point[0]-.99549*u,point[1]+v,point[2]+.09486*u+d*.02],-1);
      for(const [j,mat] of [navy,i===1?ivory:gold].entries()){
        const r=(.204-j*.049)*lit;
        flash.patch(mat,[[0,r,j],[r,0,j],[0,-r,j],[-r,0,j]]);
      }
    }
  }
  // Unfurl along the lower walkway, one arch at a time.
  for(const [i,u] of [2.5,12].entries()){
    const hoist=stage==="safe"?ease((clock-i*.64)/1.2):0;
    if(hoist<.015)continue;
    const at=(k,v)=>span(u+4.8*hoist*k,-9.5+5.8*hoist+v+k*.4*Math.sin(t*4-6*k),74+.64*Math.sin(3*k-t*4));
    strut(m,navy,span(u,-9.98,74),at(0,.42),.24);
    for(let j=0;j<6;j++)face(m,j===1?red:j%2?gold:ivory,
      [at(j/6,0),at(j/6,-2.6+.37*j),at((j+1)/6,-2.23+.37*j),at((j+1)/6,0)]);
  }
}

const lastFrame=new WeakMap();
function kiteFaces(context){
  const {stage,still,elapsed}=context.player.kite;
  const tick=still?120:Math.min(120,Math.max(0,Math.round(elapsed*.024)));
  const last=lastFrame.get(context.canvas);
  if(last?.stage===stage && last.tick===tick)return last.faces;
  const m=mesh("signal-flight");
  flight(m,stage,tick/24);
  const faces=m.faces.map(({material,indices})=>({color:material,points:indices.map(i=>m.vertices[i])}));
  if(context.canvas)lastFrame.set(context.canvas,{stage,tick,faces});
  return faces;
}

export function withKitewire(scene){
  const m=signalBench();
  return {...scene,meshes:[...scene.meshes,m],instances:[...scene.instances,instance(m.id,0,0,0)],
    viewFaces(camera,eye,context){
      const faces=scene.viewFaces?.(camera,eye,context)??[];
      return context?.player?.kite && !context.active?faces.concat(kiteFaces(context)):faces;
    }
  };
}
