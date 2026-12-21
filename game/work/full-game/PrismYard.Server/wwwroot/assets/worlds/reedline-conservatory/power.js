import {instance,mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";
import lines from "../../frontlines.json" with {type:"json"};

const ink="rlInk",steel="rlSteel",ice="rlGlass",teal="rlFrame",mist="rlMist",
  brass="rlBrass",clay="rlClay",cream="rlCream",amber="rlLamp",pulse="rlPulse",
  green="rlLeaf",lime="rlShoot",shadow="rlShade",wire="rlWire";
const finishes={
  rlWarm:{color:"#875327"},rlCone:{color:"#ffb23d"},[ink]:{color:"#131c2b"},[steel]:{color:"#385264"},[ice]:{color:"#89bec1"},
  [teal]:{color:"#146067"},[mist]:{color:"#caeadb"},[brass]:{color:"#daad62"},
  [clay]:{color:"#be5e38"},[cream]:{color:"#fff2c7"},[amber]:{color:"#ffb129"},
  [pulse]:{color:"#ff9b21"},[green]:{color:"#37b382"},[lime]:{color:"#bcf274"},
  [shadow]:{color:"#223748"},[wire]:{color:"#e06f34"}
};

// The crank, fan hubs and round lamps share their painted circle profiles.
const circles=new Map();
for(const n of [8,10,12,16]){
  circles.set(n,Array.from({length:n},(_,i)=>{
    const a=i*2*Math.PI/n;
    return [Math.cos(a),Math.sin(a)];
  }));
}
function disk(p,mat,x,y,d,r,n){
  p.patch(mat,circles.get(n).map(([u,v])=>[x+r*u,y+r*v,d]));
}

// The front and back of the equipment have matching hoods, cells and straps.
// Reflect the painted vertices and reverse their winding for the opposite face.
function mount(m,paint){
  paint(panel(m,([u,v,d])=>[u,v,-d],-1));
  const count=m.vertices.length,painted=m.faces.length;
  for(let i=0;i<count;i++){
    const [x,y,z]=m.vertices[i];
    m.vertices.push([x,y,-z]);
  }
  for(let i=0;i<painted;i++){
    const {material,indices}=m.faces[i];
    m.faces.push({material,indices:indices.map(v=>v+count).reverse()});
  }
}

// The growers pressed a seed into the pale slip on each fired tag.
// The uneven ends and cord holes sit below the brass lip of the pot.
function clayTag(p,x){
  const stamp=(material,depth,outline)=>p.patch(material,
    outline.map(([u,v])=>[x+u*.001,.625+v*.001,depth]));
  stamp(ink,.429,[[-28,-6],[-23,-10],[22,-10],[27,-5],[27,5],[21,10],[-24,10],[-28,6]]);
  stamp(brass,.430,[[-26,-5],[-21,-8],[20,-8],[25,-4],[25,4],[20,9],[-22,9],[-26,5]]);
  stamp("rlWarm",.431,[[-24,-4],[-21,-7],[19,-7],[23,-4],[23,3],[19,7],[-21,7],[-24,4]]);
  for(const side of [-1,1]){
    p.rect(clay,x+.017*side,.625,.432,.009,.011);
    p.rect(ink,x+.017*side,.625,.433,.005,.006);
  }
  stamp(ink,.435,[[-5,-5],[-5,0],[-2,4],[5,5],[4,0],[1,-4]]);
}

function nursery(p){
  // Copper hand crank, a small spare coil and the protected line to the middle lamp.
  const x=-.281,y=.757;
  p.rect(steel,x,y,.431,.226,.281);
  p.rect(ink,x,y,.432,.211,.26);
  const ring=(mat,r,d)=>p.patch(mat,circles.get(16).map(([u,v])=>
    [x+u*r,y+v*r*3/2.05,d]));
  ring(brass,.082,.434);
  ring(teal,.069,.436);
  ring(ink,.051,.438);
  p.brace(cream,x,y,x-.046,y+.036,.019,.44);
  disk(p,clay,x-.046,y+.036,.443,.02,8);
  for(const u of [-.368,-.195]){
    for(const v of [.65,.865])p.rect(ice,u,v,.438,.014,.019);
  }
  p.rect(ink,-.111,.739,.43,.094,.187);
  for(let i=0;i<4;i++)p.rect(i===0?brass:steel,-.111,.683+.038*i,.433,.065,.02);
  p.brace(ink,-.23,.828,-.139,.89,.021,.448);
  p.brace(ink,-.14,.89,-.072,.89,.021,.448);
  p.brace(ink,-.072,.89,-.038,.773,.021,.448);
  p.brace(ink,-.038,.773,.208,.773,.021,.448);
  p.brace(wire,-.23,.828,-.139,.89,.01,.451);
  p.brace(wire,-.14,.89,-.072,.89,.01,.451);
  p.brace(wire,-.072,.89,-.038,.773,.01,.451);
  p.brace(wire,-.038,.773,.208,.773,.01,.451);

  // Three seedlings under individual hoods. Keep every edge inside the original boards.
  for(const [i,u] of [.039,.208,.377].entries()){
    const lit=i===1;
    p.rect(teal,u,.68,.407,.159,.195);
    p.rect(ink,u,.68,.41,.143,.171);
    p.rect(lit?"rlWarm":shadow,u,.681,.413,.122,.151);
    p.patch(lit?"rlCone":steel,[[u-.053,.641,.416],[u+.053,.641,.416],
      [u+.022,.737,.416],[u-.022,.737,.416]]);
    p.rect(ink,u,.747,.42,.11,.03);
    p.rect(lit?amber:steel,u,.738,.422,.078,.022);
    if(lit)p.rect(cream,u,.733,.425,.064,.015);
    const top=[.7,.71,.694][i];
    p.brace(mist,u,.636,u,top,.008,.423);
    for(const sign of [-1,1]){
      const h=top+(sign===1?.002:.014);
      p.patch(sign===1?green:lime,[[u,top-.038,.426],[u+.009*sign,h-.02,.426],
        [u+.042*sign,h,.426],[u+.033*sign,h-.028,.426]]);
    }
    p.patch(clay,[[u-.034,.606,.428],[u+.034,.606,.428],[u+.046,.642,.428],[u-.046,.642,.428]]);
    p.rect(brass,u,.644,.431,.099,.013);
    p.rect(cream,u,.625,.433,.018,.014);
    clayTag(p,u);
  }
}

function monitor(p){
  // A trace above the original five cells echoes the break across the nursery windows.
  p.rect(teal,0,.953,.432,.484,.081);
  p.rect(ink,0,.953,.434,.466,.066);
  for(const s of [-1,1]){
    p.rect(steel,s*.156,.952,.436,.118,.012);
    for(const u of [.137,.193])p.rect(ice,s*u,.952,.438,.006,.027);
  }
  p.brace(pulse,-.089,.944,-.037,.944,.012,.44);
  p.brace(pulse,-.038,.944,-.012,.979,.012,.44);
  p.brace(pulse,-.012,.979,.019,.928,.012,.44);
  p.brace(pulse,.019,.928,.041,.955,.012,.44);
  p.brace(pulse,.04,.955,.083,.955,.012,.44);
  for(let i=-2;i<=2;i++){
    const u=i*.142,v=.753-.023*Math.abs(i);
    for(let j=0;j<3;j++){
      p.rect(i===0?brass:steel,u,v-.063+j*.077,.382,.081,.054);
      p.rect(i===0?cream:ice,u,v-.063+j*.077,.383,.016,.048);
    }
  }
}

function freight(p){
  // Paired latch straps leave the original central sprout and the cross brace exposed.
  for(const s of [-1,1]){
    const x=s*.323;
    p.rect(ink,x,.552,.473,.079,.594);
    p.rect(teal,x,.552,.475,.056,.578);
    for(const y of [.323,.778]){
      p.rect(brass,x,y,.478,.094,.112);
      p.rect(ink,x,y,.481,.072,.073);
      p.rect(mist,x,y,.484,.044,.021);
    }
    for(let i=0;i<3;i++)p.brace(i===1?cream:brass,x-.023,.464+i*.067,x+.023,.503+i*.067,.025,.48);
  }
}

function outage(m){
  const p=panel(m,pt=>pt,1);
  const arc=Array.from({length:13},(_,i)=>{
    const a=i*Math.PI/12;
    return [Math.cos(a),Math.sin(a)];
  });
  for(const [x,y,r,z] of [[-13,3.2,6.8,-4],[12,4,6.1,-5],[0,4.7,7.9,-1]]){
    // Follow the three existing fan roofs, leaving their panes and radial iron ribs intact.
    const pos=([u,v],d)=>[x+d*u,y+d*v,z+.17];
    for(let n=0;n<12;n++){
      const a=arc[n],b=arc[n+1];
      p.patch(teal,[pos(a,r*.64),pos(a,r*.686),pos(b,r*.686),pos(b,r*.64)]);
      if(n%2)p.brace(steel,x,y,...pos(a,r-.42).slice(0,2),.125,z+.19);
    }
    disk(p,ink,x,y,z+.24,r*.233,16);
    disk(p,brass,x,y,z+.27,r*.184,16);
    disk(p,teal,x,y,z+.31,r*.136,12);
    for(const s of [-1,1]){
      const u=x+s*r*.55;
      p.rect(ink,u,.5+(y-1.2)/2,z+.22,r*.53,y-1.2);
      for(let j=-1;j<=1;j++){
        p.rect(shadow,u+r*j*.161,y*.48,z+.25,r*.132,y*.434);
        p.rect(steel,u+r*j*.161,y*.613,z+.28,r*.132,.145);
      }
      p.rect(ice,u,.56,z+.31,r*.51,.125);
    }
  }
  // A dipped feed across the two wings ends in two separated cable shoes.
  p.rect(ink,0,7.82,.53,4.76,2.83);
  p.rect(shadow,0,7.82,.56,4.4,2.51);
  for(const s of [-1,1]){
    const path=[[14,5.6],[10.8,4.62],[7.3,4.27],[4.51,5.52],[3.23,8.36],[1.58,s===1?8.52:7.18]];
    for(const [mat,width,d] of [[ink,.59,.73],[wire,.28,.78]]){
      for(let i=1;i<path.length;i++){
        const [x,y]=path[i-1],[u,v]=path[i];
        p.brace(mat,s*x,y,s*u,v,width,d);
      }
    }
    const [u,v]=path.at(-1);
    p.rect(ink,s*u,v,.82,1.13,1.03);
    p.rect(brass,s*u,v,.86,.77,.82);
    for(const offset of [-.22,.22])p.rect(cream,s*(u-.63),v+offset,.91,.55,.17);
    p.rect(ink,s*9,4.48,.87,.44,1.04);
    p.rect(ice,s*9,4.48,.9,.219,.8);
  }
  p.rect(ink,0,2.04,-.52,3.32,2.76);
  p.rect(steel,0,2.04,-.45,2.98,2.37);
  p.rect(ink,0,2.04,-.41,2.46,1.83);
  disk(p,pulse,0,2.04,-.32,.727,12);
  disk(p,cream,0,2.04,-.29,.355,10);
}

export function withNurseryPower(scene){
  const meshes=[...scene.meshes],instances=[...scene.instances];
  const mounts=lines["reedline-conservatory"].cover;
  const fittings=[];
  for(const [i,paint] of [nursery,monitor,freight].entries()){
    const {x,z,w,d,h}=mounts[i];
    const m=mesh(["reed-bed","reed-bank","reed-freight"][i]);
    mount(m,paint);
    meshes.push(m);
    fittings.push(instance(m.id,x,0,z,0,[w,h,d]));
  }
  const shed=mesh("reed-shed");
  outage(shed);
  meshes.push(shed);
  const glasshouse=instance(shed.id,-62,0,15,Math.PI/2,[.63,.63,.63]);
  const [bed,bank,crate]=fittings;
  const beside=(id,...parts)=>{
    const i=instances.findIndex(site=>site.mesh===id);
    instances.splice(i<0?instances.length:i,0,...parts);
  };
  // Submit the fittings alongside the grounds, boardwalk and mounting house.
  beside("reedline-conservatory-grounds",bank);
  beside("rl-garden-walk",crate);
  beside("reedline-sedge-mounting-house",glasshouse);
  instances.push(bed);
  return {...scene,meshes,instances,materials:{...scene.materials,...finishes}};
}
