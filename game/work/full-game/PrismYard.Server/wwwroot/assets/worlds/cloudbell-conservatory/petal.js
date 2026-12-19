import {face,instance,mesh} from "../../depot/geometry.js";
import lines from "../../frontlines.json" with {type:"json"};

const palette={
  ptNight:"#082337",ptDeep:"#103e50",ptGlass:"#126468",ptTurquoise:"#20acaa",
  ptMint:"#90f2ce",ptBlue:"#34bdff",ptIvory:"#fff1ce",ptGold:"#ffd34d",
  ptHoney:"#ff9625",ptRed:"#ff5440",ptRust:"#b13429",ptWing:"#ff7941"
};
const ink="ptNight",dark="ptDeep",sea="ptGlass",teal="ptTurquoise",mint="ptMint";
const sky="ptBlue",cream="ptIvory",gold="ptGold",orange="ptHoney",red="ptRed";
const tau=Math.PI*2;

// Stack the enamel colours over the existing opaque panes. Keep the open
// greenhouse bays clear from both sides. All coordinates below are in metres.
function enamel(m,origin,side=0){
  const [x,y,z]=origin;
  function patch(mat,layer,points){
    const v=.0013*layer;
    const vs=points.map(([u,h])=>side?[x+side*v,y+h,z+u]:[x+u,y+h,z+v]);
    const [a,b,c]=points;
    const cross=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);
    if(cross*(side?-side:1)<0)vs.reverse();
    face(m,mat,vs);
  }
  function rect(mat,u,h,d,w,t){
    const a=w/2,b=t/2;
    patch(mat,d,[[u-a,h-b],[u+a,h-b],[u+a,h+b],[u-a,h+b]]);
  }
  function line(mat,x,y,u,v,d,w){
    const k=w*.5/Math.hypot(u-x,v-y),a=(v-y)*k,b=(x-u)*k;
    patch(mat,d,[[x+a,y+b],[u+a,v+b],[u-a,v-b],[x-a,y-b]]);
  }
  function dot(mat,x,y,d,r,n=14){
    patch(mat,d,Array.from({length:n},(_,i)=>[x+r*Math.cos(tau*i/n),y+r*Math.sin(tau*i/n)]));
  }
  return {patch,rect,line,dot};
}

function tile(p,w,h){
  p.rect(ink,0,0,0,w,h);
  p.rect(teal,0,0,1,w-.045,h-.045);
  p.rect(dark,0,0,2,w-.072,h-.072);
  for(const s of [-1,1]){
    p.rect(gold,s*(w*.5-.107),0,3,.024,h-.164);
    for(const t of [-1,1])p.dot(cream,s*(w*.5-.107),t*(h*.5-.1),4,.036,6);
  }
}

// A cut hand stencil is the seal of the gardeners. Four separate finger
// strokes and a sloping thumb stay legible when the gold looks grey.
function print(p,x,y,r,d){
  const mark=(u,v)=>[x+u*r,y+v*r];
  p.patch(gold,d,[mark(-.55,.16),mark(.55,.16),mark(.52,-.38),mark(.29,-.77),
    mark(-.38,-.77),mark(-.62,-.31)]);
  for(const [i,top] of [.65,.89,1,.82].entries()){
    const a=mark(-.434+i*.292,.09),b=mark(-.526+i*.35,top-.12);
    p.line(gold,...a,...b,d+1,r*.222);
    p.dot(gold,...b,d+2,.111*r,8);
  }
  p.line(gold,...mark(-.465,-.38),...mark(-.99,.092),d+1,.26*r);
  p.dot(gold,...mark(-.99,.092),d+2,.13*r,8);
  p.line(dark,...mark(-.38,-.149),...mark(.24,-.4),d+2,.055*r);
}

function gauge(p,u,hot){
  const tint=hot?red:sky;
  p.dot(ink,u,.025,3,.393,24);
  p.dot(tint,u,.025,4,.35,24);
  p.dot(cream,u,.025,5,.29,24);
  for(let i=-3;i<=3;i++){
    const a=i*.435,x=Math.sin(a),y=Math.cos(a);
    p.line(ink,u+.195*x,.025+.195*y,u+.26*x,.025+.26*y,6,.019);
  }
  p.patch(hot?"ptRust":sea,7,[[u-.052,.01],[u+.052,.01],[u+(hot?.135:-.12),.222]]);
  p.dot(ink,u,.025,8,.061);
  if(hot){
    for(const s of [-1,1])p.line(red,u+s*.09,-.156,u-s*.09,-.055,8,.046);
  }else{
    print(p,u,-.12,.114,8);
  }
}

function clamp(p){
  // The machine's seal-check diagram. Paired peaks break through the limit.
  p.rect(ink,0,0,3,1.82,.80);
  p.rect(gold,0,.106,4,1.72,.03);
  for(const s of [-1,1]){
    const x=s*.405;
    const line=[[-.398,-.23],[-.203,-.23],[-.138,-.084],[-.075,-.23],[.06,-.23],[.157,.272],[.267,-.23],[.405,-.23]];
    for(let j=1;j<line.length;j++){
      const [a,b]=line[j-1],[c,d]=line[j];
      p.line(j===5||j===6?red:sky,x+a,b,x+c,d,5,.05);
    }
    p.dot(red,x+.157,.272,6,.078);
    p.dot(cream,x+.157,.272,7,.032);
  }
}

function wheel(p){
  for(const s of [-1,1]){
    p.line(ink,s*.38,.38,s*.866,-.27,3,.244);
    p.line(teal,s*.38,.38,s*.866,-.27,4,.134);
    p.dot(cream,s*.82,-.21,5,.039);
  }
  p.dot(ink,0,0,5,.493,28);
  p.dot(gold,0,0,6,.423,28);
  p.dot(ink,0,0,7,.326,28);
  for(let i=0;i<3;i++)p.line(gold,0,0,.367*Math.sin(tau*i/3),.367*Math.cos(tau*i/3),8,.08);
  p.dot(orange,0,0,9,.128);
  p.dot(cream,0,0,10,.081,6);
}

function butterfly(p){
  // Bright cells in a dark lead outline. The two forked tails dip into the
  // turquoise wake, below the pointed forewings.
  for(const s of [-1,1]){
    const glass=(mat,d,pts)=>p.patch(mat,d,pts.map(([x,y])=>[s*x,y]));
    for(let i=0;i<3;i++)p.line(teal,s*(.56+i*.068),-.16+i*.125,s*.926,-.06+i*.125,3,.031);
    glass(ink,4,[[.02,.106],[.45,.401],[.875,.464],[.72,.091],[.42,-.106],[.028,-.14]]);
    glass(ink,4,[[.019,-.096],[.463,-.058],[.54,-.233],[.4,-.349],[.17,-.385],[.049,-.21]]);
    glass(ink,4,[[.312,-.31],[.456,-.243],[.398,-.47]]);
    glass("ptWing",5,[[.071,.087],[.459,.33],[.648,.363],[.457,.131]]);
    glass(gold,5,[[.079,.04],[.514,.078],[.364,-.038],[.096,-.057]]);
    glass(orange,5,[[.078,-.127],[.39,-.1],[.429,-.226],[.25,-.301],[.112,-.21]]);
    for(const [x,y,r] of [[.725,.356,.039],[.674,.248,.035],[.601,.144,.03],[.53,.026,.026]]){
      p.dot(cream,s*x,y,6,r,8);
    }
    p.dot("ptRust",s*.293,-.203,6,.076);
    p.dot(sky,s*.293,-.203,7,.043);
    p.line(cream,s*.023,.16,s*.162,.373,6,.014);
    p.dot(gold,s*.162,.373,7,.026,8);
  }
  p.rect(ink,0,-.038,6,.079,.51);
  p.dot(ink,0,.155,7,.064);
  p.rect(cream,0,-.054,7,.022,.323);
}

function plinth(p,w,symbol){
  tile(p,w,.71);
  for(const side of [-1,1]){
    const end=side*(w*.5-.175);
    p.line(mint,side*.37,.025,end,.025,4,.039);
    p.line(teal,side*.39,-.043,end,-.043,4,.027);
    if(w>2.25){
      p.line(gold,side*.54,.046,side*.79,.186,5,.066);
      p.line(teal,side*.54,-.05,side*.73,-.177,5,.078);
    }
  }
  p.dot(ink,0,0,4,.293,18);
  if(symbol==="hand")print(p,0,-.026,.254,5);
  else if(symbol==="bud"){
    for(const s of [-1,1])p.patch(mint,5,[[s*.014,-.17],[s*.19,.016],[s*.194,.121],[s*.049,.065]]);
    p.patch(gold,5,[[0,-.037],[.058,.117],[0,.218],[-.058,.117]]);
  }else{
    for(let i=-1;i<=1;i++)p.line(gold,0,0,.21*Math.sin(tau*i/3),.21*Math.cos(tau*i/3),5,.057);
    p.dot(cream,0,0,6,.057);
  }
}

export function withPetal(scene,walls){
  const m=mesh("petal-cues");
  m.decoration=true;
  const north=walls.find(b=>b.id==="north");
  const bay=north.w/10;
  for(const [i,draw] of [[0,butterfly],[3,wheel],[6,p=>{gauge(p,-.45,true);gauge(p,.45,false);}],[9,clamp]]){
    // The two outer panes meet the projecting return walls.
    const x=north.x+(i-4.5)*bay+(i===0?.085:i===9?-.085:0);
    const pane=enamel(m,[x,1.731,north.z+.016]);
    tile(pane,i===0||i===9?2.14:2.23,1.108);
    draw(pane);
  }
  for(let i=0;i<8;i++){
    const motif=["hand","bud","wheel","bud","hand","bud","wheel","hand"][i];
    plinth(enamel(m,[north.x+(i-3.5)*2.96,.556,north.z+.23]),2.897,motif);
  }
  for(const side of [-1,1]){
    const wall=walls.find(b=>b.id===(side<0?"west-north":"east-north"));
    plinth(enamel(m,[wall.x+side*.23,.556,7.827],side),2.057,"hand");
  }
  const lintel=enamel(m,[12.052,4.429,3],1);
  tile(lintel,4.66,1.075);
  for(const s of [-1,1]){
    lintel.line(mint,s*.61,0,s*2.07,0,4,.058);
    for(const i of [0,1,2]){
      const x=s*(.856+i*.444);
      lintel.patch(teal,5,[[x,.014],[x+s*.15,.26],[x+s*.374,.319],[x+s*.24,.115]]);
      lintel.line(gold,x,-.04,x+s*.223,-.217,5,.062);
    }
  }
  lintel.dot(ink,0,0,4,.461,20);
  print(lintel,0,-.045,.426,5);
  const meter=lines["cloudbell-conservatory"].cover[2];
  const mark=enamel(m,[meter.x,1.424,meter.z+meter.d*.497]);
  tile(mark,.518,.411);
  print(mark,0,-.021,.145,4);
  const colours=Object.fromEntries(Object.entries(palette).map(([k,color])=>[k,{color}]));
  return {...scene,materials:{...scene.materials,...colours},meshes:[...scene.meshes,m],
    instances:[...scene.instances,instance(m.id,0,0,0)]};
}
