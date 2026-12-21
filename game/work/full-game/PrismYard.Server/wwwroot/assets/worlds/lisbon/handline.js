import {box,mesh,strut} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

export const linePaint={
  hlSling:{color:"#28ad9c"},hlKnot:{color:"#91e3bf"},hlWhip:{color:"#ffd376"},
  hlParcel:{color:"#f1d29a"},hlEdge:{color:"#204656"},hlFold:{color:"#aa7042"},
  hlLock:{color:"#f35736"},hlCut:{color:"#f5e6c0"}
};

// A flat-strand braid has two visible edges and a raised centre. Bevel the
// bends of the cord in panel space so it sits against the cloth and stone.
function braid(p,points,w,d,mat="hlSling"){
  const edges=points.map(([x,y],i)=>{
    const a=points[Math.max(0,i-1)],b=points[Math.min(points.length-1,i+1)];
    const n=w*.5/Math.hypot(b[0]-a[0],b[1]-a[1]),dx=(a[1]-b[1])*n,dy=(b[0]-a[0])*n;
    return [[x-dx,y-dy,d],[x,y,d+.0005],[x+dx,y+dy,d]];
  });
  for(let i=1;i<edges.length;i++)for(let j=0;j<2;j++){
    const a=edges[i-1],b=edges[i];
    p.patch(j===1?mat:"hlEdge",[a[j],b[j],b[j+1],a[j+1]]);
  }
}

// Two interlocking bights, with the second coming back over the first.
function knot(p,x,y,s,d){
  const trace=(points,w,z,mat)=>braid(p,points.map(([u,v])=>[x+s*u,y+s*v]),s*w,d+z,mat);
  trace([[-.77,.05],[-.48,.34],[-.16,.34],[.26,-.23],[.48,-.27],[.76,-.05]],.25,0,"hlSling");
  trace([[-.75,-.08],[-.47,-.31],[-.22,-.27],[.17,.24],[.46,.29],[.76,.05]],.24,.0009,"hlKnot");
  trace([[-.15,.27],[.11,-.09],[.25,-.21]],.2,.0017,"hlSling");
}

export function bindChest(p){
  // These are the actual depths of the lowest and middle dressing rolls.
  // The full-size brass badge and black packing straps pass in front.
  braid(p,[[.095,1.36],[.135,1.277],[.215,1.224],[.444,1.208],
    [.989,1.208],[1.113,1.243],[1.178,1.334]],.041,.4165);
  braid(p,[[1.179,1.438],[1.153,1.496],[1.107,1.530],[1.087,1.552],
    [1.093,1.602]],.044,.4448);
  braid(p,[[.99,1.583],[1.059,1.536],[1.122,1.52],[1.192,1.482],[1.2,1.448]],
    .031,.4456);
  knot(p,1.103,1.534,.112,.447);
  for(const y of [1.454,1.470])p.brace("hlWhip",1.185,y,1.210,y-.003,.011,.449);
}

export function stopLine(p){
  const y=.792,d=.4679;
  p.patch("hlEdge",[[-.49,y-.054,d],[.327,y-.054,d],[.357,y-.025,d],
    [.357,y+.054,d],[-.465,y+.054,d],[-.49,y+.025,d]]);
  braid(p,[[-.645,y+.014],[-.469,y+.012],[-.317,y-.006],[-.108,y],
    [.055,y],[.205,y+.005],[.381,y-.003]],.031,d+.001);
  for(const s of [-1,1]){
    const z=d+.0022,pt=(u,v)=>[u,y+s*v,z];
    p.patch("hlLock",[pt(-.245,.024),pt(-.195,.051),pt(.14,.052),pt(.21,.032),
      pt(.135,.013),pt(-.129,.014)]);
    for(const x of [-.102,-.023,.056])p.patch("flAluminium",[
      [x,y+s*.026,z+.001],[x+.038,y+s*.026,z+.001],[x+.019,y+s*.006,z+.001]]);
    p.disk("flRubber",-.166,y+s*.031,z+.001,.013,8);
  }
  for(const u of [.32,.342])p.rect("hlWhip",u,y+.001,d+.003,.01,.034);
  for(const v of [-.024,0,.025])p.brace("hlCut",.372,y+.001,.435,y+v,.007,d+.0035);
}

export function hangingParcel(){
  const m=mesh("handline-lintel");
  // Inset on the solid lintel across the east arch. The existing cornice
  // projects farther; the market gateway and its floor stay entirely clear.
  const p=panel(m,([u,y,d])=>[6.211+d,5.14+y,-12.46-u],1);
  p.patch("hlEdge",[[-.53,-.251,.002],[.43,-.251,.002],[.55,-.173,.002],
    [.55,.085,.002],[-.44,.134,.002],[-.53,.069,.002]]);
  p.patch("hlParcel",[[-.49,-.218,.004],[.36,-.218,.004],[.36,.071,.004],[-.49,.065,.004]]);
  p.patch("hlFold",[[.36,-.218,.004],[.514,-.151,.004],[.514,.064,.004],[.36,.071,.004]]);
  p.patch("hoistBone",[[-.49,.065,.006],[-.382,.104,.006],[.512,.073,.006],[.36,.044,.006]]);
  for(const sign of [-1,1]){
    const x=.321*sign;
    braid(p,[[x,-.175],[x*1.19,-.223],[x*1.39,-.183],[x*1.38,.087],
      [x*.54,.207],[x*.16,.351]],.049,.008);
  }
  braid(p,[[-.427,-.152],[-.325,-.235],[.325,-.235],[.427,-.152]],.046,.009);
  for(const x of [-.108,.108])p.rect("hlFold",x,-.085,.007,.018,.255);
  p.rect("hoistRed",0,-.078,.009,.047,.171);
  p.rect("hoistRed",0,-.078,.010,.162,.05);
  p.disk("flIron",0,.356,.003,.063,10);p.disk("hoistBrass",0,.356,.005,.035,8);
  knot(p,0,.271,.165,.011);
  for(const u of [.117,.139])p.brace("hlWhip",u,.207,u+.017,.228,.012,.014);
  return m;
}


// A hand-operated davit projects from the clinic's large axle. The lift car
// and lintel stay fixed. Only this inspection has a working line.
const stops={low:0,half:1,top:2,delivered:2};
const lineZ=-12.762,axleY=8.353,guideX=9.32,radius=.45;
const loadX=guideX+radius,travel=1.54;
const navy="hlEdge",mint="hlKnot",cord="hlSling",brass="hoistBrass",ink="flRubber";

export function clinicLoad(leg,now,still){
  const stage=leg?.destination?.haul;
  const target=stops[stage];
  if(target==null)return null;
  const t=still ? 1 : Math.max(0,Math.min(1,(now-leg.started)/640));
  const start=leg.clinicFrom??target;
  // A reversal can start between landings. Always finish at the exact stop.
  const level=t===1 ? target : start+(target-start)*t*t*(3-2*t);
  return {stage,level};
}

// Dynamic polygons take RGB triples, while the static relief uses named materials.
const enamel={
  hlEdge:[25,64,76],hlKnot:[149,235,199],hlSling:[24,150,132],
  hoistBrass:[222,144,43],flRubber:[28,31,38],hlLock:[241,69,44],
  hlWhip:[252,206,85],hoistBone:[255,243,200],hlFold:[164,97,50],
  hlParcel:[243,189,112],hoistRed:[204,46,31]
};
function surfaces(m){
  return m.faces.map(f=>({color:enamel[f.material],points:f.indices.map(i=>m.vertices[i])}));
}

function davit(){
  const m=mesh("clinic-davit");
  const beam=(mat,a,b,w)=>strut(m,mat,a,b,w);
  // Wall plate and triangular support sit outside the original stonework.
  box(m,navy,6.277,5.588,lineZ,.134,.176,.48);
  for(const side of [-1,1]){
    const z=lineZ+side*.166;
    beam(navy,[6.28,5.61,z],[8.87,axleY,z],.106);
    beam(brass,[6.34,5.666,z],[6.62,5.962,z],.137);
    box(m,navy,7.642,axleY,z,3.48,.164,.092);
    box(m,brass,8.228,axleY,z,.185,.211,.12);
  }
  // The fixed rope enters tangentially over the small sheave.
  beam(ink,[6.025,8.804,lineZ],[guideX,axleY+radius,lineZ],.086);
  beam(mint,[6.025,8.808,lineZ-.035],[guideX,axleY+radius,lineZ-.035],.052);
  return surfaces(m);
}

function sheave(m,level){
  const p=panel(m,([x,y,d])=>[guideX+x,axleY+y,lineZ-d],-1);
  const at=(a,r,z)=>[r*Math.cos(a),r*Math.sin(a),z];
  p.band(ink,0,0,radius+.045,radius+.045,-.13,.13,16);
  for(const side of [-1,1]){
    const face=panel(m,([x,y,d])=>[guideX+x,axleY+y,lineZ+side*d],side);
    face.disk(navy,0,0,.135,.49,16);
    face.disk(brass,0,0,.144,.42,16);
    face.disk(ink,0,0,.15,.349,16);
    for(let k=0;k<4;k++){
      const a=level*travel/radius+k*Math.PI/2;
      face.patch(k===0?"hlLock":"hlWhip",[at(a-.34,.084,.161),at(a-.133,.37,.161),
        at(a+.133,.37,.161),at(a+.34,.084,.161)]);
    }
    face.disk(navy,0,0,.169,.139,8);
    face.disk("hoistBone",0,0,.175,.065,8);
  }
}

// The same linen, teal webbing and red seal appear on the aid chest below.
// Render the parcel in metres so free look and photographs preserve parallax.
function dressingCase(m,y){
  const x=loadX,z=lineZ;
  box(m,"hlFold",x,y,z,1.644,.842,1.048);
  box(m,"hlParcel",x,y+.02,z,1.66,.748,1.072);
  box(m,"hoistBone",x,y+.371,z,1.688,.098,1.098);
  box(m,navy,x,y-.418,z,1.728,.115,1.128);
  for(const s of [-1,1]){
    const u=x+s*.638;
    box(m,cord,u,y,z,.142,.91,1.13);
    for(const side of [-1,1]){
      const edge=z+side*.567;
      box(m,brass,u,y+.185,edge,.186,.152,.025);
      box(m,navy,u,y+.18,edge+side*.017,.111,.075,.016);
      // Four legs hold the case level under one common lifting eye.
      strut(m,cord,[u,y+.41,z+side*.486],[x,y+1.112,z],.069);
    }
    const tag=panel(m,([a,b,d])=>[x+a,y+b,z+s*d],s);
    tag.rect(navy,0,0,.55,.777,.654);
    tag.rect("hoistBone",0,0,.565,.708,.59);
    tag.rect("hoistRed",0,0,.572,.164,.471);
    tag.rect("hoistRed",0,0,.582,.483,.153);
    const end=panel(m,([a,b,d])=>[x+s*d,y+b,z-s*a],s);
    end.rect(navy,0,0,.846,.776,.57);
    for(let j=0;j<3;j++){
      const h=.125+.106*j;
      end.rect("hlWhip",-s*(j-1)*.206,h/2-.21,.858,.171,h);
    }
    end.brace("hoistBone",s*.32,-.025,-s*.314,.254,.042,.862);
  }
}

const loads=new WeakMap();
let support;

export function clinicFaces(context){
  const {level,stage}=context.player.clinicLoad;
  const empty=stage==="delivered";
  const cached=loads.get(context.canvas);
  if(cached?.level===level && cached.empty===empty)return cached.faces;
  const m=mesh("clinic-sling"),y=3.132+level*travel;
  sheave(m,level);
  const eye=y+1.112;
  // Two brass servings mark the end of the running line, just above the eye.
  strut(m,navy,[loadX,axleY,lineZ],[loadX,eye,lineZ],.092);
  strut(m,mint,[loadX,axleY,lineZ-.04],[loadX,eye,lineZ-.04],.058);
  for(const offset of [.19,.305])box(m,"hlWhip",loadX,eye+offset,lineZ,.135,.065,.135);
  const hook=panel(m,([u,v,d])=>[loadX+u,eye+v,lineZ-d],-1);
  hook.disk(ink,0,0,.061,.163,12);
  hook.disk(brass,0,0,.07,.122,12);
  hook.disk(empty?mint:navy,0,0,.082,.058,8);
  if(!empty)dressingCase(m,y);
  support??=davit();
  const faces=support.concat(surfaces(m));
  if(context.canvas)loads.set(context.canvas,{level,empty,faces});
  return faces;
}
