// Cape Town sailmaker's home. Original measured furnishings by UX/UI 05.
import layout from "../../maps/cape-town.json" with {type:"json"};
import {box, face, instance, mesh, strut} from "../../depot/geometry.js";

const kitchenFloor = 3.2;
const loftFloor = 5.65;
const fittings = new Map(layout.blocks.map(block => [block.id, block]));
const colours = {
  oak:"#986a45", honey:"#b68c5e", plank:"#a77b51", cut:"#c6a57a", darkWood:"#684b39",
  iron:"#343d3c", rim:"#5a6863", brass:"#c4a16a", copper:"#b76d46",
  enamel:"#e4dfc9", teal:"#457b7b", clay:"#b76b50", plum:"#784b4d",
  linen:"#d8c39c", fold:"#bba782", selvedge:"#657d88", stitch:"#7b684b",
  patch:"#b99b70", thread:"#d9b56f", orange:"#cd843b", shade:"#847361"
};
const material = name => "sailmaker-" + name;
const materials = Object.fromEntries(Object.entries(colours).map(([name,color]) => [material(name),{color}]));

function timberFrame(model, id, floor, topDepth) {
  const {x,z,w,d,h} = fittings.get("sailmaker-" + id);
  const boardCount = Math.max(1,Math.round(d/.19));
  const boardWidth = d/boardCount;
  for (let i=0;i<boardCount;i++) {
    box(model,material(i%2===0?"plank":"honey"),x,h-topDepth/2,z-d/2+boardWidth*(i+.5),w,topDepth,boardWidth-.006);
  }
  const legHeight = h-topDepth-floor;
  const legWidth = id.startsWith("bench-")?.052:.075;
  for (const side of [-1,1]) {
    const lx=x+side*(w/2-.105);
    for (const end of [-1,1]) {
      const lz=z+end*(d/2-legWidth*.75);
      box(model,material("darkWood"),lx,floor+legHeight/2,lz,legWidth,legHeight,legWidth);
    }
    box(model,material("oak"),lx,h-topDepth-.045,z,legWidth,.09,d);
  }
  box(model,material("oak"),x,h-topDepth-.045,z,w-.15,.09,.055);
  box(model,material("darkWood"),x,floor+legHeight*.32,z,w-.18,.052,.044);
  return {x,z,w,d,h};
}

// A turned profile makes the foot, belly, lip and opening read from above and from the side.
function pottery(model, x, y, z, profile, body, lip=body, sides=12) {
  const ring=(r,h)=>Array.from({length:sides},(_,i)=>{
    const angle=2*Math.PI*i/sides;
    return [x+r*Math.cos(angle),y+h,z+r*Math.sin(angle)];
  });
  let previous=ring(...profile[0]);
  for (let j=1;j<profile.length;j++) {
    const next=ring(...profile[j]);
    for(let i=0;i<sides;i++){
      const n=(i+1)%sides;
      face(model,material(j===profile.length-1?lip:body),[previous[i],next[i],next[n],previous[n]]);
    }
    previous=next;
  }
  face(model,material(lip),previous.slice().reverse());
}

function cup(model,x,y,z) {
  pottery(model,x,y,z,[[.035,0],[.051,.076],[.055,.083],[.044,.083],[.039,.057]],"enamel","teal");
  strut(model,material("teal"),[x+.047,y+.067,z],[x+.082,y+.057,z],.014);
  strut(model,material("teal"),[x+.082,y+.057,z],[x+.078,y+.029,z],.014);
  strut(model,material("teal"),[x+.078,y+.029,z],[x+.044,y+.022,z],.014);
}

function kitchenTable(model) {
  const {x,z,d,h}=timberFrame(model,"table",kitchenFloor,.061);
  for(const name of ["bench-south","bench-north"])timberFrame(model,name,kitchenFloor,.043);
  box(model,material("linen"),x+.11,h+.004,z,.35,.008,d+.013);
  box(model,material("linen"),x+.11,h-.068,z+d/2+.006,.35,.142,.01);
  for(const dx of [-.13,-.106,.106,.13]){
    box(model,material("clay"),x+.11+dx,h+.009,z,.009,.003,d+.014);
    box(model,material("clay"),x+.11+dx,h-.068,z+d/2+.012,.009,.141,.003);
  }
  for(const side of [-1,1]){
    pottery(model,x-.29,h+.004,z+side*.157,[[.061,0],[.104,.014],[.108,.02],[.09,.02],[.066,.012]],"teal","enamel");
  }
  cup(model,x+.48,h+.003,z-.12);
  cup(model,x-.51,h+.003,z+.035);
  pottery(model,x+.12,h+.011,z+.045,[[.07,0],[.135,.072],[.13,.083],[.109,.073],[.081,.036]],"clay","enamel");
  for(const [dx,dz] of [[-.05,-.024],[.049,-.02],[.002,.046]]){
    pottery(model,x+.12+dx,h+.069,z+.045+dz,[[.018,0],[.047,.032],[.038,.056],[.017,.069]],"orange");
  }
}

function galleyStove(model) {
  const {x,z,w,d,h}=fittings.get("sailmaker-stove");
  const front=z-d/2;
  for(const dx of [-.27,.27])for(const dz of [-.21,.21]){
    box(model,material("iron"),x+dx,kitchenFloor+.096,z+dz,.083,.192,.083);
  }
  box(model,material("teal"),x,kitchenFloor+.50,z,w-.065,.69,d-.055);
  box(model,material("rim"),x,h-.102,z,w,.204,d);
  box(model,material("iron"),x,kitchenFloor+.52,front+.006,.53,.40,.045);
  box(model,material("rim"),x,kitchenFloor+.51,front-.023,.415,.275,.029);
  box(model,material("brass"),x+.103,kitchenFloor+.61,front-.054,.18,.027,.044);
  for(const dx of [-.11,-.055,0,.055,.11])box(model,material("iron"),x+dx,kitchenFloor+.44,front-.039,.023,.059,.008);
  pottery(model,x-.14,h,z-.054,[[.132,0],[.141,.017],[.122,.023]],"iron");
  pottery(model,x-.14,h+.023,z-.054,[[.081,0],[.112,.041],[.10,.111],[.067,.147],[.048,.157]],"copper","brass");
  for(const side of [-1,1])strut(model,material("iron"),[x-.14+side*.082,h+.12,z-.054],[x-.14+side*.054,h+.226,z-.054],.015);
  strut(model,material("darkWood"),[x-.197,h+.226,z-.054],[x-.083,h+.226,z-.054],.021);
  strut(model,material("copper"),[x-.23,h+.094,z-.052],[x-.299,h+.167,z-.054],.035);
  pottery(model,x+.18,h,z+.14,[[.067,0],[.067,.53]],"iron","rim");
  strut(model,material("rim"),[x+.18,h+.50,z+.14],[x+.18,h+.62,z+.35],.112);
}

function pantryShelf(model) {
  const x=19.98,z=14.49,y=4.66;
  box(model,material("honey"),x,y,z,1.64,.055,.22);
  for(const dx of [-.61,.61]){
    strut(model,material("darkWood"),[x+dx,y-.24,z-.12],[x+dx,y-.035,z+.092],.05);
  }
  for(const [dx,height,tone] of [[-.6,.25,"enamel"],[-.39,.19,"teal"],[-.19,.22,"clay"]]){
    pottery(model,x+dx,y+.028,z,[[.059,0],[.075,.026],[.072,height-.032],[.061,height-.026],[.064,height]],tone,"darkWood");
  }
  pottery(model,x+.41,y+.028,z,[[.064,0],[.100,.047],[.108,.149],[.053,.222],[.05,.266],[.06,.275]],"teal","enamel");
  cup(model,x+.12,y+.028,z+.01);
}

function spool(model,x,y,z,tone,radius=.061,height=.124) {
  pottery(model,x,y,z,[[radius,0],[radius,.014],[radius*.79,.017],[radius*.79,height-.018],[radius,height-.014],[radius,height]],"cut");
  for(let i=0;i<5;i++){
    const bottom=y+.016+i*(height-.033)/5;
    pottery(model,x,bottom,z,[[radius*.82,0],[radius*.86,.01],[radius*.81,(height-.033)/5]],tone);
  }
}

function sailLoft(model) {
  const {x,z,w,d,h}=timberFrame(model,"workbench",loftFloor,.055);
  // The sail is flaked across the bench. The hanging corners stay inside its footprint.
  const strips=[
    [-.48,-.285,.06,.013],[-.32,-.28,.21,.045],[-.14,-.29,.27,.01],
    [.075,-.28,.32,.062],[.29,-.265,.31,.020],[.50,-.22,.275,.046]
  ];
  for(let i=1;i<strips.length;i++){
    const [a,l0,r0,y0]=strips[i-1],[b,l1,r1,y1]=strips[i];
    face(model,material(i%2?"linen":"fold"),[[x+l0,h+y0,z+a],[x+l1,h+y1,z+b],[x+r1,h+y1,z+b],[x+r0,h+y0,z+a]]);
    strut(model,material("selvedge"),[x+r0-.013,h+y0+.004,z+a],[x+r1-.013,h+y1+.004,z+b],.013);
  }
  face(model,material("patch"),[[x-.19,h+.079,z+.03],[x-.03,h+.079,z+.19],[x+.14,h+.079,z+.03]]);
  for(let i=0;i<5;i++)strut(model,material("stitch"),[x-.167+i*.056,h+.085,z+.045],[x-.148+i*.056,h+.085,z+.045],.006);
  spool(model,x-.19,h+.001,z-d/2+.068,"thread");
  spool(model,x-.034,h+.001,z-d/2+.072,"selvedge",.047,.097);
  strut(model,material("brass"),[x+w/2-.049,h+.032,z-.46],[x+w/2-.076,h+.032,z-.22],.016);

  // An unfinished sail corner hangs on the north wall. Its reinforced eye,
  // broad hem and radial patches can be read from the stair landing.
  const wallZ=19.615;
  const corner=[19.60,6.43,wallZ-.066],head=[19.58,7.48,wallZ],clew=[21.04,7.45,wallZ];
  const mid=[20.07,7.15,wallZ-.052];
  for(const [tone,vertices] of [
    ["linen",[corner,mid,head]],["fold",[corner,clew,mid]],["enamel",[head,mid,clew]]
  ]){face(model,material(tone),vertices);face(model,material(tone),vertices.slice().reverse());}
  strut(model,material("cut"),[19.46,7.54,wallZ],[21.14,7.54,wallZ],.043);
  for(const end of [head,clew]){
    strut(model,material("selvedge"),corner,end,.027);
    strut(model,material("darkWood"),end,[end[0],7.54,wallZ],.021);
  }
  const loop=[19.638,6.546,wallZ-.086];
  for(let i=0;i<10;i++){
    const point=j=>[loop[0]+.047*Math.cos(j*Math.PI/5),loop[1]+.047*Math.sin(j*Math.PI/5),loop[2]];
    strut(model,material("brass"),point(i),point(i+1),.012);
  }
}

export function applySailmakerFurnishings(scene) {
  const kitchen=mesh("sailmakers-family-kitchen");
  const loft=mesh("sailmakers-repair-loft");
  kitchenTable(kitchen);
  galleyStove(kitchen);
  pantryShelf(kitchen);
  sailLoft(loft);
  return {...scene, materials:{...scene.materials,...materials},
    meshes:[...scene.meshes,kitchen,loft],
    instances:[...scene.instances,instance(kitchen.id,0,0,0),instance(loft.id,0,0,0)]};
}
