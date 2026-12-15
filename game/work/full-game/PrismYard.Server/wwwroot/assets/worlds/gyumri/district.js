import {box,face,mesh,strut} from "../../depot/geometry.js";
import {carriageArch,tuffHouse} from "./tuff-street.js";

function stone(color,cell=0,metres=1.6,strength=.78) {
  return {color,surface:{kind:"limestone",cell,metres,strength,roughness:.91,specular:.055}};
}
function wood(color) {return {color,surface:{kind:"limestone",cell:2,metres:1.14,strength:.50,roughness:.77}};}
function tin(color) {return {color,surface:{kind:"brushed-metal",cell:3,metres:1.87,strength:.50,roughness:.63}};}

export const districtMaterials={
  coalTuff:stone("#4f5357"),wineTuff:stone("#774c52"),roseTuff:stone("#ae776c"),pinkEdge:stone("#c79180"),
  carvedRose:stone("#b57466"),tuffTrim:stone("#dfbda0"),carvedCharcoal:stone("#68646b"),basaltFoot:stone("#4d4950"),
  stoneBand:stone("#a39088"),archMortar:stone("#978278"),underArch:stone("#aa9482"),
  cobbles:stone("#a6998b",1,1.7,1.10),yardSetts:stone("#b8a091",1,1.39,.98),roadSetts:stone("#8f8582",1,1.55,1.1),
  curb:stone("#a49d95",0,1.02,.65),drySoil:stone("#725347",1,1.1,.34),
  walnut:wood("#775442"),walnutLight:wood("#a77a55"),bluePaint:wood("#467984"),ochreWood:wood("#a77a44"),windowPaint:wood("#87a3a1"),
  roofTin:tin("#6c8386"),roofSlate:tin("#63767d"),roofDark:tin("#52636d"),roofRim:tin("#92a4a0"),
  wrought:{color:"#363b42"},ironGlow:{color:"#686967"},brass:{color:"#c89b58"},recess:{color:"#373b44"},
  oldGlass:{color:"#64848c",surface:{kind:"glass",metres:2.2,strength:.14,roughness:.47,specular:.19}},
  lampPane:{color:"#ffdfa2"},verdigris:tin("#608983"),bark:wood("#725747"),barkSun:wood("#967a60"),
  leafShade:{color:"#48654f"},leafMoss:{color:"#688656"},leafSun:{color:"#96a25e"},leafOlive:{color:"#809359"},
  apricotSkin:{color:"#ed9a49"},apricotBlush:{color:"#ce733e"},redApple:{color:"#b35144"},water:{color:"#699590"},
  ridgeNear:{color:"#9c999c"},ridgeFar:{color:"#b4b2b6"}
};

function paving(model,mat,x0,z0,x1,z1,y) {
  face(model,mat,[[x0,y,z0],[x0,y,z1],[x1,y,z1],[x1,y,z0]]);
}

function round(model,material,x,y,z,radius,height,segments=12) {
  const p=(i,yy)=>[x+radius*Math.cos(i*2*Math.PI/segments),yy,z+radius*Math.sin(i*2*Math.PI/segments)];
  for(let i=0;i<segments;i++){
    face(model,material,[p(i,y),p(i,y+height),p(i+1,y+height),p(i+1,y)]);
    face(model,material,[[x,y+height,z],p(i+1,y+height),p(i,y+height)]);
  }
}

function streets(model) {
  paving(model,"cobbles",-26,-26,26,26,-.032);
  paving(model,"roadSetts",-26,-10.11,26,-6.2,-.018);
  paving(model,"yardSetts",2.53,-6.16,19.75,-4.12,-.017);
  paving(model,"yardSetts",2.5,5.21,18.5,15.2,-.017);
  paving(model,"roadSetts",17.95,2,20.5,26,-.015);
  for(const z of [-10.24,-6.08]) {
    paving(model,"curb",-26,z-.12,26,z+.12,-.007);
    for(let x=-24;x<26;x+=1.5) paving(model,"basaltFoot",x,z-.12,x+.025,z+.12,0);
  }
  // The circular stone courses are built around an old drain in the carriage passage.
  for (const [cx,cz,dia] of [[0,-8,1.17],[11.8,10.13,1.03]]) {
    const p=(r,a,y)=>[cx+r*Math.cos(a),y,cz+r*Math.sin(a)];
    for(let band=0;band<3;band++)for(let i=0;i<16;i++){
      const a=(i+band*.5)*Math.PI/8, inner=.21+band*.22,outer=inner+.205;
      face(model,(band+i)%4 ? "curb":"pinkEdge",[p(inner*dia,a,.004),p(inner*dia,a+.37,.004),p(outer*dia,a+.37,.004),p(outer*dia,a,.004)]);
    }
    round(model,"wrought",cx,.002,cz,.192*dia,.012);
    for(const dx of [-.08,0,.08]) box(model,"ironGlow",cx+dx,.019,cz,.022,.012,.24);
  }
}

function lantern(model,b) {
  const {x,z}=b;
  box(model,"basaltFoot",x,.15,z,.35,.3,.35);
  box(model,"wrought",x,1.38,z,.11,2.52,.11);
  for(const [y,h,w] of [[.36,.12,.24],[2.55,.09,.22],[2.67,.08,.43],[3.13,.07,.55]]) {
    box(model,"wrought",x,y,z,w,h,w);
  }
  box(model,"lampPane",x,2.90,z,.31,.41,.31);
  for(const dx of [-.19,.19]) for(const dz of [-.19,.19]) strut(model,"wrought",[x+dx*.86,2.68,z+dz*.86],[x+dx,3.13,z+dz],.034);
  for(let j=0;j<4;j++) {
    const edges=[[x-.29,3.17,z-.29],[x-.29,3.17,z+.29],[x+.29,3.17,z+.29],[x+.29,3.17,z-.29]];
    face(model,"verdigris",[edges[j],edges[(j+1)%4],[x,3.39,z]]);
  }
}

function fruit(model,x,y,z,r,color="apricotSkin") {
  const ps=[[x-r,y,z],[x,y,z+r],[x+r,y,z],[x,y,z-r]];
  for(let i=0;i<4;i++) {
    face(model,color,[ps[i],ps[(i+1)%4],[x,y+r*.91,z]]);
    face(model,color==="apricotSkin"?"apricotBlush":color,[ps[(i+1)%4],ps[i],[x,y-r*.72,z]]);
  }
}

function streetCart(model,b) {
  const {x,z}=b;
  for(const dx of [-.67,.67]) {
    const xx=x+dx,zz=z+.36,at=(a,r)=>[xx+r*Math.sin(a),.35+r*Math.cos(a),zz];
    for(let j=0;j<12;j++) {
      const a=j*Math.PI/6;
      strut(model,"wrought",at(a,.31),at(a+Math.PI/6,.31),.048);
      if(j%2===0)strut(model,"walnutLight",[xx,.35,zz],at(a,.29),.028);
    }
  }
  box(model,"walnut",x,.66,z,b.w,.12,b.d);
  for(let i=0;i<3;i++){
    const xx=x+(i-1)*.64;
    box(model,"walnutLight",xx,.76,z,.60,.15,.65);
    for(const dx of [-.27,.27])box(model,"walnut",xx+dx,.85,z,.04,.13,.62);
    for(let k=0;k<6;k++) fruit(model,xx+(k%3-1)*.16,.89,z+(Math.floor(k/3)-.5)*.22,.103,i===1?"redApple":"apricotSkin");
  }
}

function fountain(model,b) {
  const {x,z}=b;
  box(model,"carvedCharcoal",x,.12,z,1.28,.24,.85);
  box(model,"pinkEdge",x,.66,z+.16,.85,1.11,.47);
  box(model,"tuffTrim",x,1.29,z+.16,1.03,.15,.59);
  box(model,"basaltFoot",x,.51,z-.23,1.20,.17,.35);
  box(model,"water",x,.60,z-.24,.95,.018,.22);
  strut(model,"brass",[x,.98,z-.12],[x,.95,z-.33],.082);
  strut(model,"water",[x,.94,z-.33],[x,.61,z-.33],.023);
}

function leafCrown(model,x,y,z,rx,ry,rz,seed) {
  const colors=["leafMoss","leafOlive","leafSun","leafShade"];
  const point=(i,layer)=>{
    const ang=i*Math.PI/4+layer*.18;
    const irregular=1+.09*Math.cos(i*2.51+seed+layer);
    const width=layer===1?1.00:.68;
    return [x+Math.cos(ang)*rx*width*irregular,y+ry*(layer-1)*.65+.11*Math.sin(i*2.77+seed),z+Math.sin(ang)*rz*width*irregular];
  };
  for(let i=0;i<8;i++){
    face(model,colors[(i+seed)%3],[[x,y+ry,z],point(i+1,2),point(i,2)]);
    for(let layer=0;layer<2;layer++){
      const shade=layer===0 ? (i%3===0?"leafMoss":"leafShade") : colors[(i+seed)%3];
      face(model,shade,[point(i,layer),point(i,layer+1),point(i+1,layer+1),point(i+1,layer)]);
    }
    face(model,"leafShade",[[x,y-ry,z],point(i,0),point(i+1,0)]);
  }
}

function apricotTree(model,b) {
  const {x,z}=b;
  round(model,"drySoil",x,.012,z,.784,.09,16);
  const p=(i,r,y)=>[x+r*Math.cos(i*Math.PI/8),y,z+r*Math.sin(i*Math.PI/8)];
  for(let i=0;i<16;i++){
    const a=i+.018,c=i+.982;
    const mat=i%4===0?"carvedRose":"pinkEdge";
    face(model,mat,[p(a,.91,.02),p(a,.91,.32),p(c,.91,.32),p(c,.91,.02)]);
    face(model,"tuffTrim",[p(a,.91,.32),p(a,.735,.32),p(c,.735,.32),p(c,.91,.32)]);
  }
  strut(model,"bark",[x,.09,z],[x+.13,1.33,z-.03],.25,.27);
  const boughs=[[-.98,.08,2.56],[1.00,-.21,2.74],[-.22,-1.02,2.74],[.18,1.07,2.86],[-.20,.13,3.53]];
  for(const [i,[dx,dz,h]] of boughs.entries()){
    const joint=[x+dx*.51,1.93,z+dz*.58+.08],tip=[x+dx,h,z+dz];
    strut(model,i%2?"barkSun":"bark",[x+.13,1.32,z-.03],joint,.15);
    strut(model,"bark",joint,tip,.11);
    leafCrown(model,tip[0],h+.32,tip[2],.94,.77,.94,i);
    for(let j=0;j<5;j++) {
      const a=(j*.39+i*.21)*Math.PI;
      fruit(model,tip[0]+.76*Math.cos(a),h+.15+.25*Math.sin(j*2),tip[2]+.78*Math.sin(a),.077);
    }
  }
  for(const [dx,dz] of [[-.29,.48],[.43,-.27],[-.52,-.13]])fruit(model,x+dx,.15,z+dz,.073);
}

function bench(model,b) {
  const {x,z}=b;
  for(const dz of [-.69,.69]) {
    box(model,"wrought",x,.25,z+dz,.44,.50,.10);
    strut(model,"wrought",[x-.14,.42,z+dz],[x-.26,.97,z+dz],.074);
  }
  for(const dx of [-.16,.02,.2]) box(model,"walnutLight",x+dx,.49,z,.14,.09,1.98);
  box(model,"walnutLight",x-.225,.78,z,.08,.14,1.96);
  box(model,"walnutLight",x-.25,.94,z,.08,.14,1.96);
}

function belfry(model,b) {
  const {x,z}=b,y=b.h+1.03;
  round(model,"carvedRose",x,y,z,1.27,.39,8);
  for(let i=0;i<8;i++) {
    const dx=Math.cos(i*Math.PI/4)*.99,dz=Math.sin(i*Math.PI/4)*.99;
    box(model,"tuffTrim",x+dx,y+1.00,z+dz,.23,1.35,.23);
  }
  round(model,"carvedCharcoal",x,y+1.66,z,1.26,.22,8);
  for(let i=0;i<8;i++) {
    const p=a=>[x+1.37*Math.cos(a),y+1.90,z+1.37*Math.sin(a)];
    face(model,i%2?"verdigris":"roofTin",[p(i*Math.PI/4),[x,11.46,z],p((i+1)*Math.PI/4)]);
  }
  box(model,"wrought",x,11.63,z,.060,.54,.060);
}

export function buildDistrict(plan) {
  const ground=mesh("gyumri-cobbled-streets"),houses=mesh("gyumri-tuff-rowhouses"),yard=mesh("gyumri-apricot-courtyard");
  streets(ground);
  for(const b of plan.blocks){
    if(b.kind==="house") tuffHouse(houses,b);
    if(b.id==="bell-house") belfry(houses,b);
    if(b.id.startsWith("lamp-")||b.id==="lane-light")lantern(yard,b);
    if(b.id==="street-carts")streetCart(yard,b);
    if(b.id==="public-fountain")fountain(yard,b);
    if(b.id==="apricot-tree")apricotTree(yard,b);
    if(b.id==="garden-bench")bench(yard,b);
  }
  carriageArch(houses,plan);
  return [ground,houses,yard];
}
