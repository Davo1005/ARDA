// Yerevan Station district · original environment and measured layout by UX/UI 02.
import {box, face, instance, mesh, strut} from "../../depot/geometry.js";

const tuffUrl = new URL("./arcade-tuff.webp", import.meta.url).href;
const tuff = color => ({color,surface:{kind:"limestone",cell:0,tileUrl:tuffUrl,metres:2.33,strength:.71,roughness:.92,specular:.035}});
const paving = color => ({color,surface:{kind:"limestone",cell:1,metres:2.7,strength:.53,roughness:.82,specular:.065}});
const iron = color => ({color,surface:{kind:"brushed-metal",cell:2,metres:1.4,strength:.30,roughness:.54,specular:.25}});
const paint = color => ({color});
const materials = {
  districtRose:tuff("#be927f"), districtApricot:tuff("#d1a58a"), districtRusset:tuff("#a97967"),
  districtPale:tuff("#d7b59c"), districtJoint:tuff("#86746e"), districtReveal:tuff("#756361"),
  districtRoad:paving("#91827a"), districtStone:paving("#b8a597"), districtClay:paving("#bf9d88"),
  districtRibbon:paving("#927b71"), districtShale:paving("#6c6e6d"), districtCream:paving("#dac8a9"),
  districtCopper:iron("#64877c"), districtBrass:iron("#c19b62"), districtIron:iron("#4a5556"),
  districtGlass:{color:"#4c656b",surface:{kind:"glass",cell:3,metres:1.7,strength:.29,roughness:.37,specular:.24}},
  districtWood:paint("#695447"), districtPine:paint("#a07b58"), districtSlat:paint("#be9b70"),
  districtMadder:paint("#b45e48"), districtMoss:paint("#789280"), districtCanvas:paint("#d4b586"),
  districtBlue:paint("#627e8d"), districtPlum:paint("#79534e"), districtFruit:paint("#d89547"),
  districtPot:tuff("#b97958"), districtPlant:paint("#6b7d68"), districtClock:paint("#e7d5a9")
};
const stoneNames=["districtRose","districtApricot","districtRose","districtRusset","districtPale"];
const clothNames=["districtMadder","districtMoss","districtCanvas","districtBlue"];

function cylinder(model,material,x,z,low,high,r0,r1,sides=12) {
  const ring=(y,r)=>Array.from({length:sides},(_,i)=>{
    const a=2*Math.PI*i/sides;
    return [x+r*Math.cos(a),y,z+r*Math.sin(a)];
  });
  const bottom=ring(low,r0), top=ring(high,r1);
  for(let i=0;i<sides;i++) {
    const j=(i+1)%sides;
    face(model,material,[bottom[i],top[i],top[j],bottom[j]]);
  }
  face(model,material,top.slice().reverse());
}

function pavingField(model,x0,x1,z0,z1,stepX,stepZ,level,palette) {
  // Small joints and staggered stone courses still read along the length of the street.
  for(let row=0,z=z0;z<z1;row++,z+=stepZ) {
    const end=Math.min(z+stepZ,z1);
    for(let col=0,x=x0-(row%2)*stepX*.5;x<x1;col++,x+=stepX){
      const a=Math.max(x0,x)+.018,b=Math.min(x1,x+stepX)-.018;
      if(b<=a)continue;
      face(model,palette[(row*7+col*11)%palette.length],[
        [a,level,z+.016],[a,level,end-.016],[b,level,end-.016],[b,level,z+.016]]);
    }
  }
}

function ground(layout) {
  const m=mesh("yerevan-district-streets"), b=layout.districtBounds, l=layout.stationLink;
  function slab(s) {
    box(m,"districtRoad",(s.minX+s.maxX)/2,-.09,(s.minZ+s.maxZ)/2,
      s.maxX-s.minX,.17,s.maxZ-s.minZ);
  }
  slab(b);slab(l);
  pavingField(m,-60.8,-9.45,-23.8,38.8,3.45,1.62,.002,
    ["districtStone","districtStone","districtClay","districtStone","districtRibbon"]);
  pavingField(m,-9.44,5.46,24.95,30.81,2.5,1.62,.008,["districtStone","districtClay","districtStone"]);
  const plaza=layout.square;
  // Contrasting paving terminates at the clock. Keep the centre open to circulation.
  for(const offset of [-1,1]){
    box(m,"districtRibbon",plaza.x+offset*(plaza.w/2-.6),.015,plaza.z,.20,.018,plaza.d-1.2);
    box(m,"districtRibbon",plaza.x,.015,plaza.z+offset*(plaza.d/2-.6),plaza.w-1.2,.018,.20);
  }
  for(const stall of layout.stalls){
    box(m,"districtRibbon",stall.x,.015,stall.z,stall.w+.86,.02,stall.d+.88);
  }
  for(const cut of layout.boundary) {
    const atLink=cut.id==="north-link-end"||cut.id==="link-track-rail";
    if(atLink){
      const alongX=cut.w>cut.d, len=Math.max(cut.w,cut.d);
      const n=Math.ceil(len/2.5);
      for(let i=0;i<=n;i++){
        const s=(i/n-.5)*len;
        box(m,"districtIron",cut.x+(alongX?s:0),cut.h/2,cut.z+(alongX?0:s),.12,cut.h,.12);
      }
      for(const y of [.45,cut.h]) box(m,"districtIron",cut.x,y,cut.z,alongX?len:.055,.06,alongX?.055:len);
    } else {
      box(m,"districtRusset",cut.x,cut.h/2,cut.z,cut.w,cut.h,cut.d);
      box(m,"districtPale",cut.x,cut.h,cut.z,cut.w+.11,.13,cut.d+.11);
    }
  }
  return m;
}

// Coordinates on the elevation are measured across the facade, above ground, and outward.
function streetHouse(m,building,index) {
  const {x,z,w,d,h,front}=building;
  const nx=front==="west"?-1:front==="east"?1:0, nz=front==="south"?-1:front==="north"?1:0;
  const acrossX=nz,acrossZ=-nx,span=nx?d:w, depth=nx?w:d;
  const at=(u,y,out)=>[x+acrossX*u+nx*(depth/2+out),y,z+acrossZ*u+nz*(depth/2+out)];
  const trim=(mat,u,y,out,width,height,thickness)=>{
    const p=at(u,y,out);
    box(m,mat,...p,nx?thickness:width,height,nx?width:thickness);
  };
  box(m,stoneNames[index%5],x,h/2,z,w,h,d);
  box(m,"districtRusset",x,.24,z,w+.08,.46,d+.08);
  box(m,"districtPale",x,h-.12,z,w+.28,.22,d+.28);
  box(m,index%2?"districtShale":"districtCopper",x,h+.09,z,w+.43,.15,d+.43);
  const bays=Math.max(2,Math.round(span/3.1)), bay=span/bays;
  for(let i=0;i<bays;i++){
    const u=(i+.5)*bay-span/2, door=i===(index%bays);
    const bottom=door?.12:1.05,top=3.02,width=bay*(door?.57:.62);
    trim("districtReveal",u,(bottom+top)/2,.025,width+.17,top-bottom+.16,.075);
    trim(door?"districtWood":"districtGlass",u,(bottom+top)/2,.08,width-.15,top-bottom-.12,.035);
    for(const side of [-1,1]){
      trim("districtPale",u+side*(width/2+.02),(bottom+top)/2,.11,.14,top-bottom+.21,.27);
      if(!door && index%3!==2)trim(index%2?"districtCopper":"districtBlue",u+side*(width*.68),2,.09,width*.24,1.68,.095);
    }
    trim("districtPale",u,top+.12,.13,width+.48,.21,.34);
    trim("districtSlat",u,top-.38,.115,width,.052,.045);
    trim("districtIron",u,(top+bottom)/2,.105,.044,top-bottom,.04);
    if(!door)trim("districtCream",u,bottom-.05,.15,width+.38,.10,.38);
    if(h>6){
      trim("districtReveal",u,4.85,.035,width+.15,1.83,.09);
      trim("districtGlass",u,4.86,.10,width-.1,1.63,.05);
      trim("districtWood",u,4.87,.15,.08,1.66,.06);
    }
  }
  if(h>6){
    trim("districtWood",0,3.78,.45,span-.55,.22,.96);
    for(const y of [3.99,4.48])trim("districtIron",0,y,.90,span-.60,.046,.05);
    for(let u=-span/2+.43;u<span/2-.28;u+=.67)trim("districtIron",u,4.12,.90,.045,.72,.045);
    for(const side of [-1,1])trim("districtCopper",side*(span/2-.32),4.14,.46,.055,.70,.88);
  }else{
    trim("districtCopper",0,3.42,.32,span-.54,.13,.72);
  }
}

function stall(m,s,i) {
  const {x,z,w,d,h}=s;
  for(const a of [-1,1])for(const b of [-1,1])
    box(m,"districtWood",x+a*(w/2-.11),h/2,z+b*d/2,.115,h,.115);
  const count=7,z0=z-d/2-.38,z1=z+d/2+.38;
  for(let k=0;k<count;k++) {
    const a=x+(k/count-.5)*(w+.65),b=x+((k+1)/count-.5)*(w+.65);
    const mat=k%3===1?"districtCanvas":clothNames[i%4];
    const peak=h+.38+Math.sin((k+.5)/count*Math.PI)*.09;
    face(m,mat,[[a,h-.09,z0],[a,peak,z-.19],[b,peak,z-.19],[b,h-.09,z0]]);
    face(m,mat,[[a,peak,z-.19],[a,h+.04,z1],[b,h+.04,z1],[b,peak,z-.19]]);
    face(m,mat,[[a,h-.09,z0],[b,h-.09,z0],[b,h-.22,z0],[.5*(a+b),h-.31,z0],[a,h-.22,z0]]);
  }
  box(m,"districtPine",x,.73,z,w-.25,.14,d-.08);
  box(m,"districtWood",x,.52,z+d*.38,w-.38,.37,.18);
  for(let k=0;k<3;k++){
    const cx=x+(k-1)*w*.27;
    box(m,"districtSlat",cx,.89,z,w*.235,.18,d*.64);
    if(i===1 || i===3) {
      cylinder(m,i===3?"districtPot":"districtPine",cx,z,.96,1.30,.16,.28,10);
      cylinder(m,i===3?"districtPot":"districtSlat",cx,z,1.30,1.39,.28,.20,10);
    }else if(i===2) {
      for(let f=0;f<3;f++)box(m,clothNames[(f+k)%4],cx,1.0+f*.075,z,w*.19,.075,.64-f*.045);
    }else{
      for(const ax of [-.19,.16])for(const az of [-.17,.12])
        cylinder(m,k%2?"districtFruit":"districtMadder",cx+ax,z+az,.96,1.13,.11,.085,7);
    }
  }
}

function exchange(layout) {
  const m=mesh("yerevan-produce-exchange"),h=layout.hall;
  const midX=(h.minX+h.maxX)/2,midZ=(h.minZ+h.maxZ)/2;
  for(const b of layout.blocks) {
    if(!b.id.startsWith("exchange-"))continue;
    box(m,"districtRose",b.x,b.h/2,b.z,b.w,b.h,b.d);
    box(m,"districtRusset",b.x,.42,b.z,b.w+.08,.80,b.d+.08);
    box(m,"districtPale",b.x,b.h-.19,b.z,b.w+.18,.22,b.d+.18);
  }
  for(const door of layout.doors) {
    const side=door.normal[0]!==0, header=h.height-door.height;
    box(m,"districtApricot",door.x,door.height+header/2,door.z,
      side?h.wallThickness:door.width,header,side?door.width:h.wallThickness);
    for(const sign of [-1,1]){
      const x=door.x+(side?0:sign*(door.width/2+.1)),z=door.z+(side?sign*(door.width/2+.1):0);
      box(m,"districtPale",x,door.height/2,z,side?.68:.23,door.height,side?.23:.68);
    }
    box(m,"districtCopper",door.x,door.height+.10,door.z,side?.95:door.width+.55,.18,side?door.width+.55:.95);
    box(m,"districtCream",door.x,.025,door.z,side?1.16:door.width,.05,side?door.width:1.16);
  }
  pavingField(m,h.minX+.23,h.maxX-.23,h.minZ+.23,h.maxZ-.23,1.55,1.12,.020,
    ["districtCream","districtStone","districtStone","districtClay"]);
  // The two parallel roof pitches leave a high clerestory down the exchange.
  for(const side of [-1,1]) {
    const edge=midX+side*10.48,high=midX+side*1.1,z0=h.minZ-.44,z1=h.maxZ+.44;
    face(m,"districtCopper",[[edge,5.68,z0],[edge,5.68,z1],[high,6.59,z1],[high,6.59,z0]]);
    face(m,"districtWood",[[high,6.53,z0],[high,6.53,z1],[edge,5.60,z1],[edge,5.60,z0]]);
    for(let z=h.minZ+.6;z<h.maxZ;z+=3.4){
      strut(m,"districtWood",[edge,5.45,z],[high,6.36,z],.15,.17);
      strut(m,"districtWood",[edge,4.20,z],[edge-side*2.45,5.80,z],.13);
    }
  }
  box(m,"districtGlass",midX,6.53,midZ,2.24,.065,h.maxZ-h.minZ+.7);
  for(const t of layout.blocks.filter(b=>!b.id.startsWith("exchange-"))) {
    box(m,"districtPine",t.x,.96,t.z,t.w,.15,t.d);
    for(const sx of [-1,1])for(const sz of [-1,1])box(m,"districtWood",t.x+sx*t.w*.39,.46,t.z+sz*t.d*.37,.14,.92,.14);
    if(t.id==="scale-stand"){
      cylinder(m,"districtIron",t.x,t.z,1.04,1.22,.38,.34);
      box(m,"districtBrass",t.x,1.67,t.z,.10,.90,.10);
      box(m,"districtBrass",t.x,2.10,t.z,1.45,.09,.10);
      for(const dx of [-.53,.53]){
        strut(m,"districtIron",[t.x+dx,2.1,t.z],[t.x+dx,1.64,t.z],.028);
        cylinder(m,"districtCopper",t.x+dx,t.z,1.55,1.64,.18,.27);
      }
    }else for(const dx of [-1.02,0,1.02])box(m,"districtSlat",t.x+dx,1.20,t.z,.73,.34,.86);
  }
  // High windows along the inside wall make a second band of light above the weighing table.
  for(let z=-4.8;z<=6;z+=3.38){
    box(m,"districtReveal",h.maxX-.238,3.58,z,.08,1.45,1.95);
    box(m,"districtGlass",h.maxX-.29,3.58,z,.07,1.18,1.64);
    box(m,"districtPale",h.maxX-.33,2.87,z,.30,.10,2.02);
  }
  return m;
}

function gallery(layout) {
  const m=mesh("yerevan-dyers-gallery");
  for(const s of layout.walkSurfaces) {
    const {minX,maxX,minZ,maxZ,startY,endY}=s;
    const height=(x,z)=>startY+(endY-startY)*(s.axis==="x"?(x-minX)/(maxX-minX):(z-minZ)/(maxZ-minZ));
    const corners=[[minX,minZ],[minX,maxZ],[maxX,maxZ],[maxX,minZ]];
    const top=corners.map(([x,z])=>[x,height(x,z)+.018,z]);
    face(m,"districtClay",top);
    for(let i=0;i<4;i++){
      const a=top[i],b=top[(i+1)%4];
      face(m,"districtRusset",[[a[0],-.04,a[2]],a,b,[b[0],-.04,b[2]]]);
    }
    const alongX=s.axis==="x",span=alongX?maxX-minX:maxZ-minZ;
    for(let d=.7;d<span;d+=1.45){
      const x=alongX?minX+d:(minX+maxX)/2,z=alongX?(minZ+maxZ)/2:minZ+d,y=height(x,z);
      box(m,"districtPale",x,y+.031,z,alongX?.062:maxX-minX,.016,alongX?maxZ-minZ:.062);
    }
    const sides=s.id==="upper-gallery"?[]:[-1,1];
    for(const sign of sides){
      const points=[];
      for(let i=0;i<=6;i++){
        const t=i/6,x=alongX?minX+t*(maxX-minX):sign<0?minX:maxX;
        const z=alongX?(sign<0?minZ:maxZ):minZ+t*(maxZ-minZ),y=height(x,z);
        box(m,"districtIron",x,y+.50,z,.075,.98,.075);
        points.push([x,y+.99,z]);
      }
      strut(m,"districtCopper",points[0],points[6],.075);
    }
  }
  for(const [a,b] of [[[ -20,4,-19],[-13,4,-19]],[[-13,4,-19],[-13,4,-9]],[[-20,4,-13],[-20,4,-9]]]){
    strut(m,"districtCopper",a,b,.09);
    for(let i=0;i<=3;i++){
      const x=a[0]+(b[0]-a[0])*i/3,z=a[2]+(b[2]-a[2])*i/3;
      box(m,"districtIron",x,3.52,z,.085,1,.085);
    }
  }
  return m;
}

function clockTower(t) {
  const m=mesh("yerevan-split-clock"),{x,z}=t;
  box(m,"districtRusset",x,.25,z,t.w,.5,t.d);
  box(m,"districtApricot",x,.62,z,t.w-.26,.25,t.d-.26);
  for(const [side,height] of [[-1,14.6],[1,13.15]]){
    const cx=x+side*.99;
    box(m,"districtRose",cx,(height+.70)/2,z,.84,height-.70,1.53);
    for(let y=1.2;y<height-.5;y+=1.16)box(m,"districtRusset",cx,y,z,.88,.055,1.57);
    box(m,"districtCopper",cx,height-.13,z,1.00,.26,1.74);
  }
  box(m,"districtCopper",x,10.38,z,3.31,3.55,2.20);
  for(const [nx,nz] of [[0,-1],[1,0],[0,1],[-1,0]]){
    const out=nx?1.68:1.13;
    const at=(u,v,lip)=>[x+nx*(out+lip)+nz*u,10.38+v,z+nz*(out+lip)-nx*u];
    const circle=(mat,rad,lip)=>{
      const points=[];
      for(let i=0;i<32;i++){const a=i*Math.PI/16;points.push(at(rad*Math.cos(a),rad*Math.sin(a),lip));}
      face(m,mat,points);
    };
    const r=nx?.91:1.40;
    circle("districtBrass",r,.02);circle("districtClock",r*.92,.031);
    for(let i=0;i<12;i++){
      const a=i*Math.PI/6,dx=Math.sin(a),dy=Math.cos(a);
      strut(m,"districtIron",at(dx*r*.71,dy*r*.71,.055),at(dx*r*.85,dy*r*.85,.055),.049);
    }
    strut(m,"districtIron",at(0,0,.082),at(-r*.36,r*.40,.082),.095);
    strut(m,"districtIron",at(0,0,.089),at(r*.62,r*.24,.089),.064);
  }
  return m;
}

export function applyDistrict(scene,layout) {
  const houses=mesh("yerevan-market-frontages");
  layout.frontages.forEach((b,i)=>streetHouse(houses,b,i));
  const market=mesh("yerevan-market-stalls");
  layout.stalls.forEach((s,i)=>stall(market,s,i));
  const models=[ground(layout),houses,market,exchange(layout),gallery(layout),clockTower(layout.landmark)];
  return {...scene,materials:{...scene.materials,...materials},meshes:[...scene.meshes,...models],
    instances:[...scene.instances,...models.map(m=>instance(m.id,0,0,0))]};
}
