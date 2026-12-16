import {box,face,mesh} from "../../depot/geometry.js";

const finishes={
  basinIron:"#536a69",basinLight:"#87998c",basinCap:"#a58d6c",basinTar:"#354e50",
  basinBolt:"#d1b879",floatBronze:"#ac753e",floatPolish:"#efd096",hempShade:"#635343",hempFibre:"#c6ad7b",
  staffEnamel:"#f2ead1",staffInk:"#233d44",staffTeal:"#247778",staffOchre:"#a95534",
  chamberSurface:"#779e9f",chamberRipple:"#b6d0c7",chamberBelow:"#517b81",
  chamberPane:"#659095",chamberRim:"#c3ded4",chamberShade:"#41666f",
  jadeBase:"#337b72",jadeLight:"#6bafa0",jadeShadow:"#2b675f",jadeFlash:"#c9e3d4",
  amberBase:"#bb873f",amberLight:"#dcb66f",amberShadow:"#996735",amberFlash:"#f4e2ac"
};
export const channelExhibitMaterials=Object.fromEntries(Object.entries(finishes).map(([id,color])=>[id,{color}]));
const tau=2*Math.PI;
const zCenter=-20.5;
const tanks=[
  {x:-29.15,level:.60,palette:"jade"},
  {x:-23.05,level:1.10,palette:"amber"}
];

function top(m,material,x,y,z,w,d){
  face(m,material,[[x-w/2,y,z-d/2],[x-w/2,y,z+d/2],[x+w/2,y,z+d/2],[x+w/2,y,z-d/2]]);
}
function front(m,material,x,y,z,w,h){
  face(m,material,[[x-w/2,y-h/2,z],[x-w/2,y+h/2,z],[x+w/2,y+h/2,z],[x+w/2,y-h/2,z]]);
}
function stud(m,x,y,z,r){
  face(m,"basinBolt",Array.from({length:8},(_,i)=>[x+r*Math.cos(-i*tau/8),y+r*Math.sin(-i*tau/8),z]));
}
const type={
  "0":["01110","11011","11011","11011","11011","11011","01110"],
  "1":["00110","01110","00110","00110","00110","00110","01111"],
  "6":["01111","11000","11000","11110","11011","11011","01110"],
  C:["111","100","100","100","111"],M:["10001","11011","10101","10001","10001"]
};
function lettering(m,word,x,y,z,p,material){
  const glyphs=[...word].map(c=>type[c]);
  let left=x-(glyphs.reduce((sum,g)=>sum+g[0].length+1,0)-1)*p/2;
  for(const g of glyphs){
    for(let i=0;i<g.length;i++)for(const run of g[i].matchAll(/1+/g)){
      front(m,material,left+(run.index+run[0].length/2)*p,y+((g.length-1)/2-i)*p,z,run[0].length*p,p);
    }
    left+=(g[0].length+1)*p;
  }
}
function referenceStaff(m,x,z,datum){
  box(m,"basinTar",x,.86,z,.80,1.46,.084);
  box(m,"basinBolt",x,.86,z-.045,.772,1.425,.020);
  box(m,"staffEnamel",x,.86,z-.060,.744,1.402,.019);
  const f=z-.071;
  for(let cm=20;cm<=150;cm+=5){
    const major=cm%10===0,length=major?.111:.063;
    front(m,"staffInk",x-.328+length/2,cm/100,f,length,major?.014:.009);
  }
  for(const [value,color] of [[.60,"staffTeal"],[1.10,"staffOchre"]]){
    front(m,color,x-.193,value,f-.002,.285,.024);
    front(m,color,x+.142,value,f-.001,.373,.207);
    lettering(m,String(Math.round(value*100)),x+.142,value,f-.003,.0184,"staffEnamel");
  }
  lettering(m,"CM",x+.134,1.421,f-.003,.012,"staffInk");
  for(const dx of [-.320,.320])for(const h of [.205,1.502])stud(m,x+dx,h,f-.002,.018);
  // The triangular index reads against the coloured rule at its very tip.
  box(m,"floatBronze",x-.417,datum,z-.042,.093,.089,.086);
  face(m,"floatPolish",[[x-.458,datum-.040,f-.006],[x-.458,datum+.040,f-.006],[x-.321,datum,f-.006]]);
}

function blownFloat(m,x,y,z,palette){
  const radius=.410,sides=32,bands=14;
  // Slight vertical compression and a quiet three-lobed distortion give the vessel a blown profile.
  const at=(latitude,azimuth,offset=0)=>{
    const c=Math.cos(latitude),s=Math.sin(latitude);
    const r=radius*(1+.009*c*c*Math.sin(3*azimuth+.53)+.007*c*s*Math.cos(2*azimuth))+offset;
    return [x+r*c*Math.cos(azimuth),y+(radius*.90+offset)*s,z+r*c*Math.sin(azimuth)];
  };
  for(let j=0;j<bands;j++){
    const lo=-Math.PI/2+j*Math.PI/bands,hi=lo+Math.PI/bands;
    for(let i=0;i<sides;i++){
      const a=tau*i/sides,b=tau*(i+1)/sides;
      const mat=j<7||((i+3)%sides<4&&j<11)?"Shadow":(i>=16&&i<=23&&j>=8&&j<13)?"Light":"Base";
      const pts=j===0?[[x,y-radius*.90,z],at(hi,a),at(hi,b)]:
        j===bands-1?[at(lo,a),[x,y+radius*.90,z],at(lo,b)]:[at(lo,a),at(hi,a),at(hi,b),at(lo,b)];
      face(m,palette+mat,pts);
    }
  }
  // Reflections follow the curved surface. The long highlight breaks at the side of the bubble.
  function reflection(a,b,lo,hi,material){
    const n=5;
    for(let i=0;i<n;i++){
      const t=i/n,u=(i+1)/n;
      const edge=(v,side)=>at(lo+(hi-lo)*v,a+(b-a)*v+side*(.019+.060*Math.sin(Math.PI*v)),.0031);
      face(m,material,[edge(t,-1),edge(u,-1),edge(u,1),edge(t,1)]);
    }
  }
  reflection(4.16,4.35,.23,.99,palette+"Flash");
  reflection(4.40,4.49,.49,.87,palette+"Flash");
  reflection(5.38,5.14,.16,.42,palette+"Light");

  // An actual bronze equator clasps the globe. Its two rolled edges straddle the surveyed level equally.
  for(let k=0;k<sides;k++){
    const a=k*tau/sides,b=(k+1)*tau/sides;
    const band=(az,h)=>{const p=at(0,az,.007);return [p[0],y+h,p[2]]};
    for(const [bottom,upper,mat] of [[-.0145,.007,"floatBronze"],[.007,.0145,"floatPolish"]]){
      face(m,mat,[band(a,bottom),band(a,upper),band(b,upper),band(b,bottom)]);
    }
  }

  // Waxed cord follows two alternating diamond rows, with a narrow lit face beside its shadow.
  function cord(lo,hi,a,b){
    const pieces=5;
    for(let i=0;i<pieces;i++){
      const edge=(t,side)=>at(lo+(hi-lo)*t,a+(b-a)*t+side*.026,.0105);
      const left=i/pieces,right=(i+1)/pieces;
      face(m,"hempShade",[edge(left,-1),edge(right,-1),edge(right,0),edge(left,0)]);
      face(m,"hempFibre",[edge(left,0),edge(right,0),edge(right,1),edge(left,1)]);
    }
  }
  const n=8,gap=tau/n;
  for(let k=0;k<n;k++){
    const a=k*gap;
    for(const dir of [-1,1]){
      cord(.030,.545,a,a+dir*gap/2);
      cord(.545,1.010,a+dir*gap/2,a);
    }
    cord(1.010,1.365,a,a);
  }

  // A short folded neck and sealed pontil sit within a tarred neck binding.
  function neck(r0,r1,h0,h1,material){
    const n=12;
    const p=(i,r,h)=>[x+r*Math.cos(i*tau/n),y+h,z+r*Math.sin(i*tau/n)];
    for(let i=0;i<n;i++)face(m,material,[p(i,r0,h0),p(i,r1,h1),p(i+1,r1,h1),p(i+1,r0,h0)]);
    return Array.from({length:n},(_,i)=>p(-i,r1,h1));
  }
  neck(.099,.068,.352,.369,"hempShade");
  neck(.070,.063,.369,.382,"hempFibre");
  neck(.054,.050,.375,.412,palette+"Base");
  const seal=neck(.050,.038,.412,.420,palette+"Light");
  face(m,palette+"Flash",seal);
}

function chamber(m,{x,level,palette}){
  const z=zCenter,frontZ=z-1.063;
  box(m,"basinTar",x,.095,z,4.17,.19,2.27);
  for(const side of [-1,1]){
    box(m,"basinLight",x+2.031*side,.630,z,.126,1.10,2.235);
    box(m,"basinCap",x+2.016*side,1.198,z,.163,.045,2.285);
  }
  box(m,"basinIron",x,.638,z+1.054,4.035,1.096,.142);
  box(m,"basinCap",x,1.195,z+1.052,4.088,.051,.165);
  box(m,"basinTar",x,.254,frontZ,4.11,.173,.109);
  box(m,"basinLight",x,.327,frontZ-.010,4.112,.038,.123);
  const backingTop=level-.006;
  box(m,"chamberBelow",x,(backingTop+.31)/2,z-.004,3.943,backingTop-.31,2.047);
  top(m,"chamberSurface",x,level,z-.010,3.97,2.047);
  const glassZ=z-1.034;
  front(m,"chamberPane",x,(level+.338)/2,glassZ,3.955,level-.338);
  front(m,"chamberShade",x,level-.037,glassZ-.001,3.952,.041);
  front(m,"chamberRim",x,level-.009,glassZ-.002,3.952,.018);
  // Narrow cast-iron mullions divide a continuous sight window.
  for(const dx of [-1.97,-.99,.04,1.94]){
    box(m,"basinIron",x+dx,.749,frontZ,.056,.836,.070);
    box(m,"basinBolt",x+dx,1.168,frontZ,.078,.020,.083);
    stud(m,x+dx,.422,frontZ-.037,.015);
  }
  for(const dx of [-1.96,1.96]){
    stud(m,x+dx,.254,frontZ-.056,.028);
  }
  const fx=x-.36,fz=z-.23;
  for(const [r,start,end] of [[.46,.13,5.73],[.58,.54,3.37],[.66,3.61,5.89]]){
    const n=Math.ceil((end-start)*6);
    for(let i=0;i<n;i++){
      const a=start+(end-start)*i/n,b=start+(end-start)*(i+1)/n;
      const p=(t,d)=>[fx+(r+d)*Math.cos(t),level+.003,fz+(r+d)*.84*Math.sin(t)];
      face(m,"chamberRipple",[p(a,-.006),p(b,-.006),p(b,.006),p(a,.006)]);
    }
  }
  blownFloat(m,fx,level,fz,palette);
  referenceStaff(m,x+.77,z-.997,level);
}

export function buildChannelExhibits(){
  const model=mesh("tideglass-channel-exhibits");
  for(const tank of tanks)chamber(model,tank);
  return model;
}

