import {fitShields,repairMaterials,withBoardingMarks} from "./boarding.js";
import {box, strut} from "./geometry.js";
import {panel} from "./panel.js";

const brass="foBrass",ink="foInk",cream="foIvory",steel="flSteel",iron="flIron";
const gold="semRails",amber="semLock",tape="semTape",red="semArm",rim="semClock";
const colours={
  [gold]:{color:"#ffcc42"},[amber]:{color:"#ff9024"},[tape]:{color:"#ffba26"},
  [red]:{color:"#f13e23"},[rim]:{color:"#146864"}
};

// These three fittings are drawn in metres on the existing collision boxes.
// Local +X runs along the track, which is world -Z after the quarter turn.
function sidePanel(models,id,side,w,h,d){
  const model=models.find(m=>m.id===id);
  return panel(model,([x,y,z])=>[x/w,y/h,side*z/d],side);
}

function rails(p,x,y,z,r){
  for(const s of [-1,1]){
    p.brace(gold,x+s*.69*r,y-.51*r,x+s*.28*r,y+.51*r,.225*r,z);
  }
  for(const t of [-.29,.08,.4]){
    const u=(.47-.4*t)*r;
    p.rect(gold,x,y+t*r,z+.001,u*2,.092*r);
  }
}

function cab(p){
  // The hand-painted destination board hangs on the middle window.
  const x=-.17,y=1.055;
  for(const s of [-1,1])p.brace(brass,x+s*.137,y+.122,x+s*.187,1.341,.017,.39);
  p.rect(brass,x,y,.392,.455,.298);
  p.rect(ink,x,y,.394,.427,.265);
  rails(p,x,y-.022,.396,.172);
  p.rect(cream,x,y+.073,.399,.178,.071);
  for(const s of [-1,1])p.rect(ink,x+.04*s,y+.083,.401,.055,.031);
  for(const s of [-1,1])p.disk(cream,x+s*.189,y+.093,.398,.014,6);
  // A paper transfer folded over the lower corner of the back pane.
  p.rect(cream,-.666,1.027,.391,.244,.241);
  p.rect("foOxide",-.666,1.098,.393,.244,.037);
  for(const k of [0,1,2])p.rect(ink,-.683,1.045-.04*k,.394,.152-k*.023,.011);
  p.patch(brass,[[-.615,.907,.395],[-.544,.907,.395],[-.544,.978,.395]]);
}

function interlock(p,side){
  // The smashed leads run down from the two ferrules. The sensor is still
  // scanning on the service side. Only the face by the ramp was taped over.
  const x=.151*2.4,y=.69*1.85;
  p.band(brass,x,y,.215,.191,.441,.443,16);
  for(let i=0;i<4;i++){
    const a=(i+.5)*Math.PI/2;
    p.disk(ink,x+.202*Math.cos(a),y+.202*Math.sin(a),.445,.021,6);
  }
  if(side<0){
    p.brace(tape,x-.307,y-.173,x+.3,y+.193,.142,.451);
    for(const s of [-1,1]){
      p.brace(ink,x+s*.218-.026,y+s*.134+.043,x+s*.218+.026,y+s*.134-.043,.02,.454);
      p.brace(cream,x+s*.155-.032,y+s*.098+.055,x+s*.155+.032,y+s*.098-.055,.012,.454);
    }
  }else{
    p.band("flGlow",x,y,.13,.109,.447,.447,16);
    p.disk(cream,x-.047,y+.057,.449,.019,8);
  }
  for(const u of [.082,.258]){
    const a=u*2.4;
    p.brace("flCopper",a,.386,a-.006,.316,.025,.449);
    p.brace("flCopper",a,.386,a+.042,.333,.018,.449);
  }
}

function lock(p){
  // The claw keeps the siding locked. The same bright stop interrupts the
  // branch on the original live diagram immediately below it.
  const x=.162*2.45,y=1.114;
  for(const s of [-1,1]){
    p.brace(ink,x+s*.103,y,x+s*.103,y+.181,.079,.429);
    p.brace(steel,x+s*.103,y+.065,x+s*.103,y+.181,.046,.431);
    p.brace(steel,x+s*.103,y+.175,x+s*.055,y+.227,.065,.431);
  }
  p.rect(steel,x,y+.224,.432,.125,.064);
  p.rect(ink,x,y,.434,.421,.267);
  p.rect(amber,x,y,.437,.372,.226);
  p.rect("flLamp",x,y+.083,.44,.368,.029);
  p.disk(ink,x,y+.019,.441,.045,10);
  p.rect(ink,x,y-.033,.442,.036,.072);
  for(const s of [-1,1])p.rect(brass,x+s*.143,y,.441,.015,.153);
}

function departure(m){
  // A mechanical repeater under the clock points toward the evacuation van.
  // Its lowest bracket is above both the deck and the moving player.
  const at=t=>[-.81-1.89*t,3.82+1.28*t,0];
  strut(m,iron,[-.81,3.82,0],[0,4.265,0],.21,.316);
  m.faces.pop(); // The back of the bracket is inside the drum and pivot.
  strut(m,steel,[-.81,3.82,0],[-.81,4.789,0],.168,.311);
  m.faces.splice(m.faces.length-4,1); // The inward face meets the pivot and clock drum.
  strut(m,red,at(.02),at(1),.326,.267);
  for(const [t,mat] of [[.63,cream],[.9,gold]])strut(m,mat,at(t),at(t+.098),.34,.281);
  strut(m,iron,at(.71),[-.801,4.059,0],.047);
  box(m,iron,-.81,3.82,0,.415,.411,.438);
  for(const s of [-1,1]){
    const p=panel(m,([x,y,z])=>[x,y,s*z],s);
    p.disk(brass,-.81,3.82,.222,.193,12);
    p.disk(ink,-.81,3.82,.226,.144,12);
    p.disk("flSignal",-.81,3.82,.23,.09,10);
    p.band(rim,0,4.738,.978,.902,.252,.26,32);
    for(let j=0;j<12;j++){
      const a=j*Math.PI/6;
      p.disk(brass,.942*Math.cos(a),4.738+.942*Math.sin(a),.263,.027,6);
    }
    // A small enamel badge between the two lower hour marks. Leave room
    // for the stopped second hand and the crack in the original glass.
    p.rect(ink,.359,4.39,.274,.404,.215);
    rails(p,.359,4.39,.278,.173);
  }
}

function fitSemaphore(m,models){
  const foundry=models.find(model=>model.id==="frontline-foundry");
  // Keep the two lock plates together ahead of the siding cabinet body.
  const cabinet=foundry.faces.splice(0);
  for(const side of [-1,1]){
    cab(sidePanel(models,"frontline-salvage",side,2.1,1.45,.95));
    interlock(sidePanel(models,"frontline-screen-5",side,2.4,1.85,.95),side);
    lock(sidePanel(models,"frontline-foundry",side,2.45,1.9,.95));
  }
  foundry.faces.push(...cabinet);
  fitShields(models);
  departure(m);
}

export function withSemaphore(scene){
  return withBoardingMarks({...scene,fitSemaphore,materials:{...scene.materials,...colours,...repairMaterials}});
}
