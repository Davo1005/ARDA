import plan from "../../maps/lisbon.json" with {type:"json"};
import {box,face,instance,mesh,strut} from "../../depot/geometry.js";
import {paintLetters} from "./painted-letters.js";
import {buildTileFittings,tileFittingsMaterials} from "./tile-painter-fittings.js";

const ceiling=3.07;
function elevation(m,x,z,nx,nz) {
  const at=(u,y,out=0)=>[x-nz*u+nx*out,y,z+nx*u+nz*out];
  const panel=(mat,u,y,out,w,h,d)=>box(m,mat,...at(u,y,out),nx?d:w,h,nx?w:d);
  const paint=(mat,points,out)=>face(m,mat,points.map(([u,y])=>at(u,y,out)));
  return {at,panel,paint};
}

// The door and window reveals share their limestone finish with the balcony sills upstairs.
function wall(m,b,nx,nz,window) {
  const {panel,paint}=elevation(m,b.x,b.z,nx,nz),width=nx?b.d:b.w;
  function section(l,r,base,top) {
    const u=(l+r)/2, w=r-l, y=(top+base)/2;
    panel("rose",u,y,0,w,top-base,.26);
    panel("ivory",u,y,-.133,w,top-base,.010);
    if(base!==0)return;
    panel("granite",u,.18,.14,w,.36,.053);
    panel("paleStone",u,.37,.142,w,.055,.068);
    panel("tileWhite",u,.43,-.141,w,.85,.018);
    const tiles=Math.max(1,Math.round(w/.42)),cell=w/tiles;
    for(let i=0;i<tiles;i++){
      const cx=l+cell*(i+.5);
      panel("joint",l+cell*i,.43,-.152,.009,.84,.009);
      paint("tileBlue",[[cx-cell*.45,.60],[cx,.714],[cx+cell*.45,.60],[cx,.498]],-.155);
    }
    panel("cobalt",u,.805,-.157,w,.032,.012);
    panel("paleStone",u,.867,-.151,w,.074,.048);
    panel("basaltLight",u,.083,-.155,w,.162,.049);
  }
  const half=width/2;
  if(!window) {
    section(-half,half,0,ceiling);
    return;
  }
  const [glass,sill,head]=window,g=glass/2;
  section(-half,-g,0,ceiling);section(g,half,0,ceiling);
  section(-g,g,0,sill);section(-g,g,head,ceiling);
  for(const side of [-1,1]) {
    panel("cornice",side*(g+.071),(sill+head)/2,.138,.14,head-sill+.23,.115);
    panel("green",side*g,(sill+head)/2,.038,.094,head-sill,.187);
  }
  panel("paleStone",0,sill-.029,.13,glass+.35,.128,.38);
  panel("paleStone",0,head+.047,.12,glass+.34,.135,.28);
  panel("green",0,(sill+head)/2,.035,.046,head-sill,.118);
  panel("green",0,head-.33,.033,glass,.046,.113);
}

function lettering(m,f,text,u,y,out,h,mat) {
  const ink=mesh("sign lettering");
  paintLetters(ink,text,u,y,0,h,mat);
  for(const p of ink.faces)face(m,p.material,p.indices.map(i=>f.at(ink.vertices[i][0],ink.vertices[i][1],out)));
}
function plaque(m,x,z,nx,nz,y,width,label,size) {
  const f=elevation(m,x,z,nx,nz);
  f.panel("darkWood",0,y,.012,width,.36,.072);
  f.panel("tileWhite",0,y,.057,width-.051,.31,.033);
  for(const h of [-.135,.135])f.panel("cobalt",0,y+h,.078,width-.083,.014,.012);
  lettering(m,f,label,0,y-size/2,.083,size,"deepBlue");
  for(const side of [-1,1]) {
    f.paint("tileBlue",[[side*(width/2-.118),y+.054],[side*(width/2-.064),y],
      [side*(width/2-.118),y-.054],[side*(width/2-.172),y]],.08);
  }
}

function doorway(m,door,nx,nz) {
  const {at,panel}=elevation(m,door.x,door.z,nx,nz);
  const half=door.width/2,spring=2.30;
  const point=(a,rim,out)=>at((half+rim)*Math.cos(a),spring+(door.height-spring+rim)*Math.sin(a),out);
  const cap=(a,out)=>at(half*Math.cos(a),ceiling,out);
  for(const side of [-1,1]){
    panel("cornice",side*(half+.094),spring/2,0,.188,spring,.35);
    panel("wornStone",side*(half+.097),.22,.016,.215,.44,.37);
    for(let i=1;i<5;i++)panel("joint",side*(half+.094),i*spring/5,0,.19,.017,.354);
    panel("paleStone",side*(half+.094),spring,.022,.277,.112,.40);
  }
  for(let i=0;i<13;i++){
    const a=i*Math.PI/13,b=(i+1)*Math.PI/13;
    face(m,"rose",[point(a,0,.13),point(b,0,.13),cap(b,.13),cap(a,.13)]);
    face(m,"ivory",[cap(a,-.134),cap(b,-.134),point(b,0,-.134),point(a,0,-.134)]);
    face(m,"wornStone",[point(a,0,-.16),point(b,0,-.16),point(b,0,.18),point(a,0,.18)]);
    for(const side of [-1,1]){
      const d=side*.176;
      const rim=i===6?.242:.19;
      const cut=.004;
      const wedge=[point(a+cut,0,d),point(a+cut,rim,d),point(b-cut,rim,d),point(b-cut,0,d)];
      face(m,i===6?"paleStone":i%3?"cornice":"limestone",side<0?wedge.reverse():wedge);
    }
  }
  panel("limestone",0,.035,0,door.width,.036,.38);
  for(const side of [-1,1])panel("basalt",0,.056,side*.146,door.width,.005,.025);
}

function projectingTile(m) {
  // Visitors from the market gate see the edge of the facade before they see its painted sample.
  const x=3.33,z=-2.38,y=2.14,r=.315;
  box(m,"iron",x,2.76,-1.943,.115,.31,.072);
  strut(m,"iron",[x,2.78,-1.97],[x,2.78,z-.10],.041);
  strut(m,"iron",[x,2.91,-1.97],[x,2.78,z+.04],.031);
  strut(m,"brass",[x,2.77,z],[x,y+r,z],.03);
  for(const side of [-1,1]){
    const f=elevation(m,x,z,side,0);
    const diamond=(mat,cx,cy,rx,ry,d)=>f.paint(mat,[[cx-rx,cy],[cx,cy+ry],[cx+rx,cy],[cx,cy-ry]],d);
    diamond("darkWood",0,y,r+.033,r+.033,.019);
    diamond("tileWhite",0,y,r,r,.024);
    diamond("cobalt",0,y,r*.87,r*.87,.03);
    diamond("tileWhite",0,y,r*.77,r*.77,.036);
    for(const [u,v] of [[-.087,0],[.087,0],[0,-.087],[0,.087]]) {
      diamond("tileBlue",u,y+v,u ? .113 : .044,v ? .113 : .044,.041);
    }
    diamond("amber",0,y,.052,.052,.048);
  }
}

function interior(m) {
  // Limewashed battens and a fired tile floor separate the workshop from the cobbled lanes.
  box(m,"joint",1.10,.019,1.20,7.74,.042,5.94);
  for(let j=0;j<9;j++)for(let i=0;i<12;i++){
    const x=-2.77+(i+.5)*.645,z=-1.77+(j+.5)*.66;
    box(m,(i*5+j*7)%8===0?"amber":(i+j)%3?"clay":"roof",x,.045,z,.632,.013,.644);
  }
  box(m,"ivory",1.10,ceiling+.03,1.20,7.75,.06,5.95);
  for(const x of [-2.42,-.67,1.08,2.83,4.58])box(m,"sage",x,ceiling-.060,1.20,.115,.12,5.95);
  for(const x of [-.95,2.70]){
    strut(m,"iron",[x,ceiling,1.59],[x,2.835,1.59],.032);
    const p=(r,y,i)=>[x+r*Math.cos(i*Math.PI/7),y,1.59+r*Math.sin(i*Math.PI/7)];
    for(let i=0;i<14;i++) {
      face(m,"green",[p(.067,2.85,i),p(.067,2.85,i+1),p(.235,2.70,i+1),p(.235,2.70,i)]);
      face(m,"lamp",[p(.235,2.70,i),p(.235,2.70,i+1),[x,2.69,1.59]]);
    }
  }
}

export function tilePaintersStudio(city) {
  const original=city.instances.find(i=>i.mesh==="lisbon-rua-rosa" && i.position[0]===1.1 && i.position[2]===1.2);
  const shared=city.meshes.find(m=>m.id===original.mesh);
  const upper=mesh("lisbon-tile-painter-upper-floors");
  upper.vertices=shared.vertices.slice();
  upper.faces=shared.faces.filter(f=>f.material!=="rose" && f.indices.every(i=>shared.vertices[i][1]>=ceiling));
  box(upper,"rose",0,(8.69+ceiling)/2,0,8,8.69-ceiling,6.2);
  box(upper,"cornice",0,ceiling+.055,0,8.12,.115,6.31);

  const studio=mesh("lisbon-tile-painter-studio");
  const sections=[["market-west",0,-1,[1.72,.99,2.36]],["market-east",0,-1],["lane-south",1,0],
    ["lane-north",1,0],["west",-1,0],["north",0,1,[3.44,1.25,2.58]]];
  for(const [id,nx,nz,window] of sections) {
    wall(studio,plan.blocks.find(b=>b.id==="tile-studio-"+id),nx,nz,window);
  }
  doorway(studio,plan.doors.find(d=>d.id==="tile-studio-market-door"),0,-1);
  doorway(studio,plan.doors.find(d=>d.id==="tile-studio-lane-door"),1,0);
  plaque(studio,1.79,-1.96,0,-1,2.91,1.99,"AZULEJOS",.176);
  plaque(studio,5.16,2.25,1,0,2.91,1.95,"OFICINA",.175);
  plaque(studio,4.81,2.25,-1,0,2.91,1.45,"RUA",.183);
  plaque(studio,1.79,-1.60,0,1,2.91,1.99,"MERCADO",.18);
  projectingTile(studio);interior(studio);
  const fittings=buildTileFittings();
  return {...city,materials:{...city.materials,...tileFittingsMaterials},meshes:[...city.meshes,upper,studio,fittings],
    instances:[...city.instances.map(i=>i===original?{...i,mesh:upper.id}:i),instance(studio.id,0,0,0),instance(fittings.id,0,0,0)]};
}
