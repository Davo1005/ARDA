import {box,strut} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const gold="vtLimit",blue="vtCool",red="vtPeak",glass="vtGlass",dial="vtDial";
const wet="vtWater",brass="vtProp",rim="vtBolt",ink="flRubber",steel="flSteel";
const finishes={
  [gold]:{color:"#ffca33"},[blue]:{color:"#16bcff"},[red]:{color:"#ff4927"},
  [glass]:{color:"#0d2835"},[dial]:{color:"#fff4d1"},[wet]:{color:"#1685ab"},
  [brass]:{color:"#ffb624"},[rim]:{color:"#ffea8f"}
};

// The growers read these enamel floats when the relay controls the pumps.
// Set the rim on the real waterline. The tapered cork sits beneath it,
// leaving even the fullest cylinder clear of the gold limit.
function levelFloat(p,x,level){
  function strip(mat,low,high,base,cap,depth){
    p.patch(mat,[[x-base,level+low,depth],[x+base,level+low,depth],
      [x+cap,level+high,depth],[x-cap,level+high,depth]]);
  }
  strip(glass,-.043,.009,.029,.066,.482);
  strip(dial,-.036,.006,.026,.058,.484);
  strip(red,-.029,.003,.022,.052,.486);
  p.rect(dial,x,level-.01,.488,.012,.029);
  p.rect(blue,x,level-.047,.482,.051,.005);
}

// Each ration cylinder carries the last safe fill line. The worn white
// reflection stops at the water level, below the gold paint on the glass.
function rationTanks(m){
  for(const side of [-1,1]){
    const p=panel(m,([x,y,d])=>[x/3,y/2.05,side*d/1.2],side);
    for(const [i,u] of [.056,.228,.394].entries()){
      const x=u*3,level=[1.493,1.383,1.579][i];
      p.rect(glass,x,1.502,.469,.36,.52);
      p.rect(wet,x,(level+1.268)/2,.472,.304,level-1.268);
      p.rect(blue,x,level,.474,.304,.017);
      p.rect(dial,x-.111,(level+1.295)/2,.476,.017,level-1.295);
      for(let j=0;j<5;j++)p.rect(dial,x+.106,1.316+.095*j,.477,j%2?.036:.061,.013);
      levelFloat(p,x,level);
      p.rect(gold,x,1.621,.479,.384,.034);
      for(const s of [-1,1]){
        const a=x+s*.173;
        p.patch(gold,[[a,1.562,.481],[a-s*.069,1.621,.481],[a,1.68,.481]]);
      }
    }
  }
}

function meters(m){
  // The two original dials share a scale but point in opposite directions.
  // Keep both brass bezels and the exposed valve gear under the lenses.
  const bay=2.4*.465;
  const ticks=Array.from({length:7},(_,i)=>{
    const j=i-3,a=j*.435;
    return [Math.sin(a),Math.cos(a),j>1?red:j< -1?blue:ink];
  });
  for(const side of [-1,1]){
    const p=panel(m,([x,y,d])=>[x/2.4,y/1.85,side*d/.75],side);
    for(const s of [-1,1]){
      const c=s*bay/2,x=c-bay*.279,y=1.85*.631,tank=c+bay*.149;
      const hot=s<0,material=hot?red:blue;
      p.rect(gold,tank,.575*1.85,.358,.427,.03);
      p.rect(ink,tank-.112,1.059,.36,.04,.013);
      p.disk(dial,x,y,.357,.111,16);
      for(const [u,v,finish] of ticks){
        p.brace(finish,x+.076*u,y+.076*v,x+.102*u,y+.102*v,.013,.359);
      }
      const dx=hot?.058:-.049;
      // Keep the needle root under the spindle to avoid a second floating tip.
      p.patch(material,[[x-.019,y,.361],[x+.019,y,.361],[x+dx,y+.076,.361]]);
      p.disk(ink,x,y,.363,.023,8);
      p.disk(material,x,y,.365,.011,8);
      p.rect(material,x-.021,.718,.356,.09,.054);
    }
  }
}

// A pressure surge follows each seal check. The alarm pierces the painted
// threshold twice. The original service diagram remains below this display.
function trace(m){
  const samples=[[-.976,1.031],[-.843,1.031],[-.804,1.179],[-.739,1.031],
    [-.601,1.031],[-.497,1.34],[-.38,.976],[-.277,1.073],[-.191,1.031]];
  for(const side of [-1,1]){
    const p=panel(m,([x,y,d])=>[x/3.35,y/1.55,side*d/1.2],side);
    p.rect(glass,0,1.135,.439,2.172,.54);
    for(let i=-4;i<=4;i++)p.rect(steel,.22*i,1.127,.441,.009,.448);
    for(let j=0;j<3;j++)p.rect(steel,0,.954+j*.124,.442,2.02,.008);
    p.rect(gold,0,1.239,.446,2.043,.018);
    p.rect(blue,-.095,1.031,.448,.206,.032);
    for(const offset of [0,.998]){
      for(let i=1;i<samples.length;i++){
        const [x,y]=samples[i-1],[u,v]=samples[i];
        p.brace(i===5||i===6?red:blue,x+offset,y,u+offset,v,.033,.45);
      }
      p.disk(red,offset-.497,1.34,.453,.048,10);
      p.disk(dial,offset-.497,1.34,.455,.019,8);
    }
    p.rect(blue,.891,1.031,.451,.174,.031);
  }
}

// The growers have wedged a telescoping stay between the copper sill and
// the outside rib of a raised petal. Use both endpoints from the crown mesh.
function stay(m,a,b){
  const along=t=>a.map((v,i)=>v+(b[i]-v)*t);
  // Both ends of the rod sit inside the anchor blocks. Each sleeve ends
  // inside a wider black collar, so only its lower cap is exposed.
  strut(m,steel,a,b,.218);
  m.faces.splice(m.faces.length-6,2);
  for(const [finish,lo,hi,width] of [[brass,.044,.628,.352],[rim,.664,.935,.236]]){
    strut(m,finish,along(lo),along(hi),width);
    m.faces.splice(m.faces.length-5,1);
  }
  for(const t of [.106,.55,.624,.912])strut(m,ink,along(t),along(t+.036),.382);
  for(const [i,at] of [a,b].entries()){
    box(m,steel,...at,.622,.489,.593);
    box(m,brass,...at,.463,.382,.651);
    const p=panel(m,([x,y,d])=>[at[0]+x,at[1]+y,at[2]+d],1);
    p.disk(ink,0,0,.33,.165,10);
    p.disk(rim,0,0,.34,.102,6);
    if(i===1)p.rect(ink,0,0,.35,.128,.042);
  }
  const [x,y,z]=along(.402);
  const p=panel(m,([u,v,d])=>[x+u*.72+d*.694,y+v,z-u*.694+d*.72],1);
  strut(m,steel,[x,y,z],[x+.23,y,z+.238],.146);
  m.faces.splice(m.faces.length-6,1); // The wheel axle starts inside the stay.
  p.disk(ink,0,0,.326,.408,14);
  const wheel=m.faces.length;
  p.band(brass,0,0,.384,.29,.331,.374,14);
  // The rod and brass sleeve completely cover the inside triangle of this wedge.
  m.faces[wheel+2].indices.pop();
  for(let i=0;i<3;i++){
    const a=i*2*Math.PI/3;
    p.brace(brass,0,0,.305*Math.sin(a),.305*Math.cos(a),.075,.373);
  }
  p.disk(rim,0,0,.384,.113,6);
}

function fitPressure(models){
  rationTanks(models.find(m=>m.id==="frontline-salvage"));
  meters(models.find(m=>m.id==="frontline-screen-0"));
}

export function withVent(scene){
  return {...scene,fitPressure,fitReceiver:trace,fitVentStay:stay,
    materials:{...scene.materials,...finishes}};
}
