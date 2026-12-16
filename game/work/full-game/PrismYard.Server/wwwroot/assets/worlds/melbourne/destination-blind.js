import {box,face,mesh,strut} from "../../depot/geometry.js";

const colors={blindWood:"#937351",blindEnd:"#6f5640",blindEnamel:"#405b55",blindEdge:"#74877a",
  blindInk:"#252e31",blindSelvedge:"#978975",blindBrass:"#bb955e",blindLight:"#e2bc7b",
  blindLetter:"#f6e9c9",blindArcade:"#79a79a",blindPress:"#c58665",blindWhite:"#f5e8c9",
  blindShaft:"#747b74",blindCord:"#cab895",blindLayer:"#867d6a"};
export const destinationBlindMaterials=Object.freeze(Object.fromEntries(
  Object.entries(colors).map(([id,color])=>[id,Object.freeze({color})])
));
const centerZ=-22,axisX=-27.092,R=.133,centerY=1.476,half=.490,tau=2*Math.PI;
const p=(u,y,x)=>[x,y,centerZ+u];
function block(m,mat,u,y,x,w,h,d){box(m,mat,...p(u,y,x),d,h,w);}
function axle(m,mat,u0,u1,y,x,r,n=18){
  const ring=(u,i)=>p(u,y+r*Math.sin(i*tau/n),x+r*Math.cos(i*tau/n));
  for(let i=0;i<n;i++)face(m,mat,[ring(u0,i),ring(u1,i),ring(u1,i+1),ring(u0,i+1)]);
  face(m,mat,Array.from({length:n},(_,i)=>ring(u0,i)));
  face(m,mat,Array.from({length:n},(_,i)=>ring(u1,-i)));
}
// Distance v follows the centre of the cloth from the window onto the two wound drums.
function fabric(u,v,layer=0){
  if(Math.abs(v)<=half)return p(u,centerY+v,axisX+R+layer);
  const sign=Math.sign(v),angle=(Math.abs(v)-half)/R;
  const r=R-.0021*angle/tau+layer;
  return p(u,centerY+sign*(half+r*Math.sin(angle)),axisX+r*Math.cos(angle));
}
function rectangle(m,mat,u,v,w,h,project){
  face(m,mat,[[u-w/2,v-h/2],[u+w/2,v-h/2],[u+w/2,v+h/2],[u-w/2,v+h/2]].map(a=>project(...a)));
}
const alphabet={
 A:["01110","10001","10001","11111","10001","10001","10001"],C:["01111","10000","10000","10000","10000","10000","01111"],
 D:["11110","10001","10001","10001","10001","10001","11110"],E:["11111","10000","10000","11110","10000","10000","11111"],
 F:["11111","10000","10000","11110","10000","10000","10000"],G:["01111","10000","10000","10111","10001","10001","01110"],
 H:["10001","10001","10001","11111","10001","10001","10001"],I:["111","010","010","010","010","010","111"],
 L:["10000","10000","10000","10000","10000","10000","11111"],N:["10001","11001","11001","10101","10011","10011","10001"],
 P:["11110","10001","10001","11110","10000","10000","10000"],R:["11110","10001","10001","11110","10100","10010","10001"],
 S:["01111","10000","10000","01110","00001","00001","11110"],T:["11111","00100","00100","00100","00100","00100","00100"],
 W:["10001","10001","10001","10101","10101","11011","10001"]
};
function word(m,text,left,v,sx,sy,project){
  let u=left;
  for(const c of text){
    const g=alphabet[c];
    for(const [i,row] of g.entries())for(const run of row.matchAll(/1+/g)){
      const w=run[0].length*sx;
      rectangle(m,"blindLetter",u+run.index*sx+w/2,v+(3-i)*sy,w,sy,project);
    }
    u+=(g[0].length+1)*sx;
  }
}
function legend(m,index,offset){
  const paint=(u,v)=>fabric(u,v+offset,.0026);
  const ink=(mat,pts)=>face(m,mat,pts.map(a=>paint(...a)));
  // Same typesetter's baseline and left alignment on both printed stops.
  word(m,index===0?"GLASSWING":"FEATHER",-.680,.080,.034,.035,paint);
  word(m,index===0?"ARCADE":"PRESS",-.680,-.147,.024,.023,paint);
  const x=-.994;
  rectangle(m,index===0?"blindArcade":"blindPress",x,0,.425,.406,paint);
  const glyph=(mat,pts)=>face(m,mat,pts.map(([a,b])=>fabric(x+a,b+offset,mat==="blindPress"?.0066:.0055)));
  if(index===0){
    // Cast-iron arcade with a fanlight springing from two slab piers.
    for(const dir of [-1,1])glyph("blindInk",[[dir*.116,-.112],[dir*.156,-.112],[dir*.156,.012],[dir*.116,.012]]);
    for(let i=0;i<12;i++){
      const a=Math.PI*i/12,b=Math.PI*(i+1)/12;
      const arch=(t,r)=>[r*Math.cos(t),.011+r*.82*Math.sin(t)];
      glyph("blindInk",[arch(a,.155),arch(b,.155),arch(b,.119),arch(a,.119)]);
    }
    glyph("blindInk",[[-.157,-.125],[.157,-.125],[.157,-.100],[-.157,-.100]]);
    for(const u of [-.056,0,.056])glyph("blindInk",[[u-.006,.02],[u+.006,.02],[u*.35+.006,.099],[u*.35-.006,.099]]);
  }else{
    // A clipped goose quill, with the central split printed in the badge colour.
    glyph("blindInk",[[-.139,-.141],[-.066,-.021],[-.053,.056],[.002,.126],[.144,.161],
      [.123,.084],[.086,.025],[.014,-.037],[-.048,-.046]]);
    glyph("blindPress",[[-.078,-.058],[.008,.066],[.092,.123],[.023,.053]]);
    for(const [u,v] of [[-.015,.044],[.034,.093]])glyph("blindPress",[[u,v],[u-.012,v+.040],[u+.009,v+.010]]);
  }
  // The ticks are physically printed on the same cloth as the name.
  for(const side of [-1,1])ink("blindWhite",[[side*1.234,-.012],[side*1.202,0],[side*1.234,.012]]);
}

function cabinet(){
  const m=mesh("melbourne-destination-blind");
  block(m,"blindWood",0,.120,-27.200,3.90,.24,.77);
  block(m,"blindEnamel",0,.428,-27.287,3.76,.536,.609);
  block(m,"blindEnd",0,1.499,-27.475,3.83,1.654,.19);
  for(const side of [-1,1]){
    block(m,"blindWood",side*1.82,1.489,-27.237,.102,1.83,.57);
    block(m,"blindEdge",side*1.814,1.494,-26.943,.124,1.82,.047);
  }
  block(m,"blindWood",0,2.374,-27.224,3.87,.153,.65);
  for(const side of [-1,1]){
    const cy=centerY+side*half;
    axle(m,"blindShaft",-1.661,1.661,cy,axisX,.052);
    axle(m,"blindLayer",-1.390,1.390,cy,axisX,R-.020,28);
    for(const dir of [-1,1]){
      axle(m,"blindBrass",dir*1.398,dir*1.435,cy,axisX,.152,24);
      axle(m,"blindShaft",dir*1.504,dir*1.552,cy,axisX,.092);
      block(m,"blindEdge",dir*1.525,cy-.085,axisX,.10,.170,.194);
    }
  }
  // A single continuous web spans the full width. The tucked ends spiral beneath each spool.
  const stops=[-half,half];
  for(let i=1;i<=32;i++)for(const sign of [-1,1])stops.push(sign*(half+R*i*tau/26));
  stops.sort((a,b)=>a-b);
  for(let i=1;i<stops.length;i++){
    for(const [lo,hi,mat] of [[-1.367,-1.335,"blindSelvedge"],[-1.335,1.335,"blindInk"],[1.335,1.367,"blindSelvedge"]]){
      face(m,mat,[fabric(lo,stops[i-1]),fabric(hi,stops[i-1]),fabric(hi,stops[i]),fabric(lo,stops[i])]);
    }
  }
  // Enameled guards mask the rolled print and leave the selvedge, axle journals and winding handle exposed.
  for(const dir of [-1,1]){
    const cy=centerY+dir*.501;
    block(m,"blindEnamel",0,cy,-26.903,2.564,.400,.091);
    block(m,"blindBrass",0,centerY+dir*.317,-26.851,2.564,.033,.023);
    for(const s of [-1,1]){
      block(m,"blindBrass",s*1.179,cy,-26.855,.030,.030,.018);
    }
  }
  for(const sign of [-1,1]){
    block(m,"blindEnamel",sign*1.267,centerY,-26.899,.040,.611,.078);
    const tick=(u,v)=>p(u,v,-26.846);
    face(m,"blindLight",[[sign*1.298,centerY-.025],[sign*1.298,centerY+.025],[sign*1.250,centerY]].map(a=>tick(...a)));
  }
  // Handwheel, crankpin and the return belt connect the exposed ends of both roller shafts.
  const ax=1.620;
  const wheel=(y,r)=>{
    const x=axisX;
    for(let i=0;i<16;i++){
      const a=i*tau/16,b=(i+1)*tau/16;
      strut(m,"blindBrass",p(ax,y+r*Math.sin(a),x+r*Math.cos(a)),p(ax,y+r*Math.sin(b),x+r*Math.cos(b)),.027);
    }
    for(let i=0;i<4;i++){const t=i*tau/4;strut(m,"blindShaft",p(ax,y,x),p(ax,y+r*Math.sin(t),x+r*Math.cos(t)),.021);}
  };
  wheel(centerY+half,.143);wheel(centerY-half,.114);
  for(const side of [-1,1])strut(m,"blindCord",p(ax,centerY-half,axisX+side*.114),p(ax,centerY+half,axisX+side*.143),.019);
  axle(m,"blindLight",ax,1.768,centerY+half+.090,axisX+.099,.034,10);
  // A bevel box takes the upper axle around the corner to the driver's winding wheel.
  // Its rim sits beside the glass, with the web, wooden journals and return belt visible behind it.
  const hubU=1.576,hubY=centerY+half,faceX=-26.878;
  block(m,"blindEdge",hubU,hubY,-27.015,.130,.139,.190);
  const disc=(mat,u,y,x,r,n=16)=>{
    const pts=Array.from({length:n},(_,j)=>{
      const a=-tau*j/n;return p(u+r*Math.cos(a),y+r*Math.sin(a),x);
    });
    face(m,mat,pts);
  };
  for(let i=0;i<24;i++){
    const a=i*tau/24,b=(i+1)*tau/24;
    const point=(t,r,x)=>p(hubU+r*Math.cos(t),hubY+r*Math.sin(t),x);
    face(m,"blindShaft",[point(a,.175,faceX-.032),point(a,.175,faceX),point(b,.175,faceX),point(b,.175,faceX-.032)]);
    face(m,"blindLight",[point(a,.149,faceX),point(a,.175,faceX),point(b,.175,faceX),point(b,.149,faceX)]);
    face(m,"blindBrass",[point(a,.149,faceX),point(a,.149,faceX-.032),point(b,.149,faceX-.032),point(b,.149,faceX)]);
  }
  for(let i=0;i<3;i++){
    const a=tau*i/3+.31;
    strut(m,"blindBrass",p(hubU,hubY,faceX-.014),p(hubU+.155*Math.cos(a),hubY+.155*Math.sin(a),faceX-.014),.028);
  }
  block(m,"blindShaft",hubU,hubY,-26.923,.066,.066,.085);
  disc("blindBrass",hubU,hubY,faceX+.002,.042);
  disc("blindLight",hubU,hubY,faceX+.004,.022);
  const knobU=hubU+.144*Math.cos(.31),knobY=hubY+.144*Math.sin(.31);
  block(m,"blindEnd",knobU,knobY,-26.853,.042,.042,.060);
  disc("blindWood",knobU,knobY,-26.820,.031);
  return m;
}

const fixed=cabinet();
function registeredStop(number){
  const m={id:fixed.id,vertices:[...fixed.vertices],faces:[...fixed.faces]};
  const pitch=1.079;
  legend(m,0,number===1?0:-pitch);
  legend(m,1,number===1?pitch:0);
  m.vertices.forEach(Object.freeze);
  for(const f of m.faces){Object.freeze(f.indices);Object.freeze(f);}
  Object.freeze(m.faces);Object.freeze(m.vertices);
  return Object.freeze(m);
}
const stops=Object.freeze([registeredStop(1),registeredStop(2)]);
export function buildDestinationBlind(stop=1){
  if(stop!==1 && stop!==2)throw new RangeError("Choose destination 1 or 2.");
  return stops[stop-1];
}
