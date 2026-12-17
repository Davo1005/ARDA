// Isolated calçada demonstration. Serve this file at the Lisbon scene URL and keep ?paver-base on the original module.
import {worldScene as lookout} from "/assets/worlds/lisbon/scene.js?paver-base";
import {mesh,box,face,instance,strut} from "/assets/depot/geometry.js";
import study from "./route-study.json" with {type:"json"};

const palette={basalt:["#303636","#394041","#454947"],limestone:["#eaddb8","#eee6c9","#d8d0b5"],
  bed:"#ac926a",sand:"#d0b281",tooth:"#a18a64",rim:"#ac976e",basaltEdge:"#60635a",lightEdge:"#d3c49d",
  basaltSide:"#353a37",lightSide:"#baac8c",socket:"#dfc28e",basaltChip:"#65685f",chalkChip:"#e4d7b4",wall:"#b7ac91",cap:"#d3c6aa",
  wood:"#766653",worn:"#a18a68",dark:"#4d5146",brass:"#b09765",chip:"#d4ccad"};
const pigment=k=>"calcada-"+k;
const materials=Object.fromEntries(Object.entries(palette).flatMap(([k,c])=>(Array.isArray(c)?c:[c]).map((color,i)=>[pigment(Array.isArray(c)?k+i:k),{color}])));
const cols=10,rows=8,span=1.51,rise=.94,keyCol=5,keyRow=4;
const sine=.83,cosine=Math.sqrt(1-sine*sine);
const noise=(i,j,seed)=>{const k=Math.sin(i*127.1+j*313.7+seed*32.41)*43758.5453;return k-Math.floor(k)};
function joint(i,j){
  const u=i/cols,v=j/rows;
  const curve=.155*Math.sin(2*Math.PI*(u-.10))+.049*Math.sin(3.4*Math.PI*(u+.03));
  const x=(u-.5)*span+(i===0||i===cols?0:(noise(i,j,1)-.5)*.041);
  const y=(v-.5)*rise+Math.sin(Math.PI*v)*curve+(j===0||j===rows?0:(noise(i,j,2)-.5)*.019);
  return [x,y];
}
// Reverse the same joint line for the adjacent stone. The keystone's two unequal shoulders
// are part of the adjacent stones too, so seating the loose block closes the exact gap.
function jointEdge(i,j,vertical){
  const a=joint(i,j),b=joint(i+(vertical?0:1),j+(vertical?1:0));
  const keySide=vertical&&j===keyRow&&(i===keyCol||i===keyCol+1);
  if(!keySide)return [a,b];
  const t=i===keyCol?.26:.69;
  return [a,[a[0]+(b[0]-a[0])*t+(i===keyCol?.044:.033),a[1]+(b[1]-a[1])*t],b];
}
function shape(i,j){
  const out=[jointEdge(i,j,false),jointEdge(i+1,j,true),jointEdge(i,j+1,false).reverse(),jointEdge(i,j,true).reverse()].flatMap(e=>e.slice(0,-1));
  const center=[0,1].map(a=>out.reduce((s,p)=>s+p[a],0)/out.length);
  return {center,p:out.map(a=>a.map((v,k)=>center[k]+(v-center[k])*.955))};
}
function bedPoint(x,y,z){
  return (u,v,h)=>[x+u,y+sine*v+cosine*h,z+cosine*v-sine*h];
}
function stone(m,at,i,j,offset=[0,0]){
  const {p,center}=shape(i,j);
  const dark=[0,3,4].includes(j);
  const height=.054+noise(i,j,4)*.017;
  const inner=p.map(a=>a.map((v,k)=>center[k]+(v-center[k])*.942));
  const place=(q,h)=>at(q[0]+offset[0],q[1]+offset[1],h);
  const lip=p.map(q=>place(q,height-.009));
  const top=inner.map(q=>place(q,height));
  const finish=pigment((dark?"basalt":"limestone")+Math.floor(noise(i,j,8)*3));
  // A few chipped arrises expose fresh stone. Use the same corner and depth on both versions.
  if(noise(i,j,11)>.34||(i===keyCol&&j===keyRow)){
    const k=Math.floor(noise(i,j,14)*p.length),a=inner[k],b=inner[(k+1)%p.length];
    const between=(p,q,t)=>p.map((v,k)=>v+(q[k]-v)*t);
    face(m,pigment(dark?"basaltChip":"chalkChip"),[between(a,b,.04),between(a,b,.41),between(a,center,.31)].map(point=>place(point,height+.0008)));
  }
  for(let k=0;k<p.length;k++){
    const n=(k+1)%p.length;
    face(m,finish,[place(center,height),top[k],top[n]]);
    face(m,pigment(dark?"basaltEdge":"lightEdge"),[top[k],lip[k],lip[n],top[n]]);
    face(m,pigment(dark?"basaltSide":"lightSide"),[lip[k],place(p[k],.002),place(p[n],.002),lip[n]]);
  }
}
function board(m,x,base,z,working){
  const at=bedPoint(x,base+1.32,z-.035);
  const rectangle=(k,u,v,w,h,d)=>face(m,pigment(k),[at(u-w/2,v-h/2,d),at(u+w/2,v-h/2,d),at(u+w/2,v+h/2,d),at(u-w/2,v+h/2,d)]);
  rectangle("bed",0,0,span+.09,rise+.08,0);
  for(const h of [-1,1]){
    strut(m,pigment("worn"),at(h*(span/2+.025),-rise/2-.025,.008),at(h*(span/2+.025),rise/2+.025,.008),.048);
    strut(m,pigment("worn"),at(-span/2-.042,h*(rise/2+.025),.008),at(span/2+.042,h*(rise/2+.025),.008),.048);
  }
  let exposed=[];
  for(let j=0;j<rows;j++)for(let i=0;i<cols;i++){
    const socket=i===keyCol&&j===keyRow;
    if(working&&socket){
      const {p,center}=shape(i,j);
      for(let k=0;k<p.length;k++)face(m,pigment("socket"),[at(...center,.003),at(...p[k],.003),at(...p[(k+1)%p.length],.003)]);
    }else if(working&&i>=(j>=4?7:8)&&j>=2)exposed.push([i,j]);
    else stone(m,at,i,j);
  }
  if(working){
    // The six-sided key rests on the raked bedding beside the corresponding recess.
    for(const [i,j] of exposed){
      const center=shape(i,j).center;
      for(let k=0;k<3;k++){
        const u=center[0]+(k-1)*.034,v=center[1];
        const l=.020+noise(i,j,k+1)*.015;
        face(m,pigment("sand"),[at(u-.003,v-l,.001),at(u+.003,v-l,.001),at(u+.008,v+l,.001),at(u+.004,v+l,.001)]);
      }
    }
    const target=shape(8,5).center,source=shape(keyCol,keyRow).center;
    stone(m,at,keyCol,keyRow,[target[0]-source[0],target[1]-source[1]]);
  }
  for(const h of [-1,1])strut(m,pigment("dark"),[x+h*.57,base+.83,z+.34],at(h*.57,.29,-.015),.045);
}
export function buildPaversBench(b,floorY){
  const m=mesh("lisbon-pavers-wave-study"),x=b.x,z=b.z;
  for(const u of [-1.72,0,1.72])for(const v of [-.36,.39])box(m,pigment("wood"),x+u,floorY+.42,z+v,.11,.84,.12);
  box(m,pigment("dark"),x,floorY+.71,z-.37,b.w-.09,.13,.09);
  for(let i=0;i<5;i++)box(m,pigment(i%3===1?"worn":"wood"),x,floorY+.855,z-.42+i*.203,b.w-.04,.083,.2);
  board(m,x-1.01,floorY,z,true);board(m,x+1.01,floorY,z,false);
  return m;
}
const b=study.addedBlocks.find(b=>b.id==="pavers-wave-bench"),floor=study.floorY,bench=buildPaversBench(b,floor);
const shell=mesh("lisbon-pavers-workyard-study");
for(const w of study.addedBlocks.filter(w=>w.kind==="paving-yard")){
  box(shell,pigment("wall"),w.x,(w.h+floor)/2,w.z,w.w,w.h-floor,w.d);
  box(shell,pigment("cap"),w.x,w.h-.055,w.z,w.w,.11,w.d);
}
const decorate=s=>({...s,materials:{...s.materials,...materials},meshes:[...s.meshes,shell,bench],instances:[...s.instances,instance(shell.id,0,0,0),instance(bench.id,0,0,0)]});
export const worldScene=decorate(lookout);
if(lookout.prepareBackground)worldScene.prepareBackground=async()=>decorate(await lookout.prepareBackground());

