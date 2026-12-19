import {fitShields,repairMaterials,withBoardingMarks} from "./boarding.js";
import {box, mesh, strut} from "./geometry.js";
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

// The tool drawers face one another across the east aisle. Keep the enamel
// within the existing lip, below the louvres and behind the handles.
function signalLockers(scene){
  const meshes=[...scene.meshes],instances=[...scene.instances];
  for(const base of scene.instances){
    if(base.mesh!=="service-bench" || base.position[0]<0)continue;
    const crew=base.position[2]<0, sign=crew?1:-1;
    const m=mesh(crew?"crew-pennant":"sorting-camera");
    const p=panel(m,([x,y,z])=>[-sign*x,y,sign*z],sign);
    for(const x of [-.98,0,.98]){
      p.rect(ink,x,.623,.774,.838,.602);
      p.rect(crew?gold:steel,x,.623,.776,.807,.572);
      p.rect(crew?rim:iron,x,.623,.778,.772,.537);
      for(const s of [-1,1])p.disk(ink,x+s*.35,.855,.78,.017,6);
    }
    if(crew)signalLamp(p);
    else inspectionEye(p);
    pennant(p,crew);
    branchPlate(p,crew);
    meshes.push(m);
    instances.push({...base,mesh:m.id});
  }
  return {...scene,meshes,instances};
}

// A brass carrying loop and wire guard surround the signalman's oil lamp.
function signalLamp(p){
  const x=-.98;
  p.band(brass,x,.759,.105,.082,.78,.783,16);
  p.rect(ink,x,.59,.782,.345,.316);
  p.rect("tramRed",x,.58,.784,.292,.242);
  p.rect(amber,x,.58,.786,.239,.208);
  p.patch(cream,[[x-.059,.512,.788],[x+.064,.512,.788],[x+.041,.619,.788],[x-.012,.671,.788],[x-.046,.585,.788]]);
  for(const s of [-1,1]){
    p.brace(brass,x+s*.189,.45,x+s*.148,.714,.027,.789);
    p.brace(ink,x+s*.138,.476,x-s*.134,.686,.016,.79);
  }
  for(const y of [.444,.704])p.rect(brass,x,y,.792,.41,.047);
  p.rect(ink,x,.757,.79,.241,.06);
  p.rect(gold,x,.764,.792,.169,.014);
}

function inspectionEye(p){
  const x=-.98,y=.621;
  p.disk(ink,x,y,.781,.238,20);
  p.disk(steel,x,y,.783,.201,20);
  p.disk("flGlow",x,y,.785,.16,16);
  p.disk(ink,x,y,.787,.112,16);
  p.disk(cream,x-.054,y+.064,.789,.027,8);
  for(const s of [-1,1]){
    p.rect("flGlow",x+s*.269,y,.789,.038,.115);
    p.rect(ink,x+s*.267,y+.113,.787,.087,.032);
  }
}

function pennant(p,crew){
  // The original release signal is a swallowtail with a repaired upper tip.
  // The camera reads the two halves of its silhouette as separate objects.
  const cloth=crew?red:steel, trim=crew?cream:"flGlow";
  p.brace(ink,-.289,.403,-.289,.828,.058,.781);
  p.brace(brass,-.29,.402,-.29,.827,.031,.784);
  p.disk(gold,-.29,.839,.786,.035,8);
  p.patch(cloth,[[-.262,.667,.785],[.148,.65,.785],[.329,.799,.785],[-.262,.817,.785]]);
  p.patch(cloth,[[-.262,.491,.785],[.317,.482,.785],[.148,.65,.785],[-.262,.667,.785]]);
  for(const x of [-.169,-.08])p.brace(trim,x,.495,x,.809,.037,.787);
  if(crew){
    p.patch("tramRed",[[.09,.699,.788],[.202,.692,.788],[.331,.799,.788],[.102,.803,.788]]);
    for(const x of [.116,.155,.194])p.brace(cream,x,.667,x-.008,.726,.012,.791);
    for(const y of [.536,.761])p.rect(gold,-.269,y,.789,.082,.035);
  }else{
    p.rect(ink,.02,.66,.789,.69,.044);
    p.rect("flGlow",.02,.66,.792,.704,.015);
    for(const s of [-1,1])p.rect("flLamp",.301,.65+s*.106,.793,.038,.042);
  }
}

function branchPlate(p,crew){
  const x=.98;
  p.rect(ink,x,.619,.781,.635,.432);
  rails(p,x,.607,.783,.31);
  if(crew){
    p.disk(amber,x,.772,.789,.052,12);
    p.brace(cream,x-.263,.745,x-.215,.745,.018,.788);
    p.brace(cream,x+.263,.745,x+.215,.745,.018,.788);
  }else{
    for(const s of [-1,1])p.brace(red,x-.213,.616+s*.166,x+.213,.616-s*.166,.049,.791);
  }
}

export function withSemaphore(scene){
  return withBoardingMarks({...signalLockers(scene),fitSemaphore,materials:{...scene.materials,...colours,...repairMaterials}});
}
