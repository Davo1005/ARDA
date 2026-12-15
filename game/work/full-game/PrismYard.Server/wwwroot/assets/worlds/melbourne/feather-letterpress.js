import {box,face,mesh,strut} from "../../depot/geometry.js";
import {sign} from "./arcade.js";

const tau=2*Math.PI;

function shell(m,layout) {
  for(const b of layout.blocks.filter(b=>b.id.startsWith("letterpress-")&&b.kind==="wall"))
    box(m,"brick",b.x,b.h/2,b.z,b.w,b.h,b.d);
  // The original street mural stays on the west return of the printing house.
  // The high lintels continue the brick shell above both working doorways.
  box(m,"brick",19.45,4.58,11.93,2.1,3.64,.14);
  box(m,"brick",20.93,4.475,-1,.14,3.85,1.90);
  box(m,"frame",19,6.45,4,4.24,.15,16.20);
  for(const z of [-3.86,-.83,2.26,5.37,8.49,11.86]){
    box(m,"green",19,3.25,z,3.93,.12,.12);
    for(const x of [17.17,20.83]) {
      box(m,"green",x,1.68,z,.12,3.35,.15);
      strut(m,"patina",[x,2.73,z],[x+(x<19?.54:-.54),3.25,z],.085);
    }
  }
  // Thin plank joints, a stone doorstep and clerestory light over the press.
  box(m,"shadedFloor",19,.006,4,4,.025,16);
  for(let x=17.1;x<21;x+=.49)box(m,"grout",x,.0205,4,.018,.003,15.96);
  for(let i=0;i<4;i++) {
    const z=-1.6+i*3.13;
    box(m,"shade",18.38,3.45,z,2.72,.09,3.07);
    box(m,"skylight",20.29,3.62,z,1.06,.05,2.96);
    for(let p=0;p<3;p++)
      box(m,"glint",20.29,3.58,z-.97+p*.99,1.0,.018,.065);
  }
  for(const x of [18.36,20.54]) {
    box(m,"ink",x,1.36,11.92,.13,2.72,.31);
    box(m,"sandstone",x,.175,12.002,.26,.35,.32);
  }
  box(m,"ink",19.45,2.81,12.015,2.30,.15,.32);
  box(m,"green",19,3.35,12.025,3.86,.64,.17);
  sign(m,"LETTERPRESS",.083,(u,v)=>[19-u,3.35+v,12.122]);
  box(m,"copper",19,3.70,12.045,3.97,.07,.23);
  box(m,"frame",19,4.48,12.015,3.43,1.00,.12);
  for(let bay=0;bay<5;bay++) {
    const x=17.68+bay*.66;
    box(m,"skyPane",x,4.49,12.086,.598,.82,.036);
    box(m,"mint",x,4.40,12.112,.602,.038,.034);
  }
  box(m,"sandstone",19,3.95,12.035,3.65,.12,.28);
  for(let i=0;i<4;i++){
    const z=3.66+i*.82;
    face(m,"warmFloor",[[18.55,.023,z],[18.63,.023,z+.59],[19.78,.023,z+.99],[19.69,.023,z+.40]]);
  }
  box(m,"warmFloor",19.45,.024,12.15,2.06,.037,.64);
  for(let x=18.52;x<20.46;x+=.27)box(m,"basalt",x,.047,12.18,.037,.008,.47);
  for(const z of [-1.95,-.05])box(m,"frame",20.93,1.27,z,.26,2.54,.10);
  box(m,"gold",20.91,2.64,-1,.22,.13,2.11);
  for(const z of [-3.0,1.35,5.65,9.8]) {
    box(m,"frame",20.83,2.52,z,.075,.91,1.70);
    box(m,"skyPane",20.78,2.53,z,.04,.73,1.5);
    for(const dz of [-.34,.34])box(m,"frame",20.75,2.53,z+dz,.04,.77,.044);
  }
}

// A hand inked relief print, laid onto the plane of the drying sheet. Each
// motif has its own cut shapes and a second ink offset from its first pass.
function print(m,style,point) {
  const shape=(color,points,l)=>face(m,color,points.map(([u,v])=>point(u,v,l)));
  const rect=(c,u0,v0,u1,v1,l)=>shape(c,[[u0,v0],[u0,v1],[u1,v1],[u1,v0]],l);
  rect("chalk",-.50,-.50,.50,.50,0);
  if(style===0) {
    rect("pollen",-.425,-.39,.425,.425,1);
    shape("coral",Array.from({length:16},(_,i)=>{
      const a=i*tau/16;return [-.13+.21*Math.cos(a),.18+.21*Math.sin(a)];
    }),2);
    for(let i=0;i<3;i++)shape(i===1?"jade":"muralInk",[[-.425,-.38+i*.082],[-.425,-.28+i*.082],
      [-.09,-.005+i*.073],[.12,-.10+i*.08],[.425,.14+i*.07],[.425,.041+i*.07],[.13,-.20+i*.08],[-.09,-.10+i*.073]],3+i);
  } else if(style===1) {
    rect("jade",-.425,-.39,.425,.425,1);
    for(let i=0;i<3;i++){
      const u=-.39+i*.27;
      shape(i%2?"muralInk":"plum",[[u,-.27],[u+.055,-.30],[u+.30,.30],[u+.24,.37]],2);
      shape("chalk",[[u+.09,-.04],[u+.14,-.02],[u+.24,.23],[u+.20,.255]],3);
    }
    rect("coral",-.425,-.36,.425,-.31,3);
  } else {
    rect("plum",-.425,-.39,.425,.425,1);
    for(let i=0;i<5;i++){
      const v=-.26+i*.117, side=i%2?1:-1;
      shape(i%2?"pollen":"coral",[[.02,v],[side*.22,v+.03],[side*.31,v+.17],[side*.11,v+.14]],2);
    }
    shape("chalk",[[-.025,-.32],[.017,-.32],[.019,.31],[-.02,.24]],3);
  }
  rect("muralInk",-.424,-.464,-.13,-.441,2);
  rect("muralInk",-.07,-.464,.16,-.45,2);
}

function platenPress(m) {
  const x=17.93,z=5.4;
  const piece=(c,dx,y,dz,w,h,d)=>box(m,c,x+dx,y,z+dz,w,h,d);
  piece("frame",0,.086,0,1.31,.16,1.64);
  for(const side of [-1,1]) {
    const dz=side*.51;
    strut(m,"green",[x-.43,.15,z+dz],[x-.22,1.39,z+dz],.23,.16);
    strut(m,"green",[x+.49,.15,z+dz],[x+.09,1.14,z+dz],.23,.16);
    strut(m,"patina",[x-.22,1.39,z+dz],[x+.23,1.55,z+dz],.22,.16);
    strut(m,"copper",[x-.26,.27,z+dz],[x+.14,.91,z+dz],.083);
  }
  piece("green",-.21,1.10,0,.24,1.28,1.12);
  // The open platen tilts up from the feed shelf. The paper sits between metal stops.
  const bed=(dx,y,dz)=>[x+dx,y,z+dz];
  for(const [colour,y,dx,span] of [["ink",0,0,.48],["chalk",.019,.010,.392]]){
    const corners=[bed(.33+dx,.91+y,-span),bed(.13+dx,1.38+y,-span),bed(.13+dx,1.38+y,span),bed(.33+dx,.91+y,span)];
    face(m,colour,corners);
  }
  // A fresh two-colour proof is held between the lips of the feed platen.
  const proof=(u,v)=>bed(.35-.20*v,.932+.455*v,u);
  face(m,"jade",[proof(-.28,.18),proof(-.28,.64),proof(.15,.29),proof(.15,.18)]);
  face(m,"coral",[proof(-.19,.73),proof(.23,.42),proof(.23,.73)]);
  for(const y of [1.42,1.57]) {
    piece("ink",.09,y,0,.18,.14,.92);
    for(const side of [-1,1])piece("steel",.09,y,side*.49,.10,.10,.11);
  }
  piece("frame",-.18,1.77,0,.49,.12,1.08);
  piece("copper",-.16,1.847,0,.48,.036,.98);
  piece("ink",.36,.34,0,.36,.074,.68);
  const r=.56, wheelZ=z+.707, cy=1.03;
  const rim=i=>[x-.005+r*Math.cos(tau*i/32),cy+r*Math.sin(tau*i/32),wheelZ];
  for(let i=0;i<32;i++) {
    strut(m,"frame",rim(i),rim(i+1),.076,.085);
    if(i%4===0)strut(m,"green",[x-.005,cy,wheelZ],rim(i),.046,.049);
  }
  piece("copper",0,cy,.71,.17,.17,.24);
  piece("green",0,cy-.40,.80,.085,.086,.20);
}

function furniture(m) {
  // Brass-labelled wooden cases and a partially open composing tray face the aisle.
  box(m,"umber",20.61,.88,8.2,.40,1.72,2.15);
  for(let row=0;row<6;row++){
    const y=.28+row*.235;
    const x=row===4?20.30:20.40;
    box(m,"jambSun",x,y,8.2,.10,.191,2.03);
    for(const z of [7.51,8.2,8.90]){
      box(m,"copper",x-.064,y+.014,z,.04,.079,.25);
      box(m,"ecru",x-.092,y+.015,z,.018,.047,.127);
    }
  }
  box(m,"jambShade",20.49,1.80,8.2,.55,.075,2.15);
  for(let row=0;row<3;row++)for(let col=0;col<9;col++){
    const z=7.27+col*.222,x=20.32+row*.16;
    box(m,"ink",x,1.844,z,.144,.017,.207);
    if((row+col)%4!==0)box(m,"steel",x,1.870,z,.088,.044,.152);
  }
  for(const x of [17.25,17.83])for(const z of [-.43,1.91])box(m,"frame",x,.445,z,.073,.89,.073);
  box(m,"jambShade",17.54,.89,.74,.72,.10,2.6);
  for(const [i,tone] of ["coral","muralInk","jade"].entries()){
    box(m,"frame",17.55,1.05,.12+i*.45,.26,.22,.27);
    box(m,tone,17.55,1.17,.12+i*.45,.255,.026,.27);
  }
  // The sag between pins changes the height of each sheet on the line.
  const cord=z=>[17.17+.02*Math.cos(z),2.28-.11*Math.cos((z-.7)*.8),z];
  for(let i=0;i<12;i++)strut(m,"steel",cord(-2.2+i*.46),cord(-2.2+(i+1)*.46),.013);
  for(const [i,z] of [-1.48,-.34,.81,1.98].entries()){
    const [x,y]=cord(z);
    print(m,i%3,(u,v,l)=>[x+.045+(.5-v)*.055+l*.002,y-(.5-v)*.78,z+u*.69]);
    for(const dz of [-.23,.23])box(m,"jambSun",x+.056,y+.013,z+dz,.043,.085,.045);
  }
}

export function featherLetterpress(layout) {
  const m=mesh("melbourne-feather-lane-letterpress");
  shell(m,layout);
  platenPress(m);
  furniture(m);
  for(const [i,z] of [4.15,5.54,6.93].entries()){
    box(m,"frame",17.153,2.16,z,.061,1.47,1.07);
    print(m,i,(u,v,l)=>[17.19+l*.002,2.16+v*1.36,z+u*.99]);
  }
  // A plate impression in the north window identifies the press from up the lane.
  box(m,"ink",17.75,1.65,12.018,1.03,1.50,.085);
  print(m,0,(u,v,l)=>[17.75-.91*u,1.65+1.34*v,12.064+l*.002]);
  return m;
}
