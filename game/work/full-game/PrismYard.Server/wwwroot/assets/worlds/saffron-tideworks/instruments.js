// Original joinery, staggered ceramic courses and instrument housings, UX/UI 02.
import {box, face, mesh, strut} from "../../depot/geometry.js";

function louver(model, x, z, width, turn) {
  // Local U spans the wall and V projects away from it; the asymmetric blade section
  // makes each saffron edge catch warm light while its folded underside stays in shade.
  const point=(u,y,v)=>[x+Math.cos(turn)*u+Math.sin(turn)*v, y, z-Math.sin(turn)*u+Math.cos(turn)*v];
  const panel=(mat,u0,u1,y0,y1,v)=>face(model,mat,
    [point(u0,y0,v),point(u1,y0,v),point(u1,y1,v),point(u0,y1,v)]);
  const half=width/2;
  panel("shutterDark",-half,half,2.78,4.32,.012);
  for(let row=0;row<5;row++){
    const y=2.86+row*.30;
    const a=point(-half,y+.16,.08), b=point(half,y+.16,.08);
    const c=point(half,y,.34), d=point(-half,y,.34);
    face(model,row%3===0?"sunEdge":"saffron",[a,d,c,b]);
    face(model,"ochre",[d,c,point(half,y-.085,.30),point(-half,y-.085,.30)]);
  }
  for (const u of [-half,0,half]) {
    const r=.048;
    panel("nickel",u-r,u+r,2.74,4.37,.36);
  }
}

const shades=(name,from,to,count)=>Object.fromEntries(Array.from({length:count},(_,i)=>
  [name+i,"#"+from.map((a,k)=>Math.round(a+(to[k]-a)*i/(count-1)).toString(16).padStart(2,"0")).join("")]));
export const lightPigments={
  ...shades("filtered",[119,141,139],[224,199,142],24),
  ...shades("baseShadow",[69,90,88],[119,141,139],10)
};
function shutterPool(m, x, z, width, depth) {
  // Penumbra widens with distance from the slats. The glaze seams cross the light
  // at their real world positions, so a sun stripe does not replace a ceramic joint.
  const p=(u,v)=>[x+u*width+v*1.64,-.008,z+v*depth+.34*u];
  const across=9, along=54;
  for(let j=0;j<along;j++)for(let i=0;i<across;i++){
    const u=(i+.5)/across, v=(j+.5)/along;
    const edge=Math.min(1,u*7,(1-u)*7,v*8,(1-v)*6);
    const band=.5+.5*Math.cos(2*Math.PI*(v*4.7+u*.36));
    const intensity=edge*(.19+(1-v*.38)*.80*band**(.62+u*.49));
    face(m,"filtered"+Math.round(23*intensity),[p(i/across,j/along),p(i/across,(j+1)/along),
      p((i+1)/across,(j+1)/along),p((i+1)/across,j/along)]);
  }
}
function contactShade(m,pier) {
  // A compact ambient-occlusion footprint, biased away from the incoming sun.
  const point=(k,t)=>{
    const a=k*2*Math.PI/32,c=Math.cos(a),s=Math.sin(a);
    const stretch=Math.max(Math.abs(c),Math.abs(s));
    return [pier.x+c*(pier.w*.50/stretch+t*.53)-t*.14,-.002,
      pier.z+s*(pier.d*.50/stretch+t*.44)+t*.12];
  };
  for(let i=0;i<32;i++)for(let j=0;j<9;j++){
    const a=j/9,b=(j+1)/9;
    face(m,"baseShadow"+j,[point(i,a),point(i,b),point(i+1,b),point(i+1,a)]);
  }
}

function drum(model,x,y,z,diameter,depth){
  const rim=(i,distance)=>[x+distance,y+Math.sin(i*Math.PI/10)*diameter/2,z+Math.cos(i*Math.PI/10)*diameter/2];
  for(let i=0;i<20;i++){
    face(model,"nickel",[rim(i,0),rim(i+1,0),rim(i+1,depth),rim(i,depth)]);
    face(model,i%5===0?"copper":"charcoal",[[x+depth,y,z],rim(i,depth),rim(i+1,depth)]);
  }
}

export function instruments(plan) {
  const walls=mesh("saffron-shutter-bays");
  const apparatus=mesh("saffron-gauge-instrument");
  const courtyard=mesh("saffron-court-datum-lines");
  const pier=plan.blocks.find(block=>block.id==="gauge-pier");
  const front=plan.doors.find(door=>door.id==="south-entry"), east=plan.doors.find(door=>door.id==="east-return");
  const px=pier.x, pz=pier.z;
  // Below the 0.90 m datum, varied glaze tiles form short staggered courses.
  // At avatar eye and shoulder height the quiet mineral plaster is uninterrupted.
  for(const wall of plan.blocks.filter(b=>b.kind==="wall")){
    const alongX=wall.w>wall.d, length=alongX?wall.w:wall.d;
    const tiles=Math.max(2,Math.round(length/.90));
    for(let r=0;r<2;r++)for(let c=0;c<=tiles;c++){
      const a=Math.max(0,(c-(r?.5:0))*length/tiles),b=Math.min(length,(c+1-(r?.5:0))*length/tiles);
      if(b-a<.04)continue;
      const u=(a+b-length)/2, mat=(r+c)%7===0?"glaze":(r+c)%3===0?"deepGlaze":"ceramic";
      box(walls,mat,wall.x+(alongX?u:0),.24+r*.43,wall.z+(alongX?0:u),
        alongX?b-a-.024:wall.w+.052,.415,alongX?wall.d+.052:b-a-.024);
    }
  }
  for(const x of [.18,2.54,4.90,7.26]){
    louver(walls,x,front.z-.212,2.14,Math.PI);
    louver(walls,x,front.z+.212,2.14,0);
  }
  for (const z of [-3.96,-1.74,.48]) {
    louver(walls,east.x+.21,z,1.94,Math.PI/2);
    louver(walls,east.x-.21,z,1.94,-Math.PI/2);
  }
  // South entrance has a projecting shade and scalloped fly-end; east return uses two tall jamb stripes.
  box(walls,"shutterDark",front.x,3.51,front.z-.50,front.width+.68,.13,1.44);
  for(let i=0;i<10;i++){
    const u=(i-4.5)*(front.width+.52)/10;
    box(walls,i%3===0?"sunEdge":"saffron",front.x+u,3.61,front.z-.53,.46,.095,1.43);
  }
  for(const s of [-1,1]){
    box(walls,"bottle",front.x+s*(front.width/2+.12),1.60,front.z,.22,3.20,.58);
    box(walls,"bottle",east.x,1.60,east.z+s*(east.width/2+.12),.57,3.20,.20);
    box(walls,"sunEdge",east.x+.31,2.23,east.z+s*(east.width/2+.15),.045,1.60,.12);
  }
  const back=pz+pier.d/2, right=px+pier.w/2, frontFace=pz-pier.d/2;
  // Enamel scale plate to the south; two guide wheels, a tension cable and inspection ribs to the east.
  box(apparatus,"shutterDark",px,5.45,frontFace-.018,1.23,10.25,.040);
  for(let i=0;i<36;i++) {
    const w=i%4===0?.89:i%2===0?.58:.28;
    box(apparatus,i%4===0?"sunEdge":"ivory",px-.55+w/2,.52+i*.29,frontFace-.052,w,i%4===0?.104:.060,.022);
  }
  for(const height of [1.65,5.45,9.23]){
    drum(apparatus,right+.025,height,pz,.57,.067);
    box(apparatus,"copper",right+.036,height,pz,.08,.21,.15);
  }
  box(apparatus,"nickel",right+.05,5.42,pz+.31,.055,9.2,.045);
  for(let i=0;i<8;i++)box(apparatus,"ochre",px,1.13+i*1.08,back+.032,1.14,.092,.058);
  box(apparatus,"sunEdge",px,10.68,pz,pier.w+.045,.31,pier.d+.045);
  box(apparatus,"ivory",px,11.27,pz,pier.w+.06,.12,pier.d+.06);
  for(const s of [-1,1])box(apparatus,"nickel",px+s*.65,5.4,frontFace-.022,.075,10.5,.08);
  const onFloor=(mat,x,z,w,d,y)=>face(courtyard,mat,
    [[x-w/2,y,z-d/2],[x-w/2,y,z+d/2],[x+w/2,y,z+d/2],[x+w/2,y,z-d/2]]);
  onFloor("bottle",front.x,-9.20,.42,10.8,.012);
  for(let i=0;i<12;i++){
    onFloor("ivory",front.x,-13.95+i*.84,.32,.12,.018);
  }
  for(let x=-8.8;x<8.6;x+=1.05) {
    onFloor("grout",x,1.5,.022,14.6,.007);
  }
  for(let z=-5.6;z<8.9;z+=1.05)onFloor("grout",-.5,z,18.6,.022,.007);
  for(const [x,z,w,d] of [[2.1,-3.5,3.8,3.15],[-6.8,1.3,2.8,4.2],[-.35,3.1,1.9,1.8]])
    shutterPool(courtyard,x,z,w,d);
  contactShade(courtyard,pier);
  // Dark return sill carries a pair of flush brass beads on its approach.
  onFloor("bottle",east.x,east.z,.48,east.width,.021);
  for(const x of [east.x+.52,east.x+.86])onFloor("sunEdge",x,east.z,.13,east.width-.16,.024);
  for(const x of [-8.5,-4.4,-.3,3.8,7.9]){
    strut(walls,"nickel",[x,4.57,-5.81],[x,5.36,-2.92],.105,.13);
    strut(walls,"nickel",[x,5.36,-2.92],[x,4.57,.02],.105,.13);
  }
  return [walls,apparatus,courtyard];
}
