// Browser-only study. The query preserves the original Montréal scene.
import {worldScene as montreal} from "./scene.js?transom-base";
import {box,face,instance,mesh,strut} from "/assets/depot/geometry.js";
import study from "./route-study.json" with {type:"json"};
import {openTransomWorkshop,buildTransomShell,transomShellMaterials} from "./workshop-shell.scene.js";

const pigment={
  plank:"#916b4d",apron:"#75543f",edge:"#b79a71",iron:"#596466",bracket:"#807667",
  frame:"#634338",bead:"#ac8057",lead:"#3b4141",crown:"#67706b",vein:"#444b48",tin:"#aaa998",
  pad:"#88765d",paper:"#efe5c6",paperEdge:"#cfbd9d",graphite:"#4e5150",pencil:"#777364",
  drawnVein:"#484b4a",pin:"#af814a",rub:"#bcb095",wax:"#a1694f",chalk:"#c6bca2"
};
const key=n=>"transom-"+n;
export const transomMaterials=Object.fromEntries(Object.entries(pigment).map(([n,color])=>[key(n),{color}]));
const tau=2*Math.PI,centerY=1.6,halfW=.690,halfH=.527,heart=[-.018,-.185];
const at=(a,d)=>[heart[0]+Math.cos(a)*d,heart[1]+Math.sin(a)*d];
const lerp=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t);
const degrees=a=>a*Math.PI/180;
// A single full-scale cut line for both the cartoon and the lead perimeter.
// The short inward step at 17 degrees occurs on only the right-hand lobe.
const cuts=[
  [-90,.123],[-74,.113],[-35,.268],[-30,.218],[-14,.409],[-5,.352],[6,.530],[13,.505],
  [17,.397],[22,.493],[30,.405],[42,.623],[52,.333],[60,.290],[70,.499],[77,.448],
  [87,.661],[101,.458],[108,.540],[120,.301],[128,.358],[140,.604],[148,.414],
  [158,.512],[164,.425],[176,.528],[182,.394],[193,.441],[201,.281],[211,.296],[239,.162],[254,.109]
].map(([deg,r])=>({deg,point:at(degrees(deg),r)}));
const veins=[42,87,140].map(deg=>cuts.find(p=>p.deg===deg).point);
const lower=cuts[0].point;
const stem=[[lower[0]-.019,lower[1]+.010],[-.121,-.454],[-.091,-.465],[lower[0]+.015,lower[1]+.007]];
const rectangle=[[-halfW,-halfH],[halfW,-halfH],[halfW,halfH],[-halfW,halfH]];
const paint=(m,P,k,poly,h)=>face(m,key(k),poly.map(p=>P(p,h)).reverse());
function mount(x,z){return ([u,v],h=0)=>[x+u,centerY+v,z-h];}

function ribbon(model,P,a,b,w,h,finish){
  const len=Math.hypot(b[0]-a[0],b[1]-a[1]),ox=-(b[1]-a[1])*w/(2*len),oy=(b[0]-a[0])*w/(2*len);
  const sides=(p,sign)=>[p[0]+sign*ox,p[1]+sign*oy];
  paint(model,P,finish,[sides(a,-1),sides(b,-1),sides(b,1),sides(a,1)],h);
}
function came(model,P,a,b,w,finish){
  const len=Math.hypot(b[0]-a[0],b[1]-a[1]),dx=-(b[1]-a[1])*w/(2*len),dy=(b[0]-a[0])*w/(2*len);
  for(const sign of [-1,1]){
    const outer=p=>[p[0]+sign*dx,p[1]+sign*dy],rim=p=>[p[0]+sign*dx*.47,p[1]+sign*dy*.47];
    face(model,key(sign===1?"crown":"lead"),[P(outer(a),.006),P(outer(b),.006),P(rim(b),.012),P(rim(a),.012)]);
  }
  ribbon(model,P,a,b,w*.49,.012,finish);
}
function disc(model,P,c,r,h,finish){
  paint(model,P,finish,Array.from({length:10},(_,i)=>[c[0]+r*Math.cos(tau*i/10),c[1]+r*Math.sin(tau*i/10)]),h);
}
function outside(angle){
  const dx=Math.cos(angle),dy=Math.sin(angle);
  const tx=((dx>=0?halfW:-halfW)-heart[0])/dx,ty=((dy>=0?halfH:-halfH)-heart[1])/dy;
  return at(angle,Math.min(tx,ty));
}
function raySegment(angle,p,q){
  const d=[Math.cos(angle),Math.sin(angle)],a=[p[0]-heart[0],p[1]-heart[1]],e=[q[0]-p[0],q[1]-p[1]];
  return at(angle,(a[0]*e[1]-a[1]*e[0])/(d[0]*e[1]-d[1]*e[0]));
}
function patternSectors(){
  const nodes=[...cuts];
  // Insert exact rectangle corners into the annulus while retaining each authored cut.
  for(const corner of rectangle){
    const a=Math.atan2(corner[1]-heart[1],corner[0]-heart[0]);let deg=a*180/Math.PI;if(deg< -90)deg+=360;
    const i=cuts.findIndex(n=>n.deg>deg),next=i<0?0:i,p=cuts[(next-1+cuts.length)%cuts.length],q=cuts[next];
    nodes.push({deg,point:raySegment(a,p.point,q.point)});
  }
  return nodes.sort((p,q)=>p.deg-q.deg);
}
// Panes use the renderer's native alpha pass against the open north light well.
const sectors=patternSectors(),leadBreaks=[-35,6,42,87,140,176,211];
const ruby=[162,56,58],amber=[233,139,50],vermilion=[197,71,53],carmine=[183,63,55];
function makeGlass(P){
  const panes=[];
  for(let i=0;i<sectors.length;i++){
    const a=sectors[i],b=sectors[(i+1)%sectors.length],outerA=outside(degrees(a.deg)),outerB=outside(degrees(b.deg));
    const quadrant=leadBreaks.filter(deg=>deg<=a.deg).length;
    const leafColour=a.deg<42?ruby:a.deg<87?amber:a.deg<140?vermilion:carmine;
    panes.push({points:[heart,a.point,b.point].map(p=>P(p)),color:leafColour,opacity:.88});
    const pale=[[153,188,180],[214,199,153],[162,201,197],[199,190,157]];
    panes.push({points:[a.point,outerA,outerB,b.point].map(p=>P(p)),color:pale[quadrant%4],opacity:.38});
  }
  panes.push({points:stem.map(p=>P(p,.001)),color:[219,147,72],opacity:.91});
  // A few irregular drawn striations stay inside their panes and catch the light.
  for(const [u,v,length] of [[-.30,-.072,.087],[-.272,-.063,.050],[-.095,.044,.067],[.059,.103,.040],[.102,.129,.051],[.246,-.088,.080],[.268,-.078,.054]]){
    const strand=[[u,v],[u+length*.46,v+.011],[u+length,v+.014],[u+length*.55,v+.018],[u+.012,v+.005]];
    panes.push({points:strand.map(p=>P(p,.0012)),color:[245,210,148],opacity:.23});
  }
  return panes;
}
function drawing(model,P,paper){
  const join=(a,b,w=.014,vein=false)=>paper?ribbon(model,P,a,b,w,.006,vein?"drawnVein":"graphite"):came(model,P,a,b,w,vein?"vein":"lead");
  for(let i=0;i<cuts.length;i++)join(cuts[i].point,cuts[(i+1)%cuts.length].point);
  for(const tip of veins)join(heart,tip,.021,true);
  for(let i=0;i<stem.length-1;i++)join(stem[i],stem[i+1],.012);
  for(const deg of leadBreaks){
    const p=cuts.find(n=>n.deg===deg).point;
    join(p,outside(degrees(deg)),.012);
  }
  // The stem joins the central solder knot. This short line is separate from the three main veins.
  join(heart,lower,.015);
  for(let i=0;i<4;i++)join(rectangle[i],rectangle[(i+1)%4],.014);
  if(!paper){
    disc(model,P,heart,.023,.013,"tin");
    for(const tip of veins)disc(model,P,tip,.013,.013,"tin");
  }else{
    for(const u of [-.647,.647])for(const v of [-.484,.484]){
      ribbon(model,P,[u-.017,v],[u+.017,v],.003,.0065,"pencil");
      ribbon(model,P,[u,v-.017],[u,v+.017],.003,.0065,"pencil");
    }
    // Two fine pencil ticks register the return cut at the asymmetric notch.
    for(const i of [7,9]){
      const c=cuts[i].point;
      ribbon(model,P,[c[0]+.009,c[1]+.010],[c[0]+.035,c[1]+.031],.0035,.0066,"pencil");
    }
    for(const [u,v,code] of [[.165,-.090,1],[.121,.087,2],[-.112,.071,3],[-.247,-.127,4]]){
      for(let i=0;i<code;i++)ribbon(model,P,[u+i*.014,v-.012],[u+i*.014+.005,v+.013],.0032,.0067,"pencil");
    }
  }
}
export function buildTransomBench(bank){
  const model=mesh("montreal-transom-workbench-study"),cx=bank.x,z=bank.z+.13;
  for(const x of [cx-1.82,cx,cx+1.82])for(const dz of [-.312,.293])box(model,key("apron"),x,.377,bank.z+dz,.103,.754,.094);
  box(model,key("apron"),cx,.676,bank.z-.330,bank.w-.078,.12,.091);
  for(let i=0;i<5;i++)box(model,key(i===0?"edge":"plank"),cx,.791,bank.z-.330+i*.164,bank.w-.019,.074,.159);
  const left=mount(cx-1.03,z),right=mount(cx+1.03,z);
  for(const side of [-1,1]){
    const x=cx+side*1.03,paper=side===1,P=paper?right:left;
    for(const du of [-.60,.60]){
      box(model,key("bracket"),x+du,.918,z+.01,.081,.186,.138);
      strut(model,key("iron"),[x+du,.826,z-.30],[x+du,1.13,z+.018],.022,.028);
    }
    for(const du of [-.737,.737])box(model,key("frame"),x+du,centerY,z+.014,.046,1.20,.070);
    for(const dv of [-.572,.572])box(model,key("frame"),x,centerY+dv,z+.014,1.43,.056,.070);
    if(paper){
      box(model,key("pad"),x,centerY,z+.031,1.425,1.115,.047);
      paint(model,P,"paper",[[-.706,-.548],[.698,-.550],[.711,-.534],[.708,.548],[-.705,.548]],.0015);
      for(const u of [-.668,.666])for(const v of [-.507,.505])disc(model,P,[u,v],.010,.009,"pin");
    }
    drawing(model,P,paper);
  }
  return {model,panes:makeGlass(left)};
}
const bank=study.addedBlocks.find(b=>b.id==="transom-assembly-bench");
const {model,panes}=buildTransomBench(bank),shell=buildTransomShell(study);
function decorate(source){
  const base=openTransomWorkshop(source,study);
  return {...base,materials:{...base.materials,...transomShellMaterials,...transomMaterials},meshes:[...base.meshes,shell,model],
    instances:[...base.instances,instance(shell.id,0,0,0),instance(model.id,0,0,0)],
    viewFaces(camera,eye,context){
      const old=base.viewFaces?.(camera,eye,context)??[];
      return Math.abs(camera.x-bank.x)<17 && Math.abs(camera.z-bank.z)<19 ? old.concat(panes) : old;
    }};
}
export const worldScene=decorate(montreal);
if(montreal.prepareBackground)worldScene.prepareBackground=async()=>decorate(await montreal.prepareBackground());
