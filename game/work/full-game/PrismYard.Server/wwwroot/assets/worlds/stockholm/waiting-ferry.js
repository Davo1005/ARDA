import {loadingFrames} from "./catkin.js";
import {box,face,mesh,strut} from "../../depot/geometry.js";

// The playable quay ends at z = -32. The waiting ferry, lock and its two
// abutments stand beyond the rail, over the canal's existing -0.79 m surface.
const water=-.79;
const iron="ferryBlue",ivory="ferryCream",rail="ferryGreen",ink="ferryFlap",paint="ferryRed",
  trim="ferryGold",gold="rimeFunnel",glass="ferryGlass",frost="rimeInsulation";

// Opaque hull plates, window bezels and gate fittings overlap their mounts.
// Face order is -Z, +Z, -X, +X, bottom, top; remove enclosed faces highest first.
function fittedBox(m,material,x,y,z,w,h,d,enclosed=[]){
  box(m,material,x,y,z,w,h,d);
  const first=m.faces.length-6;
  for(const side of enclosed)m.faces.splice(first+side,1);
}

function stack(m,x,z,bottom,top,r,material,cap=true){
  const ring=y=>Array.from({length:10},(_,i)=>{
    const angle=.2*i*Math.PI;
    return [x+r*Math.cos(angle),y,z+r*Math.sin(angle)];
  });
  const a=ring(bottom),b=ring(top);
  for(let i=0;i<a.length;i++){
    const j=(i+1)%a.length;
    face(m,material,[a[i],b[i],b[j],a[j]]);
  }
  if(cap)face(m,ink,b.reverse());
}

function waitingFerry(){
  const m=mesh("rime-ferry"),cx=-.35;
  const part=(material,x,y,z,w,h,d,enclosed)=>fittedBox(m,material,cx+x,y,z,w,h,d,enclosed);
  const cable=(a,b,width,mat=iron)=>strut(m,mat,[cx+a[0],a[1],a[2]],[cx+b[0],b[1],b[2]],width);
  // Stations run from the transom to the stem. The rounded bow flares
  // above the waterline and rises at the stem to catch the spray.
  const sections=[[-51,1.92,.57],[-50,2.47,.61],[-46,2.6,.68],[-43,2.5,.8],
    [-41.45,2.1,.91],[-40.5,1.34,1.01],[-40.04,.42,1.1],[-40,.035,1.1]];
  for(const sign of [-1,1]){
    const point=([z,w,y],h,scale=1)=>[cx+sign*w*scale,h===null?y:h,z];
    for(let i=1;i<sections.length;i++){
      const a=sections[i-1],b=sections[i];
      for(const [mat,lo,hi,r0,r1] of [[paint,water-.02,-.47,.79,.91],[iron,-.47,.31,.91,.985],
        [ivory,.31,.44,.985,1],[rail,.44,null,1,1]]){
        const pts=[point(a,lo,r0),point(a,hi,r1),point(b,hi,r1),point(b,lo,r0)];
        face(m,mat,sign>0?pts:pts.reverse());
      }
      cable([sign*a[1],a[2],a[0]],[sign*b[1],b[2],b[0]],.076,ivory);
      const deck=[[cx,a[2],a[0]],[cx,b[2],b[0]],point(b,null),point(a,null)];
      face(m,"ferryOak",sign>0?deck:deck.reverse());
      if(i>1 && i<7){
        const post=p=>[sign*p[1]*.96,p[2]+.52,p[0]];
        cable([sign*a[1]*.96,a[2],a[0]],post(a),.045,ivory);
        cable(post(a),post(b),.052,ivory);
      }
    }
  }
  // Close the stem and link the two sections of bow rail. A ring buoy
  // hangs on the rail without filling the opening in its centre.
  part(rail,0,.15,-40.01,.087,1.91,.053);
  part(ivory,0,1.62,-40.04,.86,.052,.052);
  for(const s of [-1,1])part(ivory,s*.402,1.36,-40.04,.047,.52,.047,[5]);
  const ring=(i,r)=>[cx+r*Math.cos(i*Math.PI/8),1.43+r*Math.sin(i*Math.PI/8),-39.98];
  for(let i=0;i<16;i++)face(m,i%4===0?ivory:paint,
    [ring(i,.21),ring(i,.33),ring(i+1,.33),ring(i+1,.21)]);
  part(iron,0,-.11,-50.99,3.83,1.34,.06);
  part(ivory,0,1.53,-46.85,4.26,1.87,7.33,[5]);
  part(paint,0,1.02,-46.85,4.32,.22,7.39);
  part(rail,0,2.48,-46.83,4.65,.19,7.9,[5]);
  part(frost,0,2.595,-46.83,4.7,.058,7.94);
  for(const s of [-1,1]){
    for(let i=0;i<6;i++)part(i===2?"lampGlass":glass,s*2.139,1.83,-49.73+i*1.12,.04,.73,.78,[s<0?3:2]);
    for(const x of [.74,1.56]){
      part(iron,s*x,1.84,-43.16,.7,.81,.13,[0]);
      part(x===.74?glass:"lampGlass",s*x,1.84,-43.084,.56,.66,.04,[0]);
    }
    part(ink,s*1.12,.46,-40.56,.21,.61,.25);
    // Twin brass funnels are also the two marks on the porters' plate.
    stack(m,cx+s*1.28,-47.65,2.57,5.41,.45,gold,false); // The black collar encloses the gold cap.
    stack(m,cx+s*1.28,-47.65,4.84,5.04,.466,paint);
    stack(m,cx+s*1.28,-47.65,5.39,5.62,.5,ink);
  }
  part(rail,0,1.64,-43.09,.67,1.59,.09,[5]);
  part("lampGlass",0,2.07,-43.03,.44,.42,.05,[0]);
  part(ivory,0,3.19,-44.71,3.25,1.16,2.8,[5,4]);
  for(let i=-2;i<=2;i++)part(i===1?"lampGlass":iron,i*.61,3.32,-43.27,.51,.63,.12,[0]);
  part(rail,0,3.82,-44.7,3.67,.15,3.18,[5]);
  part(frost,0,3.93,-44.7,3.72,.08,3.2);
  part(iron,0,4.94,-44.19,.087,2.08,.087,[5,4]);
  part(trim,0,5.29,-44.19,1.19,.065,.077);
  part("lampGlass",0,6.025,-44.19,.161,.21,.17);
  for(const s of [-1,1]){
    cable([0,5.66,-44.19],[s*1.61,3.94,-44.19],.024);
    part(s<0?paint:"rimeTray",s*1.74,3.7,-43.23,.24,.22,.32);
    for(const z of [-42,-48])cable([s*2.05,1.02,z],[s*4.4,.18,z+1.8],.056,"timber");
  }
  loadingFrames(m,cx);
  return m;
}

function closedLock(){
  const m=mesh("rime-lock"),z=-35.78;
  const block=(material,x,y,d,w,h,depth,enclosed)=>fittedBox(m,material,x,y,z+d,w,h,depth,enclosed);
  for(const s of [-1,1]){
    // Continue both stone quay walls beyond the last playable paving.
    block("granite",s*5.26,-.48,-7.95,1.54,.98,23.38);
    block("graniteLight",s*5.26,.029,-7.95,1.59,.084,23.38);
    block("bridgeJoint",s*3.98,.13,0,1.11,1.86,2.48);
    block("bridgeSlate",s*3.98,1.48,0,.8,1.2,1.32,[5,4]);
    block(ink,s*3.98,1.54,.696,.62,.97,.098);
    for(const h of [1.33,1.64])block("rimeLatch",s*3.98,h,.766,.356,.147,.063);
    block(iron,s*3.98,2.135,0,1.06,.196,1.61,[5]);
    block(frost,s*3.98,2.262,0,1.09,.08,1.67);
    block("brass",s*3.98,2.42,0,.101,.29,.11,[5,4]);
    block("rimePulse",s*3.98,2.605,0,.194,.17,.194);
    block(rail,s*1.76,-.11,0,3.48,1.46,.4,[5]);
    for(const y of [-.48,-.14,.2])block("bridgeSlateCool",s*1.76,y,.247,3.34,.235,.123,[s<0?2:3,0]);
    block(iron,s*1.76,.56,0,3.53,.18,.6,[3,2]);
    block(frost,s*1.76,.676,0,3.5,.069,.65);
    for(const x of [.2,1.48,2.95])block("bridgeJoint",s*x,-.05,.32,.149,1.35,.178);
    strut(m,trim,[s*.44,-.59,z+.414],[s*2.93,.48,z+.414],.124);
    for(const x of [2.7,3.1])block("rimePulse",s*x,.536,.317,.204,.115,.04);
  }
  block(ink,0,.19,.42,1.43,1.39,.18);
  block("rimeLatch",0,.19,.541,1.18,1.15,.078);
  block(ink,0,.18,.59,.94,.91,.039);
  block("rimeLatch",0,.31,.63,.54,.38,.071);
  block(ink,0,.226,.675,.28,.31,.04);
  block("rimeLatch",0,.036,.726,.7,.394,.086);
  block(ink,0,.046,.79,.105,.208,.048);
  return m;
}

export const lockMeshes=[closedLock(),waitingFerry()];
