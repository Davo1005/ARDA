import {box,face,mesh,strut} from "../../depot/geometry.js";

const lime={kind:"limestone",cell:0,metres:1.45,strength:.22,roughness:.88};
const tin={kind:"brushed-metal",cell:3,metres:.77,strength:.34,roughness:.41,specular:.25};
export const smithMaterials={
  smithAsh:{color:"#5a5454",surface:lime},smithSoot:{color:"#494546",surface:lime},
  smithSand:{color:"#e4c9a9",surface:lime},smithLime:{color:"#dfd4b7",surface:lime},
  smithDado:{color:"#8c9783",surface:lime},smithChalk:{color:"#e8dbbd"},
  smithTile:{color:"#a88670",surface:lime},smithTileLight:{color:"#b99a7f",surface:lime},
  smithTileDark:{color:"#927566",surface:lime},smithGrout:{color:"#79665e"},
  smithCopper:{color:"#d17c47",surface:tin},smithRose:{color:"#b5653f",surface:tin},
  smithFlare:{color:"#edaf72",surface:tin},smithOxide:{color:"#794831",surface:tin},
  smithVerde:{color:"#5c8276",surface:tin},smithGlass:{color:"#9cb6a7"},
  smithLamp:{color:"#ffdf93"},smithSteel:{color:"#423e3c"}
};

// Facade coordinates are expressed in metres along the wall, up and towards the street.
function elevation(model,x,z,nx,nz){
  const at=(u,y,v=0)=>[x-nz*u+nx*v,y,z+nx*u+nz*v];
  const panel=(mat,u,y,v,w,h,d)=>box(model,mat,...at(u,y,v),nx?d:w,h,nx?w:d);
  return {at,panel};
}

function wall(model,b,nx,nz,openWindow=false){
  const {panel}=elevation(model,b.x,b.z,nx,nz),length=nx?b.d:b.w;
  function section(l,r,lo,hi){
    const u=(l+r)/2,w=r-l;
    panel("coalTuff",u,(hi+lo)/2,0,w,hi-lo,.3);
    panel("smithLime",u,(hi+lo)/2,-.153,w,hi-lo,.013);
    const dado=Math.min(1.0,hi);
    if(lo<dado)panel("smithDado",u,(lo+dado)/2,-.162,w,dado-lo,.009);
    if(lo<1&&hi>1)panel("walnut",u,1.0,-.167,w,.042,.018);
    if(lo<.1)panel("basaltFoot",u,.15,.155,w,.30,.042);
    for(let row=0;row<8;row++){
      const base=.32+row*.42,top=base+.397;
      if(base<lo||top>hi)continue;
      const start=l-(row%2?.37:0);
      for(let stone=0;start+stone*.88<r;stone++){
        const left=Math.max(l,start+stone*.88)+.009,right=Math.min(r,start+(stone+1)*.88)-.009;
        if(right-left<.06)continue;
        const color=["coalTuff","smithAsh","carvedCharcoal","coalTuff","smithSoot"][(stone*3+row*7)%5];
        panel(color,(right+left)/2,(top+base)/2,.153,right-left,top-base,.025);
      }
    }
  }
  if(openWindow){
    const l=-.92,r=.92,sill=1.30,head=2.79;
    section(-length/2,l,0,3.55);section(r,length/2,0,3.55);
    section(l,r,0,sill);section(l,r,head,3.55);
    for(const side of [l,r])panel("carvedCharcoal",side,(head+sill)/2,.15,.13,head-sill+.11,.16);
    for(const y of [sill,head])panel("tuffTrim",0,y,.15,2.11,.106,.25);
    for(const side of [l,-.32,.32,r])panel("smithVerde",side,(head+sill)/2,0,.055,head-sill,.094);
    panel("smithVerde",0,2.49,0,r-l,.053,.094);
    for(const y of [2.84,2.94])panel("carvedRose",0,y,.146,2.23,.065,.18);
    panel("walnutLight",0,sill,-.12,2.00,.068,.21);
  }else section(-length/2,length/2,0,3.55);
  // A single exterior stringcourse carries around the little smithy.
  panel("carvedCharcoal",0,3.40,.15,length,.095,.095);
  panel("tuffTrim",0,3.475,.15,length,.042,.145);
}

function portal(model,door,nx,nz){
  const {at,panel}=elevation(model,door.x,door.z,nx,nz);
  const radius=door.width/2,spring=2.25,rise=door.height-spring;
  for(const sign of [-1,1]){
    panel("smithOxide",sign*(radius+.016),spring/2,0,.048,spring,.305);
    panel("carvedRose",sign*(radius+.106),spring/2,.123,.18,spring,.142);
    for(let i=0;i<5;i++)panel(i%2?"pinkEdge":"smithSand",sign*(radius+.106),.34+i*.435,.209,.16,.035,.031);
    panel("smithSand",sign*(radius+.10),spring,.142,.30,.105,.27);
  }
  const pt=(a,outer,depth)=>at((radius+(outer?.19:0))*Math.cos(a),
    spring+(rise+(outer?.18:0))*Math.sin(a),depth);
  const cap=(a,v)=>at(radius*Math.cos(a),3.55,v);
  for(let i=0;i<15;i++){
    const a=i*Math.PI/15,b=(i+1)*Math.PI/15;
    face(model,"coalTuff",[pt(a,false,.15),pt(b,false,.15),cap(b,.15),cap(a,.15)]);
    face(model,"smithLime",[cap(a,-.155),cap(b,-.155),pt(b,false,-.155),pt(a,false,-.155)]);
    face(model,"smithSand",[pt(a,false,-.155),pt(b,false,-.155),pt(b,false,.172),pt(a,false,.172)]);
    const start=a+.005,end=b-.005;
    face(model,i===7?"tuffTrim":i%2?"pinkEdge":"carvedRose",[pt(start,false,.223),pt(start,true,.223),pt(end,true,.223),pt(end,false,.223)]);
    face(model,"carvedCharcoal",[pt(start,true,.223),pt(start,true,.15),pt(end,true,.15),pt(end,true,.223)]);
  }
  panel("smithSand",0,3.085,.15,door.width+.2,.13,.235);
  panel("basaltFoot",0,.009,0,door.width,.023,.50);
  for(const v of [-.202,.202])panel("smithCopper",0,.023,v,door.width,.005,.045);
}

// A deep hammered bowl and tang make a recognizable silhouette from the street.
// Both faces get a spun profile, so the sign also works when approaching along the lane.
function panSign(model,gx,gz,nx,nz,baseY,wallBase){
  const at=(u,y,v)=>[gx-nz*u+nx*v,y,gz+nx*u+nz*v];
  const point=(radius,a,depth,side)=>at(radius*Math.cos(a),baseY+radius*Math.sin(a),side*depth);
  const profile=[[.015,.099],[.125,.108],[.245,.099],[.309,.079],[.337,.050],[.357,.042],[.358,.063],[.374,.063]];
  const copper=["smithRose","smithCopper","smithCopper","smithFlare","smithRose","smithCopper","smithFlare"];
  for(const side of [-1,1]){
    for(let ring=0;ring<profile.length-1;ring++){
      for(let i=0;i<28;i++){
        const a=i*Math.PI/14,b=(i+1)*Math.PI/14;
        const [r,v]=profile[ring],[rr,vv]=profile[ring+1];
        const vertices=[point(r,a,v,side),point(rr,a,vv,side),point(rr,b,vv,side),point(r,b,v,side)];
        face(model,copper[ring],side>0?vertices:vertices.reverse());
      }
    }
  }
  for(let i=0;i<28;i++){
    const a=i*Math.PI/14,b=(i+1)*Math.PI/14;
    face(model,"smithOxide",[point(.374,a,.063,-1),point(.374,b,.063,-1),point(.374,b,.063,1),point(.374,a,.063,1)]);
  }
  for(const [radius,depth,n] of [[.075,.111,8],[.16,.11,12],[.225,.107,17]]){
    for(let i=0;i<n;i++){
      const a=(i+.4)*Math.PI*2/n,u=radius*Math.cos(a),v=baseY+radius*Math.sin(a);
      const mark=[at(u-.015,v,depth),at(u-.002,v+.010,depth),at(u+.015,v+.004,depth),at(u+.003,v-.008,depth)];
      face(model,i%4===1?"smithFlare":"smithRose",mark);
    }
  }
  strut(model,"smithOxide",at(.17,baseY+.292,0),at(.375,baseY+.686,0),.102,.072);
  strut(model,"smithCopper",at(.167,baseY+.312,.04),at(.32,baseY+.602,.04),.064,.035);
  const eye=(a,r)=>at(.375+r*Math.cos(a),baseY+.685+r*Math.sin(a),0);
  for(let i=0;i<12;i++)strut(model,"smithFlare",eye(i*Math.PI/6,.063),eye((i+1)*Math.PI/6,.063),.030);
  const hanger=at(.375,baseY+.89,0);
  strut(model,"wrought",at(.375,baseY+.718,0),hanger,.027);
  strut(model,"wrought",wallBase,hanger,.064);
  strut(model,"ironGlow",[wallBase[0],wallBase[1]-.43,wallBase[2]],hanger,.045);
}

function shopFloor(model){
  const l=-8.5,r=-4.7,n=-18.15,f=-11.95;
  box(model,"smithGrout",(l+r)/2,.002,(n+f)/2,r-l,.028,f-n);
  const cell=.53;
  for(let row=0;n+row*cell<f;row++){
    const z=n+row*cell,first=l-(row%2*.45*cell);
    for(let col=0;first+col*.79<r;col++){
      const a=Math.max(l,first+col*.79)+.008,b=Math.min(r,first+(col+1)*.79)-.008;
      if(a>=b)continue;
      const cold=["smithTile","smithTileDark","smithTileLight","smithTile"][(row*3+col*7+Math.floor(row/3))%4];
      const t=Math.min(f,z+cell)-.008;
      face(model,cold,[[a,.018,z+.008],[a,.018,t],[b,.018,t],[b,.018,z+.008]]);
    }
  }
  for(const distance of [.27,.36]){
    for(const x of [l+distance,r-distance])box(model,"smithGrout",x,.021,(n+f)/2,.035,.006,f-n-2*distance);
    for(const z of [n+distance,f-distance])box(model,"smithGrout",(l+r)/2,.021,z,r-l-2*distance,.006,.033);
  }
}

function roofAndCeiling(model){
  const x=-6.6,z=-15.05,eave=4.71,peak=5.53,l=-8.90,r=-4.30,front=-11.51,back=-18.58;
  box(model,"smithLime",x,3.612,z,4.10,.125,6.50);
  for(const dz of [-2.61,-1.31,0,1.31,2.61])box(model,"walnut",x,3.52,z+dz,3.85,.074,.102);
  box(model,"coalTuff",x,4.0875,z,4.10,1.075,6.50);
  for(const [y,thick,out,mat] of [[3.59,.11,.1,"smithSand"],[4.37,.095,.07,"carvedCharcoal"],[4.55,.14,.16,"carvedRose"],[4.66,.14,.29,"smithSand"]]){
    box(model,mat,x,y,z,4.10+out,thick,6.50+out);
  }
  const roofPoint=(across,along)=>[across,eave+(peak-eave)*(1-Math.abs(across-x)/(r-x)),along];
  face(model,"smithVerde",[[l,eave,front],[x,peak,front],[x,peak,back],[l,eave,back]]);
  face(model,"roofTin",[[r,eave,back],[x,peak,back],[x,peak,front],[r,eave,front]]);
  for(const zend of [back+.07,front-.07]){
    const trim=elevation(model,x,zend,0,zend>z?1:-1);
    face(model,"smithSand",[roofPoint(l,zend),roofPoint(x,zend),roofPoint(r,zend)]);
    for(const side of [-1,1])strut(model,"roofRim",trim.at(0,peak,.052),trim.at(side*2.31,eave,.052),.10);
    const oval=a=>trim.at(.22*Math.cos(a),4.96+.15*Math.sin(a),.065);
    for(let i=0;i<16;i++)face(model,"smithVerde",[trim.at(0,4.96,.069),oval(i*Math.PI/8),oval((i+1)*Math.PI/8)]);
    for(const y of [4.90,4.97,5.04])trim.panel("smithSand",0,y,.087,.30,.022,.023);
  }
  for(let end=back+.46;end<front;end+=.62){
    for(const edge of [l,r])strut(model,"roofRim",roofPoint(edge,end),roofPoint(x,end),.032);
  }
  strut(model,"smithVerde",roofPoint(x,back-.05),roofPoint(x,front+.05),.085);
  const frontFace=elevation(model,x,-11.80,0,1);
  for(const u of [-1.23,0,1.23]){
    frontFace.panel("carvedCharcoal",u,4.02,.014,.89,.64,.11);
    frontFace.panel("smithGlass",u,4.02,.081,.68,.44,.045);
    for(const dx of [-.17,.17])frontFace.panel("smithVerde",u+dx,4.02,.117,.034,.45,.034);
    frontFace.panel("smithSand",u,3.73,.093,.94,.081,.22);
    frontFace.panel("smithSand",u,4.32,.093,.94,.073,.18);
  }
  // A small seam-capped flue rises from the rear roof slope.
  box(model,"carvedCharcoal",-7.54,5.29,-17.19,.55,1.19,.53);
  box(model,"smithSand",-7.54,5.88,-17.19,.62,.12,.6);
  box(model,"smithOxide",-7.54,6.00,-17.19,.43,.18,.41);
  box(model,"smithVerde",-7.54,6.12,-17.19,.64,.066,.61);
}

function tradeLights(model){
  const {at,panel}=elevation(model,-8.11,-11.95,0,1);
  panel("wrought",0,1.87,.19,.13,.39,.08);
  strut(model,"wrought",at(0,2.06,.20),at(0,2.21,.48),.047);
  panel("smithVerde",0,2.15,.465,.30,.075,.28);
  panel("smithLamp",0,2.00,.465,.19,.265,.18);
  panel("smithOxide",0,1.86,.465,.22,.055,.22);
  for(const dx of [-.097,.097])for(const dv of [-.09,.09])strut(model,"wrought",at(dx,1.88,.465+dv),at(dx,2.12,.465+dv),.018);
}

export function makeCoppersmithShop(plan){
  const model=mesh("gyumri-coppersmith-shop");
  const exterior=[["street-w",0,1],["street-e",0,1],["west",-1,0],["rear",0,-1],["lane-n",1,0,true],["lane-s",1,0]];
  for(const [id,nx,nz,window] of exterior)wall(model,plan.blocks.find(b=>b.id==="copper-"+id),nx,nz,window);
  portal(model,plan.doors.find(d=>d.id==="copper-street-door"),0,1);
  portal(model,plan.doors.find(d=>d.id==="copper-lane-door"),1,0);
  panSign(model,-5.03,-11.26,.64,.768,2.14,[-4.94,3.04,-11.76]);
  panSign(model,-4.02,-17.68,.617,-.787,2.05,[-4.5,2.94,-17.48]);
  shopFloor(model);roofAndCeiling(model);tradeLights(model);
  return model;
}

