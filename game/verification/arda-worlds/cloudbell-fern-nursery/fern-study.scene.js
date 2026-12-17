// Study overlay. Serve the canonical Cloudbell module for the ?fern-base import.
import {worldScene as garden} from "/assets/worlds/cloudbell-conservatory/scene.js?fern-base";
import {box,face,mesh,instance,strut} from "/assets/depot/geometry.js";
import study from "./route-study.json" with {type:"json"};
import {buildFernNursery,fernNurseryMaterials} from "./nursery-shell.scene.js";

const colors={larch:"#8d7154",peg:"#645e4b",edge:"#bca586",pan:"#ad765a",panFoot:"#835e49",
  lip:"#d09873",clay:"#ba8566",soil:"#4b4638",compost:"#756047",stone:"#b4ab85",moss:"#737d51",
  stalk:"#506f47",ridge:"#87ac63",crozier:"#8bac58",coilShade:"#547943",pale:"#b3c779",papery:"#af8752",
  rachis:"#9eaf65",blade:"#547c50",bladeLit:"#86a668",bladeDeep:"#446849",vein:"#b1ba77",lamina:"#6b915c",
};
const mat=k=>"fern-"+k,paints=Object.fromEntries(Object.entries(colors).map(([k,color])=>[mat(k),{color}]));
const tau=Math.PI*2;
const blend=(a,b,t)=>a.map((n,i)=>n+(b[i]-n)*t);
const unit=v=>{const l=Math.hypot(...v);return v.map(s=>s/l);};
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];

// Continuous sections keep the spiral's central opening and the shadow between its two turns visible.
function stalk(m,path,light,dark,segments=7){
  const rings=path.map((n,i)=>{
    const a=path[Math.max(0,i-1)],b=path[Math.min(path.length-1,i+1)],t=unit(b.slice(0,3).map((v,k)=>v-a[k]));
    const right=unit(cross(t,Math.abs(t[2])<.85?[0,0,1]:[0,1,0])),back=unit(cross(right,t));
    return Array.from({length:segments},(_,j)=>{
      const angle=tau*j/segments;
      return n.slice(0,3).map((v,k)=>v+n[3]*(right[k]*Math.cos(angle)+back[k]*Math.sin(angle)));
    });
  });
  for(let i=1;i<rings.length;i++)for(let j=0;j<segments;j++){
    const q=(j+1)%segments;face(m,mat(j<segments/2?dark:light),[rings[i-1][j],rings[i][j],rings[i][q],rings[i-1][q]]);
  }
  face(m,mat(dark),rings[0].slice().reverse());face(m,mat(light),rings.at(-1));
}
function propagationPan(m,x,z){
  const ring=(w,y)=>Array.from({length:18},(_,i)=>[x+w*Math.cos(tau*i/18),y,z+w*.76*Math.sin(tau*i/18)]);
  const profile=[[.221,.743,"panFoot"],[.232,.786,"panFoot"],[.299,.915,"pan"],[.310,.924,"clay"],[.319,.948,"lip"],[.313,.965,"lip"],[.291,.965,"clay"],[.287,.935,"panFoot"]];
  const rings=profile.map(([w,y])=>ring(w,y));
  for(let k=1;k<rings.length;k++)for(let i=0;i<18;i++){const j=(i+1)%18;face(m,mat(profile[k][2]),[rings[k-1][i],rings[k][i],rings[k][j],rings[k-1][j]]);}
  face(m,mat("soil"),rings.at(-1));
  for(let i=0;i<20;i++){
    const t=i*2.396,r=.048+.215*Math.sqrt(i/20),u=x+Math.cos(t)*r,v=z+Math.sin(t)*r*.74,w=.009+.003*(i%4);
    face(m,mat(i%5===0?"stone":i%3?"compost":"moss"),[[u-w,.937,v],[u-.002,.940,v-w*.49],[u+w,.938,v],[u+.004,.937,v+w*.61]]);
  }
}
function youngShoot(m,x,z,scale,turn){
  const base=.935,pos=(u,v,d,r)=>[x+scale*(u*Math.cos(turn)+d*Math.sin(turn)),base+v*scale,z+scale*(-u*Math.sin(turn)+d*Math.cos(turn)),r*scale];
  const cx=.060,cy=.484,radius=.153,path=[pos(.014,0,.011,.030),pos(-.013,.105,.008,.029),pos(-.059,.226,.008,.026),pos(-.088,.368,.004,.024)];
  const steps=48,angleSpan=1.68*tau;
  for(let i=0;i<=steps;i++){
    const t=i/steps,r=radius*(1-.865*t),angle=Math.PI-angleSpan*t;
    path.push(pos(cx+r*Math.cos(angle),cy+r*Math.sin(angle),.003-.021*Math.sin(Math.PI*t),.027*(1-t)+.012*t));
  }
  stalk(m,path,"crozier","coilShade",9);
  for(let i=0;i<6;i++){
    const t=i/6,y=.094+.265*t,u=.001-.084*t,h=.028-.009*t;
    face(m,mat("papery"),[pos(u-.017,y,-.022,0),pos(u+.014,y+.012,-.023,0),pos(u+.004,y+h+.019,-.025,0)].map(n=>n.slice(0,3)));
  }
  // The folded pinna tips press against the inner side of the crozier, as they do before the frond opens.
  for(const i of [6,10,14,18,23,28,34]){
    const t=i/steps,a=Math.PI-angleSpan*t,r=radius*(1-.865*t),size=.028-.014*t;
    const tip=(du,dv,h)=>pos(cx+(r+du)*Math.cos(a)-dv*Math.sin(a),cy+(r+du)*Math.sin(a)+dv*Math.cos(a),-.022+h,0).slice(0,3);
    const foot=tip(-.003,-size*.49,.004),lip=tip(-size*.85,0,-.007),end=tip(-size,size*.84,.001);
    face(m,mat("ridge"),[foot,lip,end]);face(m,mat("pale"),[lip,tip(-size*.38,size*.54,-.010),end]);
  }
  // Folded leaf tissue makes a fine lighter lip inside the inward spiral.
  const inner=path.slice(4).map((n,i)=>[n[0],n[1],n[2]-.87*n[3],n[3]*.21]);stalk(m,inner,"pale","ridge",5);
}
function pinna(m,origin,end,width,side,tone,signature){
  const delta=end.map((v,i)=>v-origin[i]);
  const normal=unit([-delta[1],delta[0],0]).map(n=>n*side);
  // The paired pinnae narrow to a pointed tip. Shallow lobes and a folded midrib give relief from the side.
  const profile=[[0,.13],[.12,.68],[.21,.55],[.30,.94],[.39,.66],[.48,.94],[.57,.58],[.65,.78],[.73,.45],[.82,.47],[.91,.20]];
  const section=(t,w)=>{const spine=blend(origin,end,t);spine[1]+=.018*Math.sin(t*Math.PI)*side;spine[2]-=.017*Math.sin(t*Math.PI);
    return [-1,0,1].map(sign=>spine.map((v,i)=>v+normal[i]*w*width*sign+(i===2&&sign!==0?.007*w:0)));};
  const rails=profile.map(([t,w])=>section(t,w));
  for(let i=1;i<rails.length;i++){
    const a=rails[i-1],b=rails[i];face(m,mat(tone),[a[0],b[0],b[1],a[1]]);face(m,mat(signature?"bladeLit":"lamina"),[a[1],b[1],b[2],a[2]]);
  }
  const last=rails.at(-1);
  face(m,mat(tone),[last[0],end,last[1]]);face(m,mat(signature?"bladeLit":"lamina"),[last[1],end,last[2]]);
  if(signature)for(let i=0;i<rails.length-1;i+=2){
    const a=rails[i][1],b=rails[Math.min(i+2,rails.length-1)][1];
    face(m,mat("vein"),[[a[0],a[1]-.002,a[2]-.002],[b[0],b[1]-.001,b[2]-.002],[b[0],b[1]+.001,b[2]-.002],[a[0],a[1]+.002,a[2]-.002]]);
  }
}
function fernFrond(m,x,z,scale,lean,back,primary){
  const pos=t=>[x+scale*(lean*t+.034*Math.sin(Math.PI*t)),.935+scale*(.926*t-.053*t*t),z+scale*(back*t-.039*Math.sin(Math.PI*t))];
  const rachis=Array.from({length:18},(_,i)=>{const t=i/17;return [...pos(t),scale*(.019*(1-t)+.004*t)];});
  stalk(m,rachis,"rachis","stalk");
  const pairs=primary?8:5;
  for(let i=0;i<pairs;i++){
    const t=.27+.64*i/(pairs-1),wing=scale*(.075+.30*Math.pow(Math.sin(Math.PI*(.20+.78*i/(pairs-1))),.85));
    for(const side of [-1,1]){
      const a=pos(t),b=[a[0]+side*wing+lean*.030*scale,a[1]+scale*.067+.20*wing,a[2]+scale*.017*Math.cos(i+side)];
      pinna(m,a,b,wing*.115,side,i%3===0?"bladeDeep":"blade",primary);
    }
  }
  const tip=pos(1.035),joint=pos(.92);pinna(m,joint,tip,.035*scale,1,"blade",false);
}
export function buildFernBench(b){
  const m=mesh("cloudbell-fern-bench-study"),x=b.x,z=b.z;
  for(const u of [-1.65,0,1.65])for(const v of [-.34,.33])box(m,mat("larch"),x+u,.365,z+v,.093,.73,.105);
  box(m,mat("peg"),x,.64,z-.35,b.w-.09,.125,.073);
  for(let i=0;i<5;i++)box(m,mat(i%3===1?"edge":"larch"),x,.715,z-.358+i*.18,b.w-.018,.055,.174);
  for(const dx of [-.89,.89])propagationPan(m,x+dx,z);
  youngShoot(m,x-.89,z-.041,1,-.13);youngShoot(m,x-1.06,z+.054,.59,.41);youngShoot(m,x-.757,z+.050,.39,-.43);
  fernFrond(m,x+.89,z,.96,.10,.055,true);
  fernFrond(m,x+.82,z+.03,.55,-.64,.23,false);
  fernFrond(m,x+.95,z+.024,.48,.69,.20,false);
  return m;
}
const b=study.addedBlocks.find(o=>o.id==="fern-propagation-bench"),bench=buildFernBench(b),yard=buildFernNursery(study);
const decorate=s=>({...s,materials:{...s.materials,...fernNurseryMaterials,...paints},meshes:[...s.meshes,yard,bench],
  instances:[...s.instances,instance(yard.id,0,0,0),instance(bench.id,0,0,0)]});
export const worldScene=decorate(garden);
if(garden.prepareBackground)worldScene.prepareBackground=async()=>decorate(await garden.prepareBackground());
