import {box, face, mesh, solid, strut} from "../../depot/geometry.js";

const colours={
  carEnamel:"#34685f",carLight:"#588479",carCream:"#ddcfaa",carShadow:"#354840",
  carFloor:"#837264",carOak:"#9d8971",carSole:"#525b55",carRivet:"#b3ada0",
  carRoof:"#6d7a73",carDatum:"#e7ba68",carLetter:"#fff0c9"
};
export const inspectionCarrierMaterials=Object.fromEntries(
  Object.entries(colours).map(([name,color])=>[name,{color}])
);

// The colour bands and compressed grotesque capitals are painted directly on each end.
const strokes={
  I:[[[0,1],[.7,1]],[[.35,1],[.35,0]],[[0,0],[.7,0]]],
  N:[[[0,0],[0,1],[.7,0],[.7,1]]],S:[[[.7,.84],[.57,1],[.13,1],[0,.85],[0,.65],[.12,.55],[.58,.45],[.7,.33],[.7,.15],[.56,0],[.12,0],[0,.14]]],
  P:[[[0,0],[0,1],[.5,1],[.7,.82],[.7,.63],[.51,.49],[0,.49]]],
  E:[[[.7,1],[0,1],[0,0],[.7,0]],[[0,.5],[.55,.5]]],
  C:[[[.7,.84],[.55,1],[.16,1],[0,.83],[0,.17],[.16,0],[.55,0],[.7,.16]]],
  T:[[[0,1],[.7,1]],[[.35,1],[.35,0]]],
  O:[[[.17,1],[.52,1],[.7,.82],[.7,.18],[.52,0],[.17,0],[0,.18],[0,.82],[.17,1]]],
  "0":[[[.17,1],[.5,1],[.66,.83],[.66,.16],[.49,0],[.15,0],[0,.16],[0,.83],[.17,1]]],
  "4":[[[.56,0],[.56,1],[0,.30],[.72,.30]]]
};
function lettering(m,word,h,at) {
  const start=-(word.length-.25)*h/2;
  [...word].forEach((letter,i)=>{
    for(const path of strokes[letter])for(let j=1;j<path.length;j++){
      const [ax,ay]=path[j-1],[bx,by]=path[j];
      const dx=bx-ax,dy=by-ay,len=Math.hypot(dx,dy),r=.068;
      const u=dy*r/len,v=-dx*r/len,capX=dx*r/len,capY=dy*r/len;
      const points=[[ax+u-capX,ay+v-capY],[ax-u-capX,ay-v-capY],
        [bx-u+capX,by-v+capY],[bx+u+capX,by+v+capY]];
      face(m,"carLetter",points.map(([x,y])=>at(start+(i+x)*h,(y-.5)*h)));
    }
  });
}

function boardingPlate(m,s) {
  const {x,z,width,depth,startY,endY}=s;
  const left=x-width/2,right=x+width/2,near=z-depth/2,far=z+depth/2;
  const skin=(z0,z1,y0,y1,l,r,thick,mat)=>solid(m,mat,[
    [l,y0-thick,z0],[r,y0-thick,z0],[r,y0,z0],[l,y0,z0],
    [l,y1-thick,z1],[r,y1-thick,z1],[r,y1,z1],[l,y1,z1]
  ]);
  skin(near,far,startY,endY,left,right,.046,"carSole");
  for(const xx of [left+.04,right-.04])
    skin(near,far,startY+.003,endY+.003,xx-.032,xx+.032,.015,"carDatum");
  for(let i=1;i<=8;i++){
    const v=i/9,zc=near+depth*v,y=startY+(endY-startY)*v;
    const dy=(endY-startY)*.011/depth;
    skin(zc-.011,zc+.011,y-dy+.006,y+dy+.006,left+.11,right-.11,.012,"carRivet");
  }
}

function floorAndShoes(m,s) {
  const {x,z,width,depth,startY:y}=s;
  box(m,"carShadow",x,y-.085,z,width,.16,depth);
  for(const i of [-1,1])for(const j of [-1,1]){
    box(m,"iron",x+i*1.61,.060,z+j*1.72,.49,.12,.59);
    box(m,"carSole",x+i*1.61,.025,z+j*1.72,.66,.05,.69);
  }
  const left=x-width/2,far=z+depth/2,near=z-depth/2;
  for(let i=0;i<16;i++){
    const l=left+width*i/16+.006,r=left+width*(i+1)/16-.006;
    face(m,i%5===1?"carOak":"carFloor",[[l,y,near],[l,y,far],[r,y,far],[r,y,near]]);
  }
  for(const j of [-1,1]){
    const zz=z+j*depth/2;
    box(m,"carRivet",x,y-.003,zz,2,.018,.12);
    for(let i=-3;i<=3;i++)box(m,"iron",x+i*.27,y+.008,zz,.042,.004,.036);
  }
}

function endDoor(m,door,dir) {
  const {x,z,width,height}=door;
  // The local horizontal axis goes right as viewed by a person boarding at this end.
  const at=(u,y,out)=>[x-dir*u,y,z+dir*out];
  const part=(mat,u,y,out,w,h,d)=>box(m,mat,...at(u,y,out),w,h,d);
  for(const side of [-1,1]){
    const u=side*(width/2+.5);
    part("carEnamel",u,1.635,0,1,2.79,.20);
    part("carCream",u,2.12,.102,.974,1.38,.012);
    part("carDatum",u,1.37,.105,.98,.068,.016);
    part("carShadow",side*(width/2+.045),1.39,0,.09,2.30,.252);
    part("carRivet",side*(width/2+.079),1.40,.129,.023,2.28,.031);
    // Stowed telescoping gates: two deep channels, a slatted light and an upright grab handle.
    const outer=side*(width/2+.87);
    part("carShadow",u,2.15,.122,.70,.55,.033);
    for(let j=0;j<4;j++)part("carLight",u,1.95+j*.123,.144,.65,.071,.042);
    part("carLight",outer,1.51,.119,.045,2.42,.044);
    const grab=side*(width/2+.18);
    for(const y of [.74,1.50])part("zinc",grab,y,.148,.07,.075,.088);
    part("carRivet",grab,1.12,.194,.042,.81,.053);
    part("carShadow",u,1.04,.121,.50,.414,.040);
    lettering(m,"04",.23,(a,b)=>at(u+a,1.04+b,.145));
    for(const y of [.38,1.28,1.59,2.86])part("carRivet",outer,y,.147,.038,.036,.016);
  }
  part("carCream",0,(height+3.03)/2,0,width,3.03-height,.2);
  part("carShadow",0,height+.026,0,width,.052,.239);
  part("carShadow",0,2.79,.116,2.86,.382,.069);
  lettering(m,"INSPECTION",.244,(u,v)=>at(u,2.79+v,.154));
  for(const side of [-1,1])part("carDatum",side*1.35,2.79,.155,.035,.21,.012);
}

function sides(m,view,back) {
  const deck=.24;
  box(m,"carEnamel",view.x,(view.h+deck)/2,view.z,view.w,view.h-deck,view.d);
  box(m,"carSole",view.x,view.h-.047,view.z,view.w+.014,.094,view.d);
  box(m,"carDatum",view.x,.94,view.z,view.w+.006,.045,view.d);
  box(m,"carEnamel",back.x,(3.03+deck)/2,back.z,back.w,3.03-deck,back.d);
  // The pale interior lining forms a clean ground for the seat, log and rope samples.
  box(m,"carCream",back.x-.099,1.90,back.z,.012,2.18,back.d-.20);
  box(m,"carCream",back.x+.104,2.10,back.z,.016,1.40,back.d-.03);
  box(m,"carDatum",back.x+.103,1.35,back.z,.016,.07,back.d-.03);
  for(const side of [view,back]){
    const out=side===view?-1:1;
    for(const d of [-1,1]){
      const end=side.z+d*(side.d/2-.062);
      box(m,"carShadow",side.x,1.64,end,.20,2.79,.125);
      box(m,"carLight",side.x+out*.105,1.65,end,.033,2.77,.086);
      box(m,"carLight",side.x,1.91,side.z+d*2.10,.10,1.63,.081);
    }
    box(m,"carEnamel",side.x,2.906,side.z,.20,.292,side.d);
    box(m,"carCream",side.x+out*.102,2.91,side.z,.016,.17,side.d);
    for(let k=0;k<9;k++){
      const z=side.z-1.96+k*.49;
      box(m,"carRivet",side.x+out*.104,.41,z,.015,.04,.04);
    }
  }
  for(let i=0;i<5;i++){
    const z=back.z+(i-2)*.79;
    box(m,"carLight",back.x+.107,.87,z,.027,.73,.045);
  }
}

function crownAndHanger(m,x,z) {
  // Fold the roof down at the eaves. The detached trolley above it is aligned across the yard.
  const xs=[-2.11,-1.91,-1.35,1.35,1.91,2.11],ys=[3.03,3.14,3.22,3.22,3.14,3.03];
  const front=z-2.49,rear=z+2.49;
  for(let i=1;i<xs.length;i++){
    const l=x+xs[i-1],r=x+xs[i],a=ys[i-1],b=ys[i],t=.074;
    solid(m,"carRoof",[[l,a,front],[r,b,front],[r,b+t,front],[l,a+t,front],
      [l,a,rear],[r,b,rear],[r,b+t,rear],[l,a+t,rear]]);
    for(const dz of [-2.34,-1.25,0,1.25,2.34])
      strut(m,"zincLip",[l,a+t+.012,z+dz],[r,b+t+.012,z+dz],.044,.026);
  }
  for(const side of [-1,1]){
    box(m,"carShadow",x+side*2.075,3.044,z,.106,.087,4.99);
    box(m,"cinnabar",x+side*.94,3.32,z,.46,.10,2.44);
    for(const d of [-1,1]){
      const a=[x+side*.94,3.34,z+d*1.05],b=[x+side*.31,4.13,z+d*.14];
      strut(m,"carShadow",a,b,.13,.16);
      box(m,"pin",...a,.24,.10,.25);
    }
  }
  box(m,"carEnamel",x,4.12,z,.96,.18,.48);
  box(m,"carShadow",x,4.36,z,.21,.37,.20);
  for(const d of [-1,1]){
    const rail=z+d*.13;
    strut(m,"rimShade",[x-.58,4.64,rail],[x,4.45,rail],.10,.095);
    strut(m,"rimShade",[x,4.45,rail],[x+.58,4.64,rail],.10,.095);
  }
  for(const offset of [-.55,.55]){
    const cx=x+offset,cy=4.65;
    for(let k=0;k<16;k++){
      const p=a=>[cx+.16*Math.cos(a),cy+.16*Math.sin(a),z];
      strut(m,"carSole",p(k*Math.PI/8),p((k+1)*Math.PI/8),.087,.081);
    }
    for(const a of [0,Math.PI/3,2*Math.PI/3]){
      const u=.14*Math.cos(a),v=.14*Math.sin(a);
      strut(m,"carRivet",[cx-u,cy-v,z],[cx+u,cy+v,z],.033);
    }
    box(m,"pin",cx,cy,z,.074,.074,.39);
  }
}

export function buildInspectionCarrier(plan) {
  const m=mesh("kestrel-parked-inspection-carrier");
  const surfaces=plan.walkSurfaces,deck=surfaces.find(s=>s.id==="inspection-cabin-deck");
  floorAndShoes(m,deck);
  for(const s of surfaces.filter(s=>s.id==="inspection-south-plate" || s.id==="inspection-north-plate"))boardingPlate(m,s);
  sides(m,plan.blocks.find(b=>b.id==="inspection-view-screen"),plan.blocks.find(b=>b.id==="inspection-bench-wall"));
  for(const door of plan.doors.filter(d=>d.id.startsWith("inspection-")))endDoor(m,door,Math.sign(door.z-deck.z));
  crownAndHanger(m,deck.x,deck.z);
  return m;
}
