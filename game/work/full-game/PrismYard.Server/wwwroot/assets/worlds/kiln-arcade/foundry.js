import {box,mesh,instance,strut} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const iron="flIron",rubber="flRubber",steel="flSteel",copper="flCopper";
const chalk="fyBone",gold="fyTape",lacquer="fyRed",cyan="fyCast",light="fyJoint",fire="fyFire";
const finishes={
  [chalk]:{color:"#fff6db"},[gold]:{color:"#ffad20"},[lacquer]:{color:"#972934"},
  [cyan]:{color:"#30d8e6"},[light]:{color:"#ceffff"},[fire]:{color:"#ffbc34"}
};

// A shaped ceramic brace with a thumb opening and two cloth ties. Reuse the
// outline in the last die so the interruption in the production run is visible.
const splintOutline=[
  [[-.49,-.29],[-.37,-.39],[.24,-.27],[.24,.29],[-.46,.42]],
  [[.22,-.27],[.47,-.36],[.5,.08],[.22,.29]],
  [[.03,.25],[.22,.52],[.29,.45],[.25,.13]]
];

function brace(p,x,y,z,w,h){
  for(const piece of splintOutline)
    p.patch(chalk,piece.map(([u,v])=>[x+w*u,y+h*v,z]));
  p.brace("flAluminium",x-w*.41,y,x+w*.43,y-h*.08,h*.15,z+.002);
  for(const u of [-.26,.12]){
    const v=x+u*w,l=h*(u<0?.77:.68);
    p.rect(gold,v,y,z+.004,.128*w,l);
    p.rect(iron,v,y-.13*h,z+.006,.152*w,h*.21);
    p.rect(gold,v,y-.13*h,z+.008,.083*w,h*.1);
  }
}

// The medics copied the gate counts onto the splint case. Read left to
// right from either approach. The workshop tiles still hold the answers.
function shiftTags(p,side){
  const y=1.775;
  for(const [i,x] of [.212,.515,.818].entries()){
    p.rect(chalk,x,y,.493,.186,.065);
    const enamel=[[-.084,-.014],[-.074,-.026],[.074,-.026],[.084,-.014],
                  [.084,.014],[.074,.026],[-.074,.026],[-.084,.014]];
    p.patch("smCobalt",enamel.map(([u,v])=>[x+u,y+v,.495]));
    const count=side<0?i+1:3-i;
    for(let j=0;j<count;j++){
      const u=x+(j-(count-1)/2)*.05;
      p.patch("smGold",[[u-.02,y,.497],[u,y+.02,.497],[u+.02,y,.497],[u,y-.02,.497]]);
    }
  }
}

function aid(m){
  for(const side of [-1,1]){
    const p=panel(m,([x,y,z])=>[x/3,y/2.05,side*z/1.15],side);
    // Strap each piece to a single roll, keeping the gaps open.
    p.rect(rubber,.54,1.53,.474,1.06,.196);
    p.rect(lacquer,.54,1.53,.477,1.024,.171);
    brace(p,.54,1.53,.48,.891,.154);
    p.rect(lacquer,.54,1.774,.49,1.067,.14);
    shiftTags(p,side);
    for(let i=0;i<4;i++){
      const x=.165+i*.248;
      p.rect(steel,x,1.302,.435,.13,.036);
      if(i<3)p.rect(chalk,x,1.302,.439,.084,.017);
    }
  }
}

// All six hinge pins use the same eight directions for the rim and bright centre.
const pinCircle=Array.from({length:8},(_,i)=>{
  const a=i*2*Math.PI/8;
  return [Math.cos(a),Math.sin(a)];
});
function pin(p,x,y){
  const disc=(material,z,r)=>p.patch(material,pinCircle.map(([u,v])=>[x+r*u,y+r*v,z]));
  disc(iron,.395,.068);
  disc(light,.399,.043);
}

function casting(m){
  // Keep the two mould panels together in the vertex buffer before the housing.
  const housing=m.faces.splice(0);
  // The raised elbow stops at the fourth mould. Keep the ready castings
  // below the rail, inside the original housing and support struts.
  for(const side of [-1,1]){
    const p=panel(m,([x,y,z])=>[x/3.55,(y-.041)/1.55,side*(z+.159)/1.15],side);
    for(let i=0;i<4;i++){
      const x=(i-1.5)*.563;
      p.rect(rubber,x,1.082,.381,.531,.449);
      p.rect(i===3?lacquer:iron,x,1.083,.387,.477,.406);
      if(i===3){
        brace(p,x,1.074,.393,.422,.32);
        continue;
      }
      p.rect(cyan,x-.028,1.055,.393,.225,.172);
      for(let j=0;j<4;j++){
        const u=x-.114+j*.057;
        p.rect(cyan,u,1.188,.393,.038,j===1?.159:.121);
      }
      p.brace(cyan,x+.059,1.012,x+.176,1.126,.055,.394);
      pin(p,x-.027,1.052);
    }
    p.brace(rubber,-.86,1.47,.37,1.47,.076,.389);
    p.brace(cyan,-.81,1.47,.37,1.47,.022,.393);
    p.brace(copper,.35,1.47,.83,1.358,.065,.393);
    p.brace(gold,.35,1.47,.83,1.358,.025,.397);
  }
  m.faces.push(...housing);
}

function splint(m){
  for(const side of [-1,1]){
    const p=panel(m,([x,y,z])=>[x/2.3,y/1.75,side*z/.85],side);
    // Leave the expansion seam, axle and workshop repairs visible.
    p.rect(iron,0,.624,.375,.916,.259);
    p.rect(lacquer,0,.624,.378,.854,.227);
    brace(p,0,.624,.381,.736,.225);
  }
}

function signal(){
  const m=mesh("kiln-shift-signal");
  m.decoration=true;
  for(const [x,z] of [[-5.54,-5.03],[-1.96,-6.638]]){
    strut(m,iron,[x,8.72,z],[x,8.72,-7.78],.135);
    strut(m,copper,[x,7.12,z],[x,8.72,-7.78],.089);
    m.faces.splice(m.faces.length-5,1); // The steel rail encloses the upper end of each copper brace.
  }
  box(m,steel,-3.75,8.72,-7.78,3.71,.184,.158);
  for(const side of [-1,1]){
    const p=panel(m,([x,y,z])=>[-3.72+x,8.45+y,-7.78+side*z],side);
    p.disk(iron,0,0,.088,1.06,12);
    p.band(copper,0,0,1.01,.913,.097,.13,12);
    for(const s of [-1,1]){
      p.rect(fire,1.41*s,.27,.09,.65,.079);
      p.patch(fire,[[0,0,.135],[s*.264,s*.118,.135],[0,s*.822,.135],[-s*.178,s*.17,.135]]);
      p.patch(fire,[[0,0,.137],[s*.118,-s*.2,.137],[s*.712,0,.137],[s*.173,s*.136,.137]]);
    }
    p.disk(chalk,0,0,.146,.194,6);
  }
  return m;
}

export function withFoundry(scene){
  const sign=signal();
  return {...scene,fitKilnEquipment(a,b){aid(a);casting(b);},
    fitCastingTrolley:models=>splint(models.find(m=>m.id==="frontline-screen-3")),
    materials:{...scene.materials,...finishes},meshes:[...scene.meshes,sign],
    instances:[...scene.instances,instance(sign.id,0,0,0)]};
}
