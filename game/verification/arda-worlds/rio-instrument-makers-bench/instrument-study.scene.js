// Isolated study. Serve at the Rio scene URL. The query loads the original city.
import {worldScene as rio} from "/assets/worlds/rio-de-janeiro/scene.js?luthier-base";
export {ambientUrl} from "/assets/worlds/rio-de-janeiro/scene.js?luthier-base";
import {box, face, mesh, instance, strut} from "/assets/depot/geometry.js";
import study from "./route-study.json" with {type:"json"};

const colors={
  frame:"#79503a",endgrain:"#c89464",worktop:"#ae7f51",lip:"#d6ab72",clamp:"#52565a",
  backing:"#305354",felt:"#36585d",guide:"#b7c4ac",cork:"#b28766",oak:"#b47d50",
  side:"#81472f",sideDark:"#693b2d",lining:"#e4c398",back:"#cc965d",glue:"#a87442",
  brace:"#f6d7a3",braceShade:"#cd9a63",binding:"#eed4a6",bindingDark:"#403332",top:"#dcad69",
  warmTop:"#eabc78",hole:"#45372d",rosette:"#5b3828",tile:"#146459",neck:"#94582e",
  fingerboard:"#382e2b",fret:"#ab9474",pearl:"#e7ddbf",steel:"#ded8be",wireShade:"#504032",brass:"#d6a352"
};
const materials=Object.fromEntries(Object.entries(colors).map(([key,color])=>["oficina-"+key,{color}]));
const ink=name=>"oficina-"+name;

// Half-width in metres, measured from the tail block toward the neck. Each cubic segment
// has its own tangent so the wide lower bout, waist and shoulder are distinct in silhouette.
const curves=[
 [[0,0],[.045,0],[.109,.013],[.121,.071]],
 [[.121,.071],[.131,.119],[.092,.154],[.077,.174]],
 [[.077,.174],[.066,.193],[.079,.205],[.088,.226]],
 [[.088,.226],[.106,.266],[.064,.302],[0,.304]]
];
function outline(){
  const right=[];
  for(const segment of curves)for(let i=0;i<10;i++){
    const t=i/10,s=1-t;
    right.push([0,1].map(k=>s*s*s*segment[0][k]+3*s*s*t*segment[1][k]+3*s*t*t*segment[2][k]+t*t*t*segment[3][k]));
  }
  return [...right,[0,.304],...right.slice(1).reverse().map(([x,y])=>[-x,y])];
}
const rim=outline();
function instrument(m,cx,cz,finished){
  // Both instruments sit in inclined cork-lined cradles. All body dimensions are shared.
  const pitch=.215,up=Math.sqrt(1-pitch*pitch),bottom=1.080;
  const at=(u,v,d=0)=>[cx+u,bottom+v*up+d*pitch,cz+.35-v*pitch+d*up];
  const skin=(mat,pts)=>face(m,ink(mat),pts);
  const poly=(mat,flat,d)=>skin(mat,flat.map(([x,y])=>at(x,y,d)));
  const rod=(mat,a,b,w,thickness=w)=>strut(m,ink(mat),a,b,w,thickness);
  const ring=(mat,r0,r1,d,mid=.209)=>{
    for(let i=0;i<40;i++){
      const a=i*Math.PI/20,b=(i+1)*Math.PI/20;
      const p=(r,t)=>at(r*Math.cos(t),mid+r*Math.sin(t),d);
      skin(mat,[p(r0,a),p(r0,b),p(r1,b),p(r1,a)]);
    }
  };
  const scaled=([x,v],s,d)=>at(x*s,.152+(v-.152)*s,d);
  const rimFinish=finished?"binding":"lining";
  for(let i=0;i<rim.length;i++){
    const j=(i+1)%rim.length,a=rim[i],b=rim[j];
    skin(i%15<5?"sideDark":"side",[scaled(a,1,-.072),scaled(b,1,-.072),scaled(b,1,0),scaled(a,1,0)]);
    skin(rimFinish,[scaled(a,1,0),scaled(b,1,0),scaled(b,.970,0),scaled(a,.970,0)]);
    skin("lining",[scaled(a,.970,0),scaled(b,.970,0),scaled(b,.970,-.064),scaled(a,.970,-.064)]);
    skin(finished?"hole":"back",[at(0,.162,-.064),scaled(a,.970,-.064),scaled(b,.970,-.064)]);
    skin("sideDark",[at(0,.162,-.072),scaled(b,1,-.072),scaled(a,1,-.072)]);
  }
  if(!finished){
    // The back has a central bookmatch seam. Three carved braces taper into the inner lining.
    poly("glue",[[-.002,.013],[.002,.013],[.002,.29],[-.002,.29]],-.063);
    for(const [v,half] of [[.074,.115],[.158,.079],[.248,.085]]){
      for(const sign of [-1,1]){
        const right=sign*half;
        skin("brace",[at(0,v-.007,-.062),at(right,v-.006,-.062),at(right,v,-.057),at(0,v,-.043)]);
        skin("braceShade",[at(0,v,-.043),at(right,v,-.057),at(right,v+.006,-.062),at(0,v+.007,-.062)]);
      }
    }
    for(let i=0;i<rim.length;i+=2){
      const a=rim[i],b=rim[(i+1)%rim.length];
      skin("braceShade",[scaled(a,.962,-.011),scaled(b,.962,-.011),scaled(b,.962,-.026),scaled(a,.962,-.026)]);
    }
    return;
  }
  // Fan the spruce surface from its real sound-hole edge to the purfling.
  const holeFor=([x,v])=>{
    const length=Math.hypot(x,v-.209);
    return at(.034*x/length,.209+.034*(v-.209)/length,.002);
  };
  for(let i=0;i<rim.length;i++){
    const a=rim[i],b=rim[(i+1)%rim.length];
    skin("bindingDark",[scaled(a,.969,.002),scaled(b,.969,.002),scaled(b,.946,.002),scaled(a,.946,.002)]);
    skin(a[0]<0?"warmTop":"top",[scaled(a,.946,.002),scaled(b,.946,.002),holeFor(b),holeFor(a)]);
  }
  for(const [lo,hi,color] of [[.034,.037,"rosette"],[.041,.044,"tile"],[.045,.048,"rosette"]])
    ring(color,lo,hi,.0032);
  // Neck, fretboard and head are separate solids. Their string-bearing surfaces stay on one plane.
  const stock=(mat,path,back,front)=>{
    poly(mat,path,front);poly(mat,[...path].reverse(),back);
    for(let i=0;i<path.length;i++){
      const a=path[i],b=path[(i+1)%path.length];
      skin(mat,[at(...a,front),at(...b,front),at(...b,back),at(...a,back)]);
    }
  };
  stock("neck",[[-.024,.271],[.024,.271],[.020,.491],[-.020,.491]],-.027,.008);
  stock("fingerboard",[[-.025,.239],[.025,.239],[.020,.495],[-.020,.495]],.008,.016);
  stock("side",[[-.019,.496],[.019,.496],[.035,.537],[.033,.599],[.021,.618],
    [-.021,.618],[-.033,.599],[-.035,.537]],-.022,.006);
  for(let fret=1;fret<=16;fret++){
    const v=.493-.353*(1-2**(-fret/12)),w=.019+.005*(.493-v)/.25;
    poly("fret",[[-w,v-.0009],[w,v-.0009],[w,v+.0009],[-w,v+.0009]],.0168);
    if([3,5,7,10,12].includes(fret)){
      const y=v+.006;
      poly("pearl",[[0,y-.0028],[.0027,y],[0,y+.0028],[-.0027,y]],.017);
    }
  }
  const bridge=[[-.046,.103],[-.034,.099],[.034,.099],[.046,.103],[.041,.123],[-.041,.123]];
  stock("fingerboard",bridge,.003,.012);
  stock("lining",[[-.022,.116],[.022,.116],[.022,.12],[-.022,.12]],.012,.020);
  stock("lining",[[-.020,.491],[.020,.491],[.020,.495],[-.020,.495]],.016,.020);
  // Four independent courses continue over the nut to four separately mounted tuning posts.
  for(let i=0;i<4;i++){
    const k=i-1.5,tail=k*.012,nut=k*.010,side=Math.sign(k),tunerY=(i===0||i===3)?.544:.582;
    const tuneU=side*.023;
    poly("wireShade",[[tail-.0017,.111],[nut-.0017,.493],[nut+.0017,.493],[tail+.0017,.111]],.0206);
    poly("steel",[[tail-.0010,.111],[nut-.0010,.493],[nut+.0010,.493],[tail+.0010,.111]],.0211);
    rod("steel",at(nut,.493,.0211),at(tuneU,tunerY,.014),.0022);
    rod("brass",at(tuneU,tunerY,.009),at(tuneU,tunerY,.017),.008);
    rod("brass",at(side*.025,tunerY,-.011),at(side*.042,tunerY,-.011),.007);
    rod("pearl",at(side*.043,tunerY-.008,-.011),at(side*.043,tunerY+.008,-.011),.011);
  }
  poly("pearl",[[0,.598],[-.006,.606],[0,.612],[.006,.606]],.007);
}

export function buildInstruments(bench){
  const m=mesh("rio-luthier-cavaquinhos-study"),x=bench.x,z=bench.z,w=bench.w,d=bench.d;
  const part=(mat,u,y,v,width,height,depth)=>box(m,ink(mat),x+u,y,z+v,width,height,depth);
  for(const u of [-w*.435,w*.435])for(const v of [-d*.35,d*.35]){
    part("frame",u,.445,v,.13,.815,.13);part("clamp",u,.054,v,.158,.079,.162);
  }
  for(const v of [-d*.35,d*.35])part("frame",0,.747,v,w-.26,.15,.065);
  part("frame",0,.24,-d*.35,w-.26,.088,.085);
  for(let i=0;i<5;i++)part(i%2===0?"worktop":"endgrain",0,.866,-d/2+d*(i+.5)/5,w,.098,d/5-.003);
  part("lip",0,.824,d/2-.018,w,.053,.032);
  for(const u of [-.94,.94]){
    part("oak",u,.745,.475,1.24,.119,.030);
    for(const k of [-.14,.14])part("brass",u+k,.747,.496,.022,.022,.02);
    part("clamp",u,.747,.516,.295,.019,.026);
  }
  // Raised tool board and two slender instrument cradles. The tilted cork pads
  // terminate behind the back plates so the open cavity remains visible.
  part("frame",0,1.425,-.495,w-.24,.99,.101);
  part("backing",0,1.425,-.435,w-.30,.91,.017);
  for(const sign of [-1,1])part("oak",0,1.425+sign*.46,-.423,w-.235,.044,.043);
  for(const sign of [-1,1]){
    const u=sign*.93;
    part("frame",u,.940,.251,.345,.049,.312);
    for(const side of [-1,1]){
      part("oak",u+side*.102,1.006,.259,.042,.104,.198);
      strut(m,ink("oak"),[x+u+side*.082,.95,z+.125],[x+u+side*.050,1.273,z+.197],.028);
    }
    part("oak",u,1.049,.313,.261,.035,.107);
    part("cork",u,1.070,.33,.242,.018,.097);
    const up=Math.sqrt(1-.215*.215),contact=(a,v,dep)=>[x+u+a,1.08+v*up+dep*.215,z+.35-v*.215+dep*up];
    for(const a of [-.05,.05])strut(m,ink("cork"),contact(a,.183,-.083),contact(a,.212,-.083),.027,.014);
    instrument(m,x+u,z,sign>0);
  }
  // An iron hand plane, a try square and their individual hanging pegs.
  part("clamp",0,.945,.31,.27,.054,.087);
  part("oak",.088,.971,.31,.058,.062,.070);
  strut(m,ink("clamp"),[x-.012,.964,z+.31],[x-.041,1.040,z+.31],.035,.065);
  part("oak",.01,1.31,-.405,.25,.035,.030);
  part("clamp",-.088,1.429,-.399,.035,.238,.019);
  for(const u of [-.065,.078])part("brass",u,1.325,-.379,.012,.012,.009);
  for(const u of [-.26,.26])part("brass",u,.919,.47,.014,.012,.014);
  return m;
}
const bench=study.addedBlocks.find(b=>b.id==="cavaquinho-makers-bench");
const exhibits=buildInstruments(bench);
function decorate(scene){
  return {...scene,materials:{...scene.materials,...materials},meshes:[...scene.meshes,exhibits],
    instances:[...scene.instances,instance(exhibits.id,0,0,0)]};
}
export const worldScene=decorate(rio);
if(rio.prepareBackground)worldScene.prepareBackground=async()=>decorate(await rio.prepareBackground());
