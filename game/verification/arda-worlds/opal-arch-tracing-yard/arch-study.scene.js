// Isolated Opal study. Serve this module as the world's scene, keep the original
// scene at the query URL, and serve the sibling route-study.json from this folder.
import {worldScene as original} from "./scene.js?tracing-base";
import study from "./route-study.json" with {type:"json"};
import {box,face,instance,mesh,strut} from "/assets/depot/geometry.js";

const palette={
  timber:"#80684f",trestle:"#655443",edge:"#b39770",end:"#9a7e58",peg:"#5f4d3e",
  shell:"#d8c7a5",cream:"#efe1bf",key:"#c5874f",limb:"#aa9d82",pore:"#b5a383",
  ring:"#7c7261",rule:"#7f7d73",graphite:"#454948",brown:"#976947",paper:"#f1e6c8",
  paperEdge:"#d9caa4",slate:"#626d69",clip:"#ac8d5f",cord:"#725b42",bob:"#bd8849",bobDark:"#9c6838"
};
const mat=name=>"tracing-"+name;
export const tracingMaterials=Object.fromEntries(Object.entries(palette).map(([s,color])=>[mat(s),{color}]));
const radius=.78,intrados=.56,spring=1.06,faceZ=8.04,stoneX=23.15,paperX=20.85;
const W=(cx,r,a,z=faceZ)=>[cx+Math.cos(a)*r,spring+Math.sin(a)*r,z];
const TAU=2*Math.PI,sectors=7;
const block=(m,k,...args)=>box(m,mat(k),...args);
const draw=(m,k,pts)=>face(m,mat(k),pts);
const stick=(m,k,a,b,w,d=w)=>strut(m,mat(k),a,b,w,d);
function flatLine(m,name,a,b,w){
  const dx=b[0]-a[0],dy=b[1]-a[1],l=Math.hypot(dx,dy),nx=-dy*w/(2*l),ny=dx*w/(2*l);
  const edge=(p,k)=>[p[0]+k*nx,p[1]+k*ny,p[2]];
  draw(m,name,[edge(a,-1),edge(b,-1),edge(b,1),edge(a,1)]);
}
function sector(m,index){
  const colour=index===3?"key":index%2?"cream":"shell";
  const a=index*Math.PI/sectors,b=(index+1)*Math.PI/sectors;
  // Each joint has an actual opening. The visible half-gap remains centered on the full-size tracing.
  const gap=.006,start=a+(index===0?0:gap),end=b-(index===sectors-1?0:gap);
  // Thin dressed front arris, curved intrados and extrados, and real stone depth.
  const sample=(r,t,g=0,z=faceZ)=>W(stoneX,r,(start+g)+(end-start-2*g)*t,z);
  const n=5,edge=.007,zRear=faceZ-.29;
  for(let i=0;i<n;i++){
    const t=i/n,u=(i+1)/n;
    draw(m,colour,[sample(intrados+edge,t,.006),sample(radius-edge,t,.006),sample(radius-edge,u,.006),sample(intrados+edge,u,.006)]);
    for(const [r,dr] of [[intrados,edge],[radius,-edge]]){
      const p=sample(r,t,0,faceZ-.008),q=sample(r,u,0,faceZ-.008);
      draw(m,colour,[sample(r+dr,t,.006),p,q,sample(r+dr,u,.006)]);
      draw(m,colour,[p,sample(r,t,0,zRear),sample(r,u,0,zRear),q]);
    }
    draw(m,colour,[sample(intrados,t,0,zRear),sample(intrados,u,0,zRear),sample(radius,u,0,zRear),sample(radius,t,0,zRear)]);
  }
  for(const t of [0,1]){
    draw(m,colour,[sample(intrados+edge,t,.006),sample(radius-edge,t,.006),sample(radius,t,0,faceZ-.008),sample(intrados,t,0,faceZ-.008)]);
    draw(m,colour,[sample(intrados,t,0,faceZ-.008),sample(radius,t,0,faceZ-.008),sample(radius,t,0,zRear),sample(intrados,t,0,zRear)]);
  }
  // Fine interruptions cut into the exposed face, following each mason's dressing angle.
  for(let j=0;j<5;j++){
    const a0=start+(end-start)*(.19+((j*3+index)%7)*.075),r=.601+.022*((j+index)%6);
    const x=stoneX+Math.cos(a0)*r,y=spring+Math.sin(a0)*r,w=.010+.002*(j%3);
    draw(m,index===3?"bobDark":"pore",[[x-w,y,faceZ+.0008],[x-w*.2,y+.002,faceZ+.0008],[x+w,y+.004,faceZ+.0008],[x+w*.25,y+.0002,faceZ+.0008]]);
  }
}
function originalArch(m){
  for(const sign of [-1,1]){
    const x=stoneX+sign*(radius+intrados)/2;
    block(m,"limb",x,.982,faceZ-.145,.274,.156,.338);
    block(m,"cream",x,1.042,faceZ-.146,.288,.036,.353);
  }
  for(let i=0;i<sectors;i++)sector(m,i);
}
const F=(x,y,z=faceZ+.007)=>[paperX+x,y,z];
function sheet(m){
  block(m,"timber",paperX,1.45,faceZ-.041,1.79,1.168,.054);
  block(m,"paperEdge",paperX,1.45,faceZ-.008,1.730,1.160,.019);
  draw(m,"paper",[F(-.85,.891,.004+faceZ),F(.849,.891,faceZ+.004),F(.849,1.988,faceZ+.004),F(-.828,1.988,faceZ+.004),F(-.85,1.966,faceZ+.004)]);
  for(const side of [-1,1]){
    block(m,"slate",paperX+side*.742,1.993,faceZ+.019,.090,.043,.027);
    flatLine(m,"rule",F(side*.821,.97),F(side*.821,1.92),.0036);
  }
  // The tracing is full-scale; both circles and the six internal bed joints share the stone's polar grid.
  for(const r of [intrados,radius]){
    for(let j=0;j<sectors*5;j++)flatLine(m,"graphite",W(paperX,r,j*Math.PI/(sectors*5),faceZ+.008),W(paperX,r,(j+1)*Math.PI/(sectors*5),faceZ+.008),.009);
  }
  flatLine(m,"rule",F(-.805,spring,faceZ+.009),F(.805,spring,faceZ+.009),.007);
  for(let j=0;j<=sectors;j++){
    const a=j*Math.PI/sectors;
    flatLine(m,"graphite",W(paperX,intrados,a,faceZ+.010),W(paperX,radius,a,faceZ+.010),.013);
    if(j>0&&j<sectors){
      for(let n=0;n<4;n++)flatLine(m,"rule",W(paperX,.07+n*.113,a,faceZ+.009),W(paperX,.142+n*.113,a,faceZ+.009),.0045);
      flatLine(m,"brown",W(paperX,radius+.012,a,faceZ+.010),W(paperX,radius+.040,a,faceZ+.010),.007);
    }
  }
  const z=faceZ+.015;
  for(let i=0;i<16;i++)flatLine(m,"graphite",W(paperX,.033,i*TAU/16,z),W(paperX,.033,(i+1)*TAU/16,z),.006);
  flatLine(m,"graphite",F(0,spring-.067,z),F(0,spring+.067,z),.0065);
  flatLine(m,"graphite",F(-.067,spring,z),F(.067,spring,z),.0065);
  // A taut cord and turned plumb bob suspend in front of the tracing, stopping just over the compass center.
  block(m,"clip",paperX,1.974,faceZ+.031,.066,.044,.054);
  stick(m,"cord",F(0,1.965,faceZ+.048),F(0,1.209,faceZ+.048),.007);
  const ring=(r,y)=>Array.from({length:8},(_,i)=>[paperX+r*Math.cos(i*TAU/8),y,faceZ+.048+r*Math.sin(i*TAU/8)]);
  const top=ring(.014,1.210),wide=ring(.038,1.174),mid=ring(.034,1.155),tip=F(0,1.091,faceZ+.048);
  for(let i=0;i<8;i++){const j=(i+1)%8;draw(m,"bob",[top[i],wide[i],wide[j],top[j]]);draw(m,"bobDark",[wide[i],mid[i],mid[j],wide[j]]);draw(m,"bob",[mid[i],tip,mid[j]]);}
}
export function buildArchBench(b){
  const m=mesh("opal-arch-tracing-study-bench"),top=.904;
  block(m,"end",b.x,top-.070,b.z,b.w-.06,.116,b.d-.04);
  for(let j=0;j<6;j++)block(m,"timber",b.x,top-.012,b.z+(j-2.5)*.157,b.w-.08,.024,.152);
  for(const sx of [-1,1])for(const sz of [-1,1]){
    const x=b.x+sx*(b.w/2-.24),z=b.z+sz*.322;block(m,"trestle",x,.405,z,.129,.81,.13);
    if(sz===1){block(m,"peg",x,.753,z+.073,.039,.039,.018);stick(m,"edge",[x,.31,z],[x-sx*.54,.805,z],.070);}
  }
  block(m,"timber",b.x,.738,b.z+.355,b.w-.29,.17,.092);
  block(m,"edge",b.x,.770,b.z+.402,b.w-.31,.024,.012);
  for(const sx of [-1,1]){
    const x=paperX+sx*.63;stick(m,"trestle",[x,.901,faceZ-.18],[x,1.75,faceZ-.083],.066);
  }
  originalArch(m);sheet(m);return m;
}

function enclosure(study){
  const m=mesh("opal-arch-tracing-study-terrace");
  const shell=(paint,x,y,z,w,h,d)=>box(m,paint,x,y,z,w,h,d);
  for(const b of study.addedBlocks.filter(b=>b.kind==="wall")){
    const rear=b.id==="tracing-south-wall",wide=b.w>b.d,length=wide?b.w:b.d;
    const timber=b.id==="tracing-east-wall",base=rear?1.98:.77;
    shell("stoneShade",b.x,.17,b.z,b.w,.34,b.d);
    shell("limestone",b.x,(base+.34)/2,b.z,b.w,base-.34,b.d);
    shell("springer",b.x,base+.026,b.z,b.w,.052,b.d);
    // Slatted upper panels bring in light through the sheltered workline without closing either gate.
    const count=Math.max(2,Math.ceil(length/.42));
    for(let i=0;i<count;i++){
      const dist=length*(i+.5)/count-length/2;
      shell(timber?"bronze":"patina",b.x+(wide?dist:0),(base+2.76)/2,b.z+(wide?0:dist),
        wide?.039:.075,2.76-base,wide?.075:.039);
    }
    shell("bronze",b.x,2.767,b.z,b.w,.066,b.d);
  }
  for(const door of study.addedDoors){
    const alongX=door.axis==="x";
    shell("springer",door.x,(door.height+2.8)/2,door.z,alongX?door.width:.18,2.8-door.height,alongX?.18:door.width);
  }
  const {west,east,south,north}=study.footprint;
  face(m,"slate",[[west,.002,south],[west,.002,north],[east,.002,north],[east,.002,south]]);
  const L=east-west,D=north-south;
  for(let j=0;j<5;j++)for(let i=0;i<7;i++){
    const l=west+(i+.5)*L/7,r=south+(j+.5)*D/5;
    shell((i+j)%5===0?"limestone":"walk",l,.012,r,L/7-.025,.014,D/5-.024);
  }
  // High lean-to over the stone bank. The rest of the court is open to the sky.
  const roof=(z)=>3.06-(z-6.90)*.10;
  const eaveTops=[6.90,9.22].map(z=>roof(z));
  face(m,"patina",[[west,eaveTops[0],6.9],[west,eaveTops[1],9.22],[east,eaveTops[1],9.22],[east,eaveTops[0],6.9]]);
  for(let i=0;i<6;i++){
    const x=west+L*(i+.15)/5.3;
    strut(m,"bronze",[x,3.08,6.9],[x,2.85,9.22],.052,.035);
  }
  return m;
}
const counter=study.addedBlocks.find(b=>b.id==="tracing-setting-bench");
const bench=buildArchBench(counter),terrace=enclosure(study);
export const worldScene={...original,materials:{...original.materials,...tracingMaterials},meshes:[...original.meshes,terrace,bench],
  instances:[...original.instances,instance(terrace.id,0,0,0),instance(bench.id,0,0,0)]};
