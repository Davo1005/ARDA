// Load in place of the Kiln Arcade scene; the query below reads the original scene.
import {worldScene as arcade} from "/assets/worlds/kiln-arcade/scene.js?mosaic-base";
import {box,face,instance,mesh,strut} from "/assets/depot/geometry.js";
import study from "./route-study.json" with {type:"json"};
import {buildMosaicWorkshop,mosaicWorkshopMaterials} from "./workshop-shell.scene.js";

const colors={
  oak:"#a17b53",endgrain:"#796148",foot:"#645142",bronze:"#bb9960",
  mortar:"#a39179",socket:"#5c5147",tooth:"#928370",chalk:"#ead4a4",
  umber:"#775543",biscuit:"#b88354",amber:"#e4a346",honey:"#ffc469",ochre:"#d99242",
  loose:"#f2ac4a",seated:"#f2ac4a",glint:"#f6cf89",
  blue:"#30688a",cobalt:"#315375",azure:"#48839a",rim:"#c5a482",slate:"#354a4d"
};
const mat=k=>"tessera-"+k;
export const mosaicBenchMaterials=Object.fromEntries(Object.entries(colors).map(([k,color])=>[mat(k),{color}]));
const tau=2*Math.PI, rise=.85, run=Math.sqrt(1-rise*rise);
const at=(angle,r,s=0)=>[r*Math.cos(angle)-s*Math.sin(angle),r*Math.sin(angle)+s*Math.cos(angle)];
const mean=points=>points.reduce(([x,y],[u,v])=>[x+u/points.length,y+v/points.length],[0,0]);
const rect=(l,b,r,t)=>[[l,b],[r,b],[r,t],[l,t]];
function project(x,z){
  return ([u,v],lift=0)=>[x+u,1.354+rise*v+run*lift,z+run*v-rise*lift];
}
function flat(m,P,key,poly,z){
  face(m,mat(key),poly.map(p=>P(p,z)).reverse());
}
function inset(poly,gap){
  const [u,v]=mean(poly);
  return poly.map(([x,y])=>{
    const d=Math.hypot(x-u,y-v),s=(d-gap)/d;
    return [u+(x-u)*s,v+(y-v)*s];
  });
}
// Each tessera has cut biscuit sides, a small bevel and a recessed mortar joint around it.
function stone(m,P,poly,key,bottom=.015,top=.039){
  const cap=inset(poly,.0036);
  for(let j=0;j<poly.length;j++){
    const k=(j+1)%poly.length;
    face(m,mat("biscuit"),[P(poly[k],bottom),P(poly[j],bottom),P(poly[j],top-.004),P(poly[k],top-.004)]);
    face(m,mat(key),[P(poly[k],top-.004),P(poly[j],top-.004),P(cap[j],top),P(cap[k],top)]);
  }
  flat(m,P,key,cap,top);
}
const radial=[.110,.172,.263,.328,.395,.462];
const lower=[-.012,-.029,-.058,-.069,-.042,.002];
const upper=[.014,.034,.069,.079,.062,.022];
function petal(angle){
  return [...radial.map((r,i)=>at(angle,r,lower[i])),...radial.map((r,i)=>at(angle,r,upper[i])).reverse()];
}
function petalStamp(m,P,angle){
  const a=at(angle,.227,.026),b=at(angle,.355,.041),c=at(angle,.329,.049);
  flat(m,P,"glint",[a,b,c],.0436);
}
function looseMount(m,P){
  // The shallow sorting pocket has a toe stop under the loose tile.
  stone(m,P,rect(.670,-.197,.974,.222),"slate",.005,.022);
  stone(m,P,rect(.678,-.192,.969,-.165),"bronze",.022,.063);
  const slot=petal(Math.PI/2);
  const Loose=(p,h=0)=>P([.825+p[0],p[1]-.277],.014+h);
  stone(m,Loose,slot,"loose",.008,.043);
  petalStamp(m,Loose,Math.PI/2);
}
function finishPetal(m,P,k){
  const angle=k*tau/8,poly=petal(angle);
  stone(m,P,poly,k===1?"seated":["honey","amber","ochre"][k%3],.008,.043);
  petalStamp(m,P,angle);
}
function opening(m,P,k){
  const angle=k*tau/8,poly=petal(angle);
  flat(m,P,"socket",poly,.008);
  // Three teeth left by the mortar comb, below the finished ceramic surface.
  for(const t of [.222,.276,.330]){
    const a=at(angle,t,-.023),b=at(angle,t+.018,.039),c=at(angle,t+.023,.038),d=at(angle,t+.005,-.026);
    flat(m,P,"tooth",[a,b,c,d],.0087);
  }
}
function rosette(m,P,complete){
  flat(m,P,"mortar",rect(-.650,-.650,.650,.650),.004);
  for(let k=0;k<8;k++){
    const a=k*tau/8;
    for(let j=0;j<radial.length-1;j++)for(const side of [-1,1]){
      const inner=side===1?upper:lower;
      const a0=at(a,radial[j],inner[j]),a1=at(a,radial[j+1],inner[j+1]);
      const edge=r=>at(a,r,side*r*Math.tan(Math.PI/8));
      const piece=[a0,a1,edge(radial[j+1]),edge(radial[j])];
      if(side<0)piece.reverse();
      stone(m,P,inset(piece,.005),["blue","cobalt","azure"][(j+k+(side===1?1:0))%3]);
    }
    if(!complete&&k===1)opening(m,P,k);else finishPetal(m,P,k);
  }
  const disc=(n,r)=>Array.from({length:n},(_,i)=>at(tau*i/n,r));
  stone(m,P,disc(12,.105),"honey",.010,.044);
  stone(m,P,disc(8,.049),"cobalt",.044,.050);
  // The inner and outer octagons align with the blue field. The last ring fills a square.
  function boundary(a,r,n){
    const span=tau/n,rel=((a+span/2)%span+span)%span-span/2;
    return at(a,r/Math.cos(rel));
  }
  const rings=[[.465,8],[.509,8],[.563,8],[.640,4]];
  for(let row=0;row<3;row++)for(let i=0;i<32;i++){
    const a0=i*tau/32,a1=(i+1)*tau/32,b0=rings[row],b1=rings[row+1];
    const tile=[boundary(a0,...b0),boundary(a0,...b1),boundary(a1,...b1),boundary(a1,...b0)];
    const color=row===0?i%4===0?"amber":"chalk":row===1?i%2?"blue":"azure":i%3?"rim":"chalk";
    stone(m,P,inset(tile,.006),color,.009,.037);
  }
}
export function buildMosaicBench(bank){
  const m=mesh("kiln-setters-mosaic-study"),x=bank.x,z=bank.z;
  for(const dx of [-1.92,0,1.92])for(const dz of [-.39,.36])box(m,mat("endgrain"),x+dx,.35,z+dz,.10,.70,.10);
  for(const dx of [-1.94,0,1.94]){
    strut(m,mat("foot"),[x+dx,.16,z-.34],[x+dx,.65,z+.34],.065,.065);
  }
  box(m,mat("endgrain"),x,.65,z-.406,bank.w-.07,.11,.10);
  for(let j=0;j<6;j++)box(m,mat(j%3===1?"endgrain":"oak"),x,.733,z-.445+j*.178,bank.w-.03,.065,.174);
  for(const side of [-1,1]){
    const cx=x+side*1.10,P=project(cx,z);
    const board=rect(-1.02,-.676,1.014,.676);
    flat(m,P,"oak",board,0);
    face(m,mat("endgrain"),board.map(p=>P(p,-.036)));
    for(let i=0;i<4;i++){
      const j=(i+1)%4;
      face(m,mat("endgrain"),[P(board[i],-.036),P(board[j],-.036),P(board[j]),P(board[i])]);
    }
    for(const dx of [-.92,.92])for(const v of [-.60,.60]){
      const pin=Array.from({length:8},(_,i)=>[dx+.018*Math.cos(i*tau/8),v+.018*Math.sin(i*tau/8)]);
      flat(m,P,"bronze",pin,.001);
    }
    for(const dx of [-.83,.83]){
      strut(m,mat("endgrain"),[cx+dx,.76,z+.417],P([dx,.54],-.060),.075,.070);
      strut(m,mat("foot"),P([dx,-.675],-.045),P([dx,.675],-.045),.070,.065);
    }
    for(const [l,b,r,t] of [[-.680,-.676,-.654,.674],[.654,-.676,.680,.674],[-.654,-.676,.654,-.655],[-.654,.655,.654,.676]]){
      stone(m,P,rect(l,b,r,t),"bronze",0,.025);
    }
    rosette(m,P,side===1);
    if(side===-1)looseMount(m,P);
  }
  return m;
}
const bench=buildMosaicBench(study.addedBlocks.find(b=>b.id==="mosaic-setting-counter")),shell=buildMosaicWorkshop(study);
export const worldScene={...arcade,materials:{...arcade.materials,...mosaicWorkshopMaterials,...mosaicBenchMaterials},
  meshes:[...arcade.meshes,shell,bench],instances:[...arcade.instances,instance(shell.id,0,0,0),instance(bench.id,0,0,0)]};
