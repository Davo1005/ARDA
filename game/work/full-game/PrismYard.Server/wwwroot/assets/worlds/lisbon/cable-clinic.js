import {bindChest,hangingParcel,linePaint,stopLine} from "./handline.js";
import {paintSwitchback,tilePaint} from "./switchback.js";
import {box,instance,mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const gold="hoistBrass", red="hoistRed", blue="hoistGlaze", cream="hoistBone",
  brass="flCopper", steel="flSteel", iron="flIron", black="flRubber", silver="flAluminium";
const pigments={
  [gold]:{color:"#ffbf38"},[red]:{color:"#e24729"},[blue]:{color:"#104872"},[cream]:{color:"#ffefc8"}
};

// A short gold handrail and three stair treads repeat on the wrapped kit
// and on the clinic. The cross is the same on either approach.
function stairSeal({rect,disk,brace,band},x,y,d,r){
  disk(blue,x,y,d,r,16);
  band(gold,x,y,.903*r,r,d+.009,d+.003,16);
  disk(cream,x,y+.32*r,d+.011,.438*r,12);
  rect(red,x,y+.32*r,d+.017,.198*r,.638*r);
  rect(red,x,y+.32*r,d+.018,.638*r,.198*r);
  for(let i=0;i<3;i++){
    const h=(.21+i*.14)*r;
    rect(gold,x+(i-1)*.354*r,y-.64*r+h/2,d+.013,.306*r,h);
  }
  brace(cream,x-.546*r,y-.351*r,x+.578*r,y+.087*r,.076*r,d+.021);
}

function fitClinic(m){
  for(const s of [-1,1]){
    const p=panel(m,([x,y,z])=>[x/3,y/2.05,s*z/1.15],s);
    const {rect,disk}=p;
    bindChest(p);
    stairSeal(p,.571,1.528,.487,.29);
    for(const x of [.213,.93]){
      rect(black,x,1.529,.489,.082,.628);
      rect(gold,x,1.578,.495,.124,.178);
      rect(blue,x,1.578,.5,.084,.138);
      rect(brass,x,1.602,.509,.044,.098);
      for(const y of [1.27,1.373,1.739])disk(silver,x,y,.496,.014,6);
    }
    for(const x of [-1.063,-.623]){
      rect(gold,x,1.56,.545,.022,.497);
      for(const y of [1.352,1.763])disk(black,x,y,.553,.022,6);
    }
  }
}

// Both sides of the relay have a service cutaway. The red shoe bears on
// the drum at the end of the cable and its pin is still engaged.
function fitReceiver(m){
  for(const s of [-1,1]){
    const p=panel(m,([x,y,z])=>[x/3.35,y/1.55,s*z/1.15],s);
    const {rect,disk,brace,band}=p;
    stopLine(p);
    rect(black,0,1.134,.427,2.2,.578);
    rect(blue,0,1.134,.433,2.11,.516);
    for(const dx of [-1,1]){
      const x=.984*dx;
      for(const y of [.94,1.324])disk(silver,x,y,.442,.024,6);
    }
    for(const y of [.947,1.323])rect(steel,-.215,y,.441,1.169,.032);
    for(let i=0;i<4;i++)brace(i%2?steel:silver,-.77,1.26-i*.085,.47,1.26-i*.085,.038,.449);
    for(const x of [-.852,-.418,.115]){
      rect(iron,x,1.133,.455,.087,.409);
      rect(brass,x,1.133,.459,.042,.405);
      disk(gold,x,1.134,.47,.029,6);
    }
    const u=.489,v=1.134;
    disk(black,u,v,.461,.284,20);
    band(silver,u,v,.208,.255,.482,.473,20);
    for(let i=0;i<4;i++){
      const a=Math.PI*i/4+.222,x=.213*Math.cos(a),y=.213*Math.sin(a);
      brace(gold,u-x,v-y,u+x,v+y,.032,.484);
    }
    disk(brass,u,v,.492,.111,12);
    disk(black,u,v,.496,.07,8);
    disk(silver,u,v,.499,.036,6);
    rect(iron,.831,1.116,.466,.12,.429);
    rect(red,.751,v,.503,.162,.308);
    brace(red,.78,1.19,.858,1.334,.072,.51);
    disk(black,.78,1.183,.516,.051,8);
    disk(cream,.78,1.183,.522,.024,6);
    rect(red,.8,1.333,.519,.218,.064);
    for(const x of [-.655,-.563,-.471])rect("flGlow",x,1.335,.471,.055,.037);
  }
}

// The tiled relief follows the solid stair cheek. Keep the cladding below
// the sloping tread line and within a few centimetres of the masonry.
function incline(){
  const m=mesh("hoist-incline");
  const p=panel(m,([u,y,d])=>[u,y,-d],-1);
  const {rect,brace,disk,patch}=p;
  const mid=13.92;
  rect(blue,mid,1.423,.007,5.99,2.142);
  rect(cream,mid,1.423,.011,5.879,2.034);
  rect(blue,mid,1.423,.014,5.713,1.884);
  // Inclined cable, rails and sleepers.
  for(let i=0;i<20;i++){
    const u=11.325+i*.269,v=.646+.174*(u-11.325);
    brace(steel,u-.021,v+.091,u+.028,v-.117,.052,.018);
  }
  for(const h of [.611,.704])brace(silver,11.231,h,16.612,h+.943,.031,.022);
  brace(gold,11.325,.775,16.523,1.687,.034,.027);
  for(const dx of [-.561,.561]){
    const u=mid+dx,v=1.269+.174*dx;
    disk(black,u,v,.033,.165,12);
    disk(gold,u,v,.036,.109,10);
    disk(iron,u,v,.04,.055,8);
  }
  // A glazed ochre car with stepped windows over the cable.
  const car=(material,y,h,w,d)=>{
    const pt=(s,t)=>[mid+s*w,y+s*w*.173+t*h,d];
    patch(material,[pt(-1,0),pt(1,0),pt(1,1),pt(-1,1)]);
  };
  car(black,1.315,.728,.993,.046);
  car(gold,1.379,.595,.933,.049);
  car(cream,1.954,.069,1.047,.052);
  for(let i=-2;i<=2;i++){
    const u=mid+i*.353,v=1.737+i*.061;
    rect(blue,u,v,.053,.287,.315);
    rect("glint",u-.02,v+.064,.057,.211,.104);
    rect(cream,u,v-.178,.058,.286,.025);
  }
  disk(red,15.923,1.923,.045,.349,12);
  rect(cream,15.923,1.923,.052,.478,.108);
  stairSeal(p,11.973,1.734,.038,.532);
  // Fine mortar lines continue through the painted car.
  for(let i=0;i<14;i++)rect("granite",11.196+i*.42,1.415,.068,.009,2.011);
  for(let i=0;i<5;i++)rect("granite",mid,.629+i*.402,.069,5.818,.009);
  return m;
}

function clinic(){
  const m=mesh("hoist-clinic"),z=-20.258;
  const p=panel(m,([x,y,d])=>[x,y,z-d],-1);
  // The market wall encloses the rear (+Z) face of each projecting window trim.
  function trim(material,x,y,w,h,d){
    const first=m.faces.length;
    box(m,material,x,y,z,w,h,d);
    m.faces.splice(first+1,1);
  }
  for(const x of [-9.9,-7.1,1.1,3.9]){
    trim("cobalt",x,2.916,1.865,.141,.172);
    trim("cornice",x,4.452,1.893,.143,.196);
    for(const u of [x-.833,x+.833]){
      p.rect("cobalt",u,3.682,.013,.144,1.346);
      for(let i=0;i<5;i++)p.disk("tileWhite",u,3.184+i*.23,.019,.038,4);
    }
  }
  for(const x of [-8.51,2.487]){
    stairSeal(p,x,3.626,.022,.538);
    p.rect("cobalt",x,2.426,.006,4.635,.111);
    p.rect("cobalt",x,.202,.006,4.635,.114);
  }
  paintSwitchback(m);
  return m;
}

// The service bay is recessed into the existing solid terrace wall. The
// stopped carriage is seen through a locked grille, away from the stair lane.
function serviceBay(){
  const m=mesh("hoist-bay"),mid=21.27;
  const p=panel(m,([u,y,d])=>[u+mid,y,-d],-1);
  const {rect,brace,disk,band}=p;
  rect("basalt",0,1.75,.009,8.24,3.488);
  rect("darkWood",0,1.642,.013,5.317,3.172);
  rect(black,0,1.637,.018,4.896,3.017);
  for(const s of [-1,1]){
    const x=2.218*s;
    rect(steel,x,1.603,.022,.11,2.923);
    rect(brass,x+.113*s,1.593,.023,.064,2.846);
    for(let i=0;i<5;i++)rect(silver,x,.457+i*.556,.026,.117,.039);
  }

  // A blue cabin with brass muntins is stranded above the lower landing.
  rect("green",0,1.786,.024,4.156,1.923);
  rect(gold,0,1.897,.026,3.968,1.432);
  for(let i=-2;i<=2;i++){
    const u=i*.762;
    rect(blue,u,2.154,.028,.679,.792);
    rect("glass",u,2.196,.032,.589,.643);
    rect("glint",u,2.325,.036,.533,.221);
    rect(blue,u,2.198,.04,.658,.05);
    rect(brass,u,1.474,.029,.643,.376);
    rect(gold,u,1.474,.034,.546,.271);
  }
  rect(cream,0,2.682,.03,4.264,.112);
  for(const u of [-1.25,1.25]){
    disk(black,u,.848,.035,.271,12);
    band(steel,u,.848,.161,.228,.04,.036,12);
    disk(brass,u,.848,.042,.07,8);
    for(const h of [.32,.46])rect(steel,u,h,.027,.967,.058);
    rect("flLamp",u,2.915,.031,.326,.077);
  }

  // Hinged diamonds, pivot caps and a crossbar keep the entrance closed.
  for(let i=0;i<7;i++){
    const x=-2.038+i*.582;
    rect(iron,x,1.625,.047,.082,2.869);
    for(let j=0;j<3;j++){
      const y=.209+j*.941;
      brace(black,x,y,x+.582,y+.941,.047,.05);
      brace("iron",x+.582,y,x,y+.941,.052,.053);
      disk(silver,x+.291,y+.471,.057,.042,6);
    }
  }
  rect(iron,2.036,1.625,.047,.082,2.869);
  for(const y of [.178,3.061])rect("iron",0,y,.056,4.552,.104);
  rect(black,0,1.452,.058,4.417,.218);
  for(let i=0;i<13;i++){
    const x=-2.057+i*.327;
    brace(gold,x,1.379,x+.107,1.518,.101,.061);
  }
  disk(red,0,1.458,.064,.349,16);
  rect(cream,0,1.458,.068,.482,.101);
  for(const s of [-1,1]){
    const u=3.262*s;
    rect(blue,u,1.657,.016,1.083,3.18);
    for(let j=0;j<2;j++){
      rect(black,u,.651+j*1.919,.021,.783,.811);
      for(let k=0;k<6;k++)rect(steel,u,.359+j*1.919+k*.114,.026,.725,.061);
    }
    for(const v of [-.444,.444]){
      rect(brass,u+v,1.487,.036,.063,2.794);
      for(const y of [.447,1.145,1.985,2.521])rect(silver,u+v,y,.043,.115,.045);
    }
    stairSeal(p,u,1.564,.043,.394);
  }
  rect("paleStone",0,3.412,.037,8.391,.117);
  return m;
}

export function withCableClinic(city){
  const mural=incline(),hall=clinic(),bay=serviceBay(),parcel=hangingParcel();
  // The bay and stair mural run along the same terrace. Keep them adjacent in the vertex ranges.
  return {...city,fitReceiver,fitClinic,materials:{...city.materials,...pigments,...tilePaint,...linePaint},
    meshes:[...city.meshes,mural,hall,bay,parcel],instances:[...city.instances,
      instance(bay.id,16.5,0,0,-Math.PI/2),instance(mural.id,16.855,0,0,-Math.PI/2),instance(hall.id,0,0,0),instance(parcel.id,0,0,0)]};
}
