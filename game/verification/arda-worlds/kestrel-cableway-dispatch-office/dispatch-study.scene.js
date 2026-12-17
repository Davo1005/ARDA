// Portable study overlay. Serve the original Kestrel scene for the ?dispatch-base import.
import {worldScene as works} from "/assets/worlds/kestrel-cableway/scene.js?dispatch-base";
import {box,face,instance,mesh,strut} from "/assets/depot/geometry.js";
import {buildDispatchShell,dispatchShellMaterials} from "./dispatch-shell.scene.js";
import study from "./route-study.json" with {type:"json"};

const colors={frame:"#38524d",edge:"#728780",wood:"#8d775a",panel:"#e8dbb8",ridge:"#c4c3a3",valley:"#566c63",
  summit:"#556672",strata:"#aeb49b",rule:"#a69572",rail:"#676e60",railLight:"#b4a681",
  brass:"#ddb264",brassEdge:"#987647",engraving:"#514b3c",bright:"#f0d18a",tick:"#a28c65",
  flag:"#a75c46",plate:"#305651",letter:"#ede0bf",ref:"#dfd4b7",dark:"#46524a"};
const mat=n=>"dispatch-study-"+n;
const materials=Object.fromEntries(Object.entries(colors).map(([n,color])=>[mat(n),{color}]));
const route=[[-1.15,1.35],[1.15,1.60]];
const valley=[[-.54,0],[-.54,.18],[-.41,.18],[-.41,.40],[-.18,.56],[.09,.40],[.09,.30],[.43,.30],[.52,.22],[.52,0]];
const summit=[[-.50,0],[-.24,.08],[-.15,.27],[-.15,.69],[-.22,.69],[-.22,.76],[.01,.86],[.24,.76],[.24,.69],[.16,.69],[.16,.36],[.33,.12],[.50,0]];
const glyph={A:["010","101","111","101","101"],E:["111","100","110","100","111"],I:["1","1","1","1","1"],
  L:["100","100","100","100","111"],M:["10001","11011","10101","10001","10001"],S:["011","100","010","001","110"],
  T:["111","010","010","010","010"],U:["101","101","101","101","010"],V:["101","101","101","101","010"],Y:["101","101","010","010","010"]};
function polygon(m,id,at,points,z){face(m,mat(id),points.map(([x,y])=>at(x,y,z)))}
function rect(m,id,at,x,y,w,h,d){polygon(m,id,at,[[x-w/2,y-h/2],[x+w/2,y-h/2],[x+w/2,y+h/2],[x-w/2,y+h/2]],d)}
function disk(m,id,at,x,y,r,d,n=16){
  polygon(m,id,at,Array.from({length:n},(_,i)=>[x+r*Math.cos(2*Math.PI*i/n),y+r*Math.sin(2*Math.PI*i/n)]),d);
}
function profile(m,id,at,outline,d,engraving=[]){
  // Split the relief at each corner height. The station eaves and the incised window outlines stay sharp.
  const ys=[...new Set([...outline.map(p=>p[1]),...engraving.flatMap(k=>[k[1],k[3]])])].sort((a,b)=>a-b);
  for(let i=1;i<ys.length;i++){
    const a=ys[i-1],b=ys[i],mid=(a+b)/2;
    const edges=outline.map((p,j)=>[p,outline[(j+1)%outline.length]])
      .filter(([p,q])=>Math.min(p[1],q[1])<mid&&Math.max(p[1],q[1])>mid)
      .map(([p,q])=>{const x=y=>p[0]+(q[0]-p[0])*(y-p[1])/(q[1]-p[1]);return [x(mid),x(a),x(b)];});
    for(const [l,lo,r,hi] of engraving)if(lo<mid&&hi>mid)edges.push([l,l,l],[r,r,r]);
    edges.sort((e,f)=>e[0]-f[0]);
    for(let j=0;j<edges.length;j+=2){
      const l=edges[j],r=edges[j+1],points=[[l[1],a],[r[1],a],[r[2],b],[l[2],b]];
      if(Math.abs(l[1]-r[1])<1e-9)points.splice(0,1);
      else if(Math.abs(l[2]-r[2])<1e-9)points.splice(2,1);
      polygon(m,id,at,points,d);
    }
  }
}
function station(m,kind,at,scale,reference){
  const put=(u,v,d)=>at(u*scale,v*scale,d);
  profile(m,kind+(reference?"Ref":"Sky"),put,kind==="valley"?valley:summit,.010);
  if(kind==="valley"){
    for(const x of [-.31,-.16,-.01])rect(m,"ref",put,x,.27,.064,.112,.012);
    rect(m,"ref",put,.243,.111,.155,.221,.012);
    disk(m,"rail",put,-.174,.427,.072,.012);
    disk(m,"ref",put,-.174,.427,.035,.013);
  }else{
    rect(m,"ref",put,.004,.57,.152,.19,.012);
    const rod=(a,b)=>strut(m,mat("ref"),put(...a,.014),put(...b,.014),.021*scale);
    rod([-.093,.19],[.117,.41]);rod([.114,.19],[-.087,.41]);
    rect(m,"flag",put,.014,.72,.21,.032,.014);
  }
}
for(const k of ["valley","summit"])for(const end of ["Ref","Sky"])materials[mat(k+end)]={color:colors[k]};
function word(m,name,at,pitch){
  let x=-([...name].reduce((v,c)=>v+glyph[c][0].length+1,0)-1)*pitch/2;
  for(const c of name){
    for(const [j,line] of glyph[c].entries())for(const r of line.matchAll(/1+/g)){
      const l=x+r.index*pitch,w=r[0].length*pitch;
      rect(m,"letter",at,l+w/2,(2-j)*pitch,w,pitch,.005);
    }
    x+=(glyph[c][0].length+1)*pitch;
  }
}
function carrier(b,index){
  const m=mesh("kestrel-dispatch-brass-carrier"),[u,y]=route[index],cx=b.x+u,cz=b.z-.249;
  const at=(x,h,d)=>[cx+x,y+h,cz-d];
  const cab=[[-.159,-.12],[-.141,-.057],[.127,-.057],[.159,-.102],[.148,-.230],[.126,-.257],[-.121,-.257],[-.153,-.209]];
  const cuts=[...[-.095,-.030,.035,.100].map(x=>[x-.022,-.144,x+.022,-.096]),[-.1185,-.2055,.1185,-.1885]];
  profile(m,"brass",at,cab,.058,cuts);
  for(const [l,b,r,t] of cuts){
    const lip=[[l,b],[r,b],[r,t],[l,t]],pit=[[l+.002,b+.002],[r-.002,b+.002],[r-.002,t-.002],[l+.002,t-.002]];
    polygon(m,"engraving",at,pit,.053);
    for(let i=0;i<4;i++){const j=(i+1)%4;face(m,mat("brassEdge"),[at(...lip[i],.058),at(...lip[j],.058),at(...pit[j],.053),at(...pit[i],.053)]);}
  }
  for(let i=0;i<cab.length;i++){
    const a=cab[i],c=cab[(i+1)%cab.length];
    face(m,mat("brassEdge"),[at(...a,.058),at(...c,.058),at(...c,.032),at(...a,.032)]);
  }
  rect(m,"bright",at,0,-.233,.181,.009,.061);
  strut(m,mat("brassEdge"),at(-.038,-.060,.043),at(.002,.005,.044),.024);
  for(const x of [-.035,.038]){
    strut(m,mat("rail"),at(x,.016,.001),at(x,.016,.048),.018);
    disk(m,"brassEdge",at,x,.016,.034,.048);disk(m,"bright",at,x,.016,.021,.050);disk(m,"engraving",at,x,.016,.009,.051);
  }
  return m;
}
export function buildDispatchBench(b){
  const m=mesh("kestrel-dispatch-board"),x=b.x,z=b.z,at=(u,y,d)=>[x+u,y,z+.025-d];
  for(const sign of [-1,1])for(const v of [-.35,.38])box(m,mat("frame"),x+sign*2.11,.48,z+v,.13,.96,.13);
  box(m,mat("wood"),x,.918,z,b.w-.10,.095,b.d-.09);
  box(m,mat("frame"),x,1.445,z+.111,b.w-.14,1.03,.121);
  box(m,mat("edge"),x,1.445,z+.038,b.w-.205,.94,.031);
  rect(m,"panel",at,0,1.445,b.w-.225,.93,.004);
  for(const u of [-2.215,2.215])for(const y of [1.02,1.865])disk(m,"rail",at,u,y,.020,.008);
  box(m,mat("edge"),x,.855,z-.477,b.w-.15,.224,.040);
  // A cut ridge follows the incline behind the line, with the same station engravings repeated below.
  const ridge=[[-2.19,1.239],[-1.78,1.32],[-1.36,1.265],[-.99,1.326],[-.76,1.412],[-.41,1.345],
    [-.11,1.434],[.20,1.474],[.48,1.627],[.69,1.57],[1.09,1.717],[1.44,1.69],[1.89,1.888],[2.19,1.75]];
  for(let i=1;i<ridge.length;i++){
    const low=p=>[p[0],1.037+.72*(p[1]-1.207)];
    const a=low(ridge[i-1]),c=low(ridge[i]);polygon(m,"ridge",at,[[a[0],1.037],[c[0],1.037],c,a],.006);
  }
  for(const [i,kind] of ["valley","summit"].entries()){
    const [u,level]=route[i],dir=i?1:-1;
    // Locate each station beside its stop; leave a clear sightline to the wheels and brass cabin.
    station(m,kind,(a,y,d)=>at(u+dir*.45+a,(i?1.16:1.035)+y,d+.004),.605,false);
    const reference=(a,y,d)=>[x+u+a,.858+y,z-(b.d-.09)/2-.012-d];
    rect(m,"plate",reference,0,0,1.03,.198,.001);
    rect(m,"ref",reference,-.348,0,.23,.164,.003);
    station(m,kind,(a,y,d)=>reference(-.347+a,-.068+y,d+.003),.177,true);
    word(m,kind.toUpperCase(),(a,y,d)=>reference(.098+a,y,d+.004),.023);
    for(const h of [-.045,.045])disk(m,"brassEdge",reference,.46,h,.010,.005);
    disk(m,"rail",at,u,level,.052,.023);disk(m,"bright",at,u,level,.031,.025);
  }
  const cables=(u,y,d)=>[x+u,y,z-.249-d];
  const rise=(route[1][1]-route[0][1])/(route[1][0]-route[0][0]);
  strut(m,mat("rail"),cables(-1.54,route[0][1]-.39*rise,.004),cables(1.54,route[1][1]+.39*rise,.004),.022,.023);
  for(const [u,y] of route){
    strut(m,mat("edge"),at(u,y,.023),cables(u,y,.012),.035);
    strut(m,mat("frame"),at(u,y-.088,.030),cables(u,y-.008,.004),.018);
  }
  return m;
}
const bench=study.addedBlocks.find(b=>b.id==="dispatch-route-counter"),frame=buildDispatchBench(bench),shell=buildDispatchShell(study);
const markers=[carrier(bench,0),carrier(bench,1)];
const decorate=base=>{
  const instances=[...base.instances,...[shell,frame,markers[0]].map(m=>instance(m.id,0,0,0))];
  const allMaterials={...base.materials,...dispatchShellMaterials,...materials};
  const pair=markers.map(marker=>({...base,materials:allMaterials,instances,meshes:[...base.meshes,shell,frame,marker],
    dispatchStudyScene:position=>pair[position===2?1:0]}));
  if(base.prepareBackground){let ready;pair.forEach((v,i)=>v.prepareBackground=async()=>{
    ready??=Promise.resolve(base.prepareBackground()).then(s=>s===base?pair:decorate(s));return (await ready)[i];});}
  return pair;
};
export const worldScene=decorate(works)[0];

