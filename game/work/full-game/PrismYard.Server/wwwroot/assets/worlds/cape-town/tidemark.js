import {box,face,instance,mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const ink="tmInk",sea="tmSea",reef="tmReef",blue="tmBlue",foam="tmFoam",
  sun="tmSun",light="tmLight",rust="tmRust",red="tmRed",clay="tmClay",
  peach="tmPeach",gold="tmGold",night="tmNight";
const colours={
  [ink]:"#081d30",[sea]:"#074b63",[reef]:"#068f9d",[blue]:"#45d2d9",
  [foam]:"#c3ffed",[sun]:"#ffbf39",[light]:"#fff1bd",[gold]:"#df882b",
  [rust]:"#972f25",[red]:"#ee5037",[clay]:"#b55635",[peach]:"#ffab64",
  [night]:"#12112b"
};

// The painter works in metres along each wall. Separate the paint layers
// by a fraction of a millimetre, keeping the fixing edges behind the trim.
function paint(m,x,y,z,nx,nz,step=.00075){
  return panel(m,([u,v,d])=>[x-nz*u+nx*d*step,y+v,z+nx*u+nz*d*step],-1);
}

function frame(p,w,h,colour){
  p.rect(ink,0,0,0,w,h);
  p.rect(colour,0,0,1,w-.082,h-.082);
  p.rect(sea,0,0,2,w-.151,h-.151);
  for(const sx of [-1,1])for(const sy of [-1,1]){
    const x=sx*(w/2-.138),y=sy*(h/2-.138);
    p.disk(ink,x,y,3,.046,8);
    p.disk(light,x,y,4,.021,6);
  }
}

function drop(p,x,y,r,d){
  p.patch(foam,[[x-r,y,d],[x,y+2.15*r,d],[x+r,y,d]]);
  p.disk(foam,x,y,d,r,12);
  p.disk(blue,x+.1*r,y-.08*r,d+1,r*.72,10);
  p.disk(light,x-.25*r,y+.12*r,d+2,r*.24,7);
}

// Reproduce the asymmetric sails stitched onto the three existing sacks.
function sails(p,x,y,r,d){
  const at=(u,v)=>[x+u*r,y+v*r,d];
  p.patch(light,[at(-.46,-.21),at(-.064,.43),at(-.064,-.21)]);
  p.patch(light,[at(.063,-.21),at(.063,.262),at(.46,-.21)]);
  p.rect(sun,x,y-r*.299,d,.9*r,.062*r);
}

function waves(p,w,y){
  for(let i=0;i<3;i++){
    const top=y-.158*i;
    for(let j=-4;j<4;j++){
      const x=j*w/8,dy=(j%2===0?.066:-.066);
      p.brace([reef,blue,reef][i],x,top+dy,x+w/8,top-dy,.054,4+i);
    }
  }
}

// A sailmaker tipping a water jug into a neighbour's bowl. The three
// enamel drops form the tally the scanner never received.
function pour(p){
  frame(p,5.98,3.42,sun);
  const poly=(mat,d,...points)=>p.patch(mat,points.map(([x,y])=>[x,y,d]));
  p.disk(sun,-1.59,.46,3,1.029,40);
  p.disk(gold,-1.59,.46,4,.869,36);
  for(let j=0;j<5;j++){
    p.rect(reef,1.65,.42+j*.225,3,1.78-j*.19,.038);
  }
  waves(p,5.49,-1.047);
  // Jacket, collar, neck and head in profile.
  poly(ink,7,[-2.79,-1.58],[-2.63,-.53],[-2.09,-.12],[-1.34,-.19],[-.68,-1.58]);
  poly(blue,8,[-2.7,-1.58],[-2.55,-.61],[-2.16,-.26],[-1.77,-.62],[-1.46,-1.58]);
  poly(reef,9,[-2.72,-1.58],[-2.43,-.88],[-2.18,-.7],[-1.87,-1.58]);
  poly(clay,9,[-2.14,-.16],[-1.97,.45],[-1.46,.26],[-1.61,-.67]);
  poly(peach,10,[-1.96,.71],[-1.38,.78],[-1.22,.48],[-1.26,.11],[-1.38,-.03],[-1.83,.15]);
  poly(peach,10,[-1.35,.59],[-1.1,.32],[-1.32,.27]);
  poly(clay,11,[-1.81,.27],[-1.3,.08],[-1.39,-.045],[-1.66,.03]);
  p.brace(ink,-1.54,.49,-1.32,.46,.049,12);
  p.disk(ink,-1.39,.394,12,.034,8);
  p.brace(rust,-1.39,.174,-1.235,.157,.029,12);
  p.disk(ink,-2.117,.467,11,.285,16);
  p.disk(peach,-1.877,.357,12,.153,12);
  p.disk(clay,-1.884,.353,13,.08,10);
  poly(red,13,[-2.36,.6],[-2.28,1.014],[-1.8,1.254],[-1.368,1.061],[-1.244,.742],[-1.975,.501]);
  poly(rust,14,[-2.36,.6],[-1.8,1.254],[-1.945,.5]);
  p.brace(light,-2.232,.592,-1.307,.843,.086,15);
  p.disk(red,-2.344,.622,16,.187,12);
  poly(red,15,[-2.35,.68],[-2.8,.94],[-2.786,.711],[-2.38,.526]);
  poly(rust,15,[-2.34,.53],[-2.75,.44],[-2.8,.23],[-2.45,.35]);
  p.brace(light,-2.132,-.22,-1.62,-.722,.101,14);
  p.brace(light,-1.62,-.722,-1.54,-.38,.09,14);
  // The jug and bent handle, with the same two sails as the load.
  p.band(sun,-.638,.675,.254,.333,7,7,20);
  poly(ink,8,[-.591,.955],[.13,1.482],[.606,.939],[.441,.417],[-.38,.106]);
  poly(reef,9,[-.536,.933],[.124,1.404],[.512,.908],[.385,.466],[-.32,.178]);
  poly(ink,10,[.27,1.23],[.93,.902],[.811,.6],[.32,.558]);
  poly(blue,11,[.265,1.139],[.861,.888],[.785,.695],[.447,.729]);
  p.brace(sun,.941,.969,.792,.578,.092,12);
  p.disk(sea,-.01,.794,11,.378,20);
  sails(p,-.01,.752,.67,12);
  // Sleeve and curled fingers around the handle.
  p.brace(ink,-2.253,-.95,-1.316,-1.211,.627,15);
  p.brace(blue,-2.23,-.922,-1.317,-1.16,.451,16);
  p.brace(ink,-1.44,-1.24,-.885,.372,.505,17);
  p.brace(clay,-1.44,-1.223,-.885,.357,.386,18);
  p.brace(peach,-1.34,-1.058,-.839,.33,.216,19);
  p.brace(light,-1.319,-.047,-.8,-.218,.147,20);
  p.disk(peach,-.88,.434,19,.203,16);
  for(let i=0;i<3;i++){
    p.brace(peach,-1.036,.567-i*.097,-.762,.667-i*.097,.079,20);
  }
  for(const [x,y] of [[.866,.389],[.765,.041],[.913,-.291]])drop(p,x,y,.089,14);
  // A second hand and the shared bowl.
  poly(clay,8,[1.171,-1.15],[1.48,-.892],[2.797,-.56],[2.794,-1.228],[1.563,-1.509]);
  poly(peach,9,[.441,-1.109],[.489,-.952],[1.666,-.936],[1.426,-1.315],[1.045,-1.309]);
  p.brace(peach,1.185,-1.148,1.808,-.682,.196,11);
  p.brace(ink,2.06,-1.346,1.863,-.729,.198,12);
  p.brace(red,2.078,-1.309,1.897,-.744,.1,13);
  poly(ink,12,[.087,-.51],[1.582,-.51],[1.242,-1.101],[.412,-1.101]);
  poly(red,13,[.214,-.605],[1.451,-.605],[1.195,-1.009],[.472,-1.009]);
  p.rect(sun,.837,-.578,14,1.574,.113);
  p.rect(foam,.837,-.506,15,1.369,.046);
  p.brace(light,.463,-.789,1.198,-.789,.056,15);
}

// The patrol eye sees sails above the waterline. Below, three blue jars
// travel inside the hull. A cutaway in the paint reveals the cargo.
function skiff(p){
  frame(p,5.52,4.27,light);
  const poly=(mat,d,...pts)=>p.patch(mat,pts.map(([x,y])=>[x,y,d]));
  p.disk(gold,-1.497,1.08,3,.773,32);
  p.disk(sun,-1.497,1.08,4,.666,28);
  poly(reef,5,[-2.611,-.355],[-1.86,.571],[-.94,-.355]);
  poly(ink,6,[-2.611,-.355],[-2.611,.468],[-1.454,-.355]);
  for(let i=0;i<3;i++)p.rect(reef,1.793,.824-.32*i,4,1.306,.041);
  waves(p,5.174,-1.454);
  poly(blue,7,[-2.607,-.348],[2.607,-.348],[2.607,-.603],[-2.607,-.603]);
  poly(red,8,[-2.235,-.24],[2.318,-.24],[1.648,-1.266],[-1.596,-1.266]);
  poly(ink,9,[-1.893,-.466],[1.932,-.466],[1.51,-1.126],[-1.452,-1.126]);
  p.brace(ink,-.197,-.222,-.197,1.684,.093,9);
  p.patch(red,[[-.163,1.69,11],[.499,1.523,11],[-.163,1.328,11]]);
  sails(p,-.197,.408,2.312,10);
  p.brace(light,-2.32,-.343,2.39,-.343,.094,13);
  for(let i=-1;i<=1;i++){
    const x=.869*i;
    p.rect(reef,x,-.804,11,.568,.431);
    p.rect(blue,x,-.806,12,.412,.429);
    p.rect(gold,x,-.553,12,.32,.069);
    drop(p,x,-.826,.096,13);
  }
  // Angular machine iris and its inspection beam.
  poly(rust,6,[1.653,1.114],[1.422,.982],[.36,.366],[.69,-.118]);
  p.brace(red,1.648,1.233,.513,.187,.05,7);
  p.brace(ink,1.599,1.565,2.573,1.565,.27,7);
  p.rect(ink,1.635,1.361,8,1.309,.724);
  for(const k of [-1,1]){
    p.brace(gold,1.634+k*.536,1.267,1.634+k*.536,1.652,.071,9);
    p.brace(blue,1.634+k*.41,1.677,1.634+k*.58,1.677,.049,9);
  }
  p.disk(red,1.635,1.355,9,.385,12);
  p.disk(night,1.635,1.355,10,.295,12);
  p.disk(red,1.635,1.355,11,.185,12);
  p.disk(light,1.57,1.43,12,.069,9);
}

function sideMark(p,s){
  frame(p,4.211,.975,gold);
  for(const k of [-1,1]){
    sails(p,.997*k,-.026,.824,4);
    for(const y of [-1,1])for(let i=-2;i<=2;i++)
      p.rect(light,k*.997+i*.164,y*.338,4,.114,.023);
    for(const y of [-1,1])
      p.brace(sun,1.688*k-.116*s,y*.245,1.688*k+.116*s,0,.09,5);
  }
  p.disk(ink,0,0,4,.38,18);
  drop(p,0,-.083,.183,5);
}

// Close the sea beyond the ends of the three near-water meshes. Share
// their existing wave finish. Split the surface so the software renderer
// can clip its near tiles without losing the whole stretch of water.
function basin(){
  const m=mesh("spindle-basin");
  m.decoration=true;
  const water=(x0,z0,x1,z1,y)=>{
    const nx=Math.ceil((x1-x0)/23),nz=Math.ceil((z1-z0)/23);
    const at=(i,j)=>[x0+(x1-x0)*i/nx,y,z0+(z1-z0)*j/nz];
    for(let i=0;i<nx;i++)for(let j=0;j<nz;j++)
      face(m,"capeArt-tidalWater",[at(i,j),at(i,j+1),at(i+1,j+1),at(i+1,j)]);
  };
  water(35.97,-122,138,48,-.416);
  water(35.97,48,138,122,-.78);
  water(-130,-122,35.97,-88,-.416);
  water(-130,-88,-71.9,36,-.416);
  water(-130,35.98,35.97,122,-.78);
  // The gantry and dock sheds stand on the same concrete quay. Its lower
  // course reaches below the water. All of it lies beyond the town limits.
  box(m,"capeArt-wetStone",46,-.556,-50,49,1.11,10.4);
  box(m,"capeArt-quayStone",46,-.078,-50,49.34,.15,10.58);
  for(let x=22;x<70;x+=3.4){
    box(m,"capeArt-dustyIron",x,-.298,-44.618,.276,.858,.297);
    box(m,"capeArt-rail",x,.168,-44.618,.418,.088,.35);
    box(m,"capeArt-oxide",x,-.08,-44.45,.247,.143,.051);
  }
  return m;
}

export function withTidemark(scene,layout){
  const m=mesh("spindle-tidemark"),water=basin();
  m.decoration=true;
  const shop=layout.blocks.find(b=>b.id==="market-east-lower");
  const house=layout.blocks.find(b=>b.id==="slope-house-sunflower");
  // The three rows of waves do not overlap. Lay them at the same depth
  // and reserve wider spacing for the broad frame and backing at distance.
  pour(panel(m,([u,v,d])=>{
    const backing=Math.min(5,d+1)*.0012;
    const relief=Math.max(0,d-6)*.00050;
    return [shop.x+shop.w/2+backing+relief,2.05+v,-4.15+u];
  },-1));
  m.groups={pour:m.faces.length};
  skiff(paint(m,house.x,2.51,house.z-house.d/2-.002,0,-1));
  m.groups.skiff=m.faces.length;
  for(const s of [-1,1]){
    // The arrows on opposite faces both point west, towards the market.
    sideMark(paint(m,19.75,.634,-4.75+s*1.376,0,s,.00047),s);
    m.groups[s<0?"south":"north"]=m.faces.length;
  }
  const finishes=Object.fromEntries(Object.entries(colours).map(([id,color])=>[id,{color}]));
  return {...scene,materials:{...scene.materials,...finishes},meshes:[...scene.meshes,m,water],
    instances:[...scene.instances,instance(m.id,0,0,0),instance(water.id,0,0,0)]};
}
