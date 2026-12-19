import {quillFinishes,fitQuills} from "./quill.js";
import {bindJar} from "./indigo.js";
import {inlayLedger,selvageMaterials,weaveHeron} from "./selvage.js";
import {box,strut} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const ink="dcInk",gold="dcOchre",water="dcWater",scan="dcBlue",miss="dcEmpty";
const clay="dcFired",slip="dcSlip",salt="dcIvory",glaze="dcGlaze",indigo="dcFold";
const materials={
  [ink]:{color:"#101d2f"},[gold]:{color:"#f3ad40"},[water]:{color:"#55f4ed"},
  [scan]:{color:"#30ceff"},[miss]:{color:"#ffad2c"},[slip]:{color:"#f49c5b"},
  [clay]:{color:"#c35439"},[glaze]:{color:"#198983"},[salt]:{color:"#ffedbb"},
  [indigo]:{color:"#242963"}
};

// The hand-painted mark has the same silhouette as the census lights.
const dropOutline=[[0,1.37],[-.79,.12],[-.83,-.42],[-.55,-.83],[0,-1],
  [.55,-.83],[.83,-.42],[.79,.12]];

function drop(p,mat,x,y,d,r){
  p.patch(mat,dropOutline.map(([a,b])=>[x+r*a,y+r*b,d]));
}

function tally(p,x,y,d,pitch){
  for(let i=-1;i<=1;i++){
    const u=x+i*pitch,r=pitch*.366;
    drop(p,i===1?miss:scan,u,y,d,r);
    if(i===1)drop(p,ink,u,y,d+.004,r*.53);
  }
}

function fieldMarks(cart,meter){
  for(const s of [-1,1]){
    const p=panel(cart,([x,y,d])=>[x/3.25,y/1.45,s*d/1.4],s);
    for(const u of [.056,.228,.394]){
      const x=u*3.25;
      p.disk(gold,x,1.067,.563,.162,12);
      p.disk(ink,x,1.067,.568,.14,12);
      drop(p,water,x,1.056,.573,.086);
    }
    const q=panel(meter,([x,y,d])=>[s*x/3.6,y/1.9,s*d/1.4],s);
    q.rect(ink,-.862,1.329,.516,.72,.39);
    tally(q,-.862,1.314,.523,.218);
    for(let i=0;i<2;i++){
      const x=.737+.274*i,level=i ? .112 : .263;
      q.rect(ink,x,1.329,.518,.224,.409);
      q.rect(glaze,x,1.146+level/2,.521,.184,level);
      q.rect(salt,x,1.146+level,.525,.19,.023);
    }
  }
}

// Each jug has the same wheel-thrown profile and handle. Work out the
// twelve rim directions and ten handle sections once for all three sizes.
const ring=Array.from({length:12},(_,i)=>{
  const a=(i+.5)*Math.PI*2/12;
  return [Math.sin(a),Math.cos(a)];
});
const handle=Array.from({length:10},(_,i)=>{
  const a=2.29-i*3.70/9,c=Math.cos(a),s=Math.sin(a);
  const u=.202+.16*c,v=.968+.127*s;
  return [[1,.025],[0,.045],[-1,.025],[-1,-.025],[0,-.045],[1,-.025]]
    .map(([b,d])=>[u+.031*b*c,v+.031*b*s,d]);
});

// Turned earthenware in metres. Keep each handle, lip and stopper inside
// the existing screen. Adjacent bands share their ring of vertices.
function jug(m,x,scale,body,hidden=false){
  const bands=[[.172,0],[.20,.052,clay],[.197,.116,body],[.28,.326,body],
    [.292,.442,body],[.292,.526,glaze],[.292,.557,salt],[.292,.74,glaze],
    [.292,.771,salt],[.292,.823,glaze],[.264,.917,body],[.119,1.044,body],
    [.113,1.13,clay],[.15,1.14,gold],[.15,1.21,glaze],[.101,1.212,salt],
    [.101,1.253,"flCedar"],[.004,1.259,"flCedar"]];
  const point=(u,v,d)=>[(x+u)/3.5,(.278+v*scale)/1.85,d/.72];
  const n=ring.length,start=m.vertices.length;
  for(const [r,h] of bands)for(const [u,d] of ring)m.vertices.push(point(r*u,h,r*d));
  for(let j=1;j<bands.length;j++)for(let i=0;i<n;i++){
    const a=start+(j-1)*n+i,b=start+(j-1)*n+(i+1)%n;
    m.faces.push({material:bands[j][2],indices:[a,b,b+n,a+n]});
  }
  // Bend a continuous handle from the neck into the shoulder. Build in
  // metres before applying the non-uniform scale of the screen instance.
  for(const s of [-1,1]){
    const first=m.vertices.length;
    for(const [i,section] of handle.entries()){
      for(const [u,v,d] of section)m.vertices.push(point(s*u,v,d));
      if(i===0)continue;
      for(let j=0;j<6;j++){
        const l=first+(i-1)*6+j,r=first+(i-1)*6+(j+1)%6;
        const indices=[l,r,r+6,l+6];
        m.faces.push({material:body,indices:s<0?indices.reverse():indices});
      }
    }
  }
  const p=panel(m,([u,v,d])=>point(u,v,d),1);
  p.disk(ink,0,.65,.284,.139,12);
  drop(p,water,0,.64,.289,.089);
  bindJar(p,hidden);
}

function hideJars(m){
  // The street keeps its nine woven diamonds. Pull back just the lining
  // facing the alley. The side jambs and outer silhouette stay in place.
  const p=panel(m,([x,y,d])=>[x/3.5,y/1.85,d/.72],1);
  p.rect(ink,0,.934,-.307,3.418,1.58);
  box(m,"flCedar",0,.138,0,.88,.026,.895);
  // The surrounding frame hides both long edges and the underside of the shelf.
  const shelf=m.faces.length-6;
  m.faces.splice(shelf+4,1);
  m.faces.splice(shelf,2);
  for(const s of [-1,1]){
    const cloth=(mat,d,points)=>p.patch(mat,points.map(([x,y])=>[s*x,y,d]));
    cloth("cwIndigo",.331,[[1.041,1.58],[1.534,1.58],[1.534,.874],[1.392,.874]]);
    cloth("cwIndigo",.331,[[1.392,.874],[1.534,.874],[1.534,.287],[1.215,.287]]);
    cloth(indigo,.333,[[1.204,1.58],[1.38,1.58],[1.446,.866]]);
    cloth(glaze,.334,[[1.459,.831],[1.51,.279],[1.339,.279]]);
    p.brace(gold,s*1.091,1.58,s*1.417,.868,.024,.336);
    p.rect(gold,s*1.451,.866,.338,.188,.085);
    p.rect(salt,s*1.378,.306,.336,.295,.036);
  }
  jug(m,-.833,.94,slip);
  jug(m,0,1.015,clay);
  jug(m,.833,.871,slip,true);
}

function scanner(m,[x,y,z]){
  // The gauge rides on the existing carriage, suspended between two cloths.
  for(const s of [-1,1]){
    strut(m,"flSteel",[x+s*.61,y-1.03,z],[x+s*.728,y-1.643,z],.099);
    m.faces.splice(m.faces.length-5,1); // The reader housing encloses this end.
  }
  box(m,"flIron",x,y-1.78,z,2.017,.794,.287);
  for(const s of [-1,1]){
    const p=panel(m,([u,v,d])=>[x+s*u,y-1.78+v,z+s*d],s);
    p.rect(ink,0,0,.146,1.91,.716);
    tally(p,0,-.036,.157,.621);
    for(const a of [-1,1])for(const b of [-1,1])p.rect("flAluminium",a*.876,b*.288,.16,.08,.047);
  }
}

function fitCistern(models,line,origin){
  const at=id=>models.find(m=>m.id==="frontline-"+id);
  fieldMarks(at("salvage"),at("foundry"));
  hideJars(at("screen-0"));
  weaveHeron(at("screen-0"));
  inlayLedger(line);
  scanner(line,origin);
  fitQuills(at("salvage"),at("screen-0"),at("foundry"),line,origin);
  const gate=at("meter");
  const p=panel(gate,([u,v,d])=>[-20+u,v,-17.4+d],1);
  p.rect(ink,0,.792,.068,2.203,.913);
  tally(p,0,.752,.083,.709);
}

export function withCistern(scene){
  return {...scene,fitCistern,materials:{...scene.materials,...materials,...selvageMaterials,...quillFinishes}};
}
