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

// The west drawers keep the punch, its paper stock, and a ticket for two.
// Across the aisle the reader accepts the stock but files the child separately.
function waybillBench(crew,sign){
  const m=mesh(crew?"waybill-punch":"waybill-reader");
  const p=panel(m,([x,y,z])=>[-sign*x,y,sign*z],sign);
  for(const x of [-.98,0,.98]){
    p.rect(ink,x,.622,.774,.852,.594);
    p.rect(crew?brass:steel,x,.622,.776,.817,.563);
    p.rect(crew?rim:iron,x,.622,.778,.784,.532);
  }
  if(crew){
    const x=-.98;
    // The return spring holds the open jaws above the anvil. The amber
    // inspection bulb shines through a three-slot guard at the far end.
    p.rect(ink,x,.437,.781,.627,.083);
    p.rect(brass,x,.468,.784,.583,.054);
    p.rect(steel,x-.08,.51,.786,.271,.04);
    p.brace(brass,x+.174,.486,x+.173,.674,.072,.786);
    p.brace(brass,x+.159,.652,x-.143,.618,.083,.788);
    p.rect(steel,x-.142,.569,.791,.054,.064);
    p.brace(gold,x+.157,.658,x-.157,.803,.039,.793);
    p.brace(red,x-.151,.799,x-.270,.855,.069,.795);
    p.disk(ink,x+.157,.656,.796,.064,12);
    p.disk(gold,x+.157,.656,.798,.034,10);
    for(let i=0;i<3;i++)p.brace(steel,x+.097,.523+i*.027,x+.147,.545+i*.027,.012,.790);
    p.disk(ink,x+.283,.811,.782,.074,12);
    p.disk(amber,x+.283,.811,.785,.054,12);
    p.rect("flLamp",x+.283,.811,.789,.036,.065);

    for(const [i,a] of [-.61,.59,0].entries()){
      const dx=Math.cos(a),dy=Math.sin(a),d=.780+i*.005;
      const slip=panel(m,([u,v,z])=>[-sign*(u*dx+v*dy),.407-u*dy+v*dx,sign*z],sign);
      const colour=[red,gold,cream][i];
      // The three missing bites in the right stub expose the sheet below.
      slip.rect(colour,-.011,.221,d,.176,.435);
      for(const [lo,hi] of [[.006,.082],[.108,.158],[.184,.235],[.261,.433]])
        slip.rect(colour,.087,(lo+hi)/2,d,.022,hi-lo);
      slip.rect(ink,-.014,.327,d+.001,.141,.018);
      slip.rect(i===0?cream:rim,-.014,.391,d+.002,.124,.062);
      slip.patch(i===2?gold:ink,[[-.049,.221,d+.002],[-.011,.273,d+.002],[.025,.221,d+.002],[-.011,.175,d+.002]]);
    }
    familyTicket(p,.98,.627);
  }else{
    const x=-.98,y=.629;
    p.disk(steel,x,y,.781,.226,16);
    p.disk(ink,x,y,.783,.193,16);
    // Six blades fold around the aperture, each with a trailing steel tip.
    for(let i=0;i<6;i++){
      const at=(r,a)=>[x+r*Math.cos(a),y+r*Math.sin(a),.787];
      const a=i*Math.PI/3;
      p.patch(i%2?rim:steel,[at(.181,a),at(.181,a+Math.PI/3),at(.083,a+.67),at(.083,a-.35)]);
    }
    p.disk("flGlow",x,y,.789,.079,12);
    p.disk(ink,x,y,.791,.046,10);
    p.disk(cream,x-.022,y+.025,.793,.016,8);
    for(const s of [-1,1])p.rect("flGlow",x+s*.284,y,.789,.042,.126);
    familyTicket(p,0,.627);
    for(const s of [-1,1]){
      p.rect(steel,s*.307,.630,.793,.096,.27);
      p.rect(ink,s*.307,.630,.795,.059,.183);
      for(const h of [-.095,.095])p.rect(red,s*.288,.63+h,.797,.115,.035);
    }
    // The second fare has been taken out of the pair and assigned a cell.
    p.rect(rim,.98,.622,.781,.593,.403);
    for(const dx of [-.27,-.09,.09,.27])p.rect("flGlow",.98+dx,.622,.783,.012,.392);
    for(const dy of [-.183,0,.183])p.rect("flGlow",.98,.622+dy,.784,.552,.012);
    p.rect(ink,1.07,.624,.786,.209,.243);
    passenger(p,1.07,.598,.70,cream,.788);
    for(const s of [-1,1])p.rect(red,1.07+s*.106,.626,.795,.022,.221);
  }
  return m;
}

function passenger(p,x,y,scale,material,z){
  const line=(a,b,c,d,w)=>p.brace(material,x+a*scale,y+b*scale,x+c*scale,y+d*scale,w*scale,z);
  p.disk(material,x,y+.113*scale,z,.040*scale,10);
  p.rect(material,x,y+.018*scale,z,.071*scale,.103*scale);
  line(-.017,-.026,-.042,-.092,.024);line(.017,-.026,.042,-.092,.024);
}

function familyTicket(p,x,y){
  p.rect(cream,x,y,.782,.646,.359);
  p.rect(gold,x-.277,y,.784,.068,.344);
  for(const dy of [-.096,0,.096])p.disk(ink,x-.276,y+dy,.786,.018,8);
  p.rect(rim,x+.035,y+.146,.785,.492,.028);
  passenger(p,x-.064,y-.003,1,ink,.787);
  passenger(p,x+.130,y-.043,.72,ink,.787);
  p.brace(ink,x-.036,y+.037,x+.035,y-.006,.024,.789);
  p.brace(ink,x+.035,y-.006,x+.102,y-.018,.022,.789);
  p.rect(brass,x+.032,y-.139,.786,.374,.014);
}

// A spindle above the paired fare drawers winds one long loop and one
// short one. The opposite bench still has the bearings, but its jaws have
// stopped the axle and cut the little loop free. All dimensions are metres.
function signalSpindle(crew,sign){
  const m=mesh(crew?"crew-signal-spindle":"seized-signal-spindle");
  // The existing drawer pulls are on the +X side. Put the large wheel on
  // their other side and carry the long cord above their top edges.
  const p=panel(m,([x,y,z])=>[-x,y,sign*z],sign);
  const cord="yardLead",chalk="foIvory";
  const x=.115,y=1.293;
  for(const u of [-.338,.299]){
    p.rect(ink,u,1.329,.775,.092,.144);
    p.rect(crew?brass:steel,u,1.329,.778,.073,.122);
    p.disk(ink,u,1.369,.780,.015,8);
  }
  p.rect(steel,-.018,1.333,.780,.664,.052);
  if(crew){
    // The helical turns run over a faceted barrel. The eight actual
    // notches on the cheek expose the dark recess behind the wheel.
    p.patch(cream,[[-.293,1.370,.781],[-.293,1.387,.784],[.053,1.387,.784],[.053,1.370,.781]]);
    p.rect(brass,-.120,1.333,.786,.345,.077);
    p.rect(ink,-.120,1.281,.783,.345,.029);
    for(let i=0;i<7;i++){
      const u=-.276+i*.046;
      p.brace(cord,u,1.284,u+.039,1.378,.021,.790);
    }
    for(const u of [-.296,.052])p.rect(brass,u,1.332,.792,.023,.153);
    const teeth=32;
    const ring=(i,inner,d)=>{
      const a=i*2*Math.PI/teeth;
      const r=inner?.049:(i%4<2?.145:.121);
      return [x+r*Math.cos(a),y+r*Math.sin(a),d];
    };
    for(let i=0;i<teeth;i++){
      const a=ring(i,false,.798),b=ring(i+1,false,.798);
      p.patch(i%4===2?ink:brass,[ring(i,false,.791),ring(i+1,false,.791),b,a]);
      p.patch(i%4===2?brass:gold,[a,b,ring(i+1,true,.798),ring(i,true,.798)]);
    }
    p.disk(ink,x,y,.796,.056,12);
    p.brace(brass,x,y,x+.171,y-.123,.033,.799);
    p.disk(cream,x,y,.800,.030,10);
    p.brace(red,x+.151,y-.122,x+.234,y-.108,.050,.802);
  }else{
    p.rect(iron,-.131,1.332,.785,.33,.050);
    for(const u of [-.24,-.17,-.1])p.rect(steel,u,1.331,.789,.018,.069);
    p.disk(steel,x,y,.786,.101,16);
    p.disk(ink,x,y,.788,.072,14);
    p.disk("flAluminium",x,y,.791,.037,10);
    p.rect(ink,x,y,.793,.045,.012);
    for(const k of [-1,1]){
      const u=x+k*.162;
      p.brace(steel,u,y+.093,u-k*.085,y+.041,.040,.795);
      p.rect(iron,u,y+.078,.792,.071,.148);
      p.brace("flAluminium",u-k*.086,y+.047,u-k*.086,y-.029,.036,.799);
      p.rect(red,u,y+.095,.801,.045,.036);
    }
    p.rect("flGlow",x,y-.039,.801,.178,.012);
  }

  // Each loop is cord wrapped around a real brass peg. The span between
  // the pegs is missing on the reader; its little loop hangs in a catch.
  const large=-1.015,small=-.823;
  p.rect(crew?rim:iron,-.930,1.336,.774,.372,.169);
  for(const [u,r] of [[large,.076],[small,.046]]){
    const cy=crew || u===large?1.319:1.245;
    p.band(crew?chalk:steel,u,cy,r,r-.014,.785,.794,12);
    p.disk(crew?gold:"flGlow",u,cy+r-.006,.798,.014,8);
  }
  if(crew){
    p.brace(chalk,large+.028,1.387,small-.014,1.362,.015,.795);
    p.brace(cord,small+.016,1.365,-.550,1.404,.017,.786);
    p.brace(cord,-.550,1.404,-.262,1.379,.017,.786);
  }else{
    p.brace(cord,-.594,1.402,-.435,1.382,.017,.786);
    p.brace(chalk,-.593,1.402,-.623,1.410,.010,.794);
    p.brace(cord,-.805,1.359,-.711,1.359,.017,.786);
    p.brace(chalk,-.711,1.359,-.674,1.371,.010,.794);
    for(const k of [-1,1])p.rect(red,small+k*.061,1.244,.798,.018,.105);
  }
  return m;
}

// The tool drawers face one another across the east aisle. Keep the enamel
// within the existing lip, below the louvres and behind the handles.
function signalLockers(scene){
  const meshes=[...scene.meshes],instances=[...scene.instances];
  for(const base of scene.instances){
    if(base.mesh!=="service-bench")continue;
    const crew=base.position[2]<0, sign=crew?1:-1;
    if(base.position[0]<0){
      const west=waybillBench(crew,sign);
      meshes.push(west);
      instances.push({...base,mesh:west.id});
      const spindle=signalSpindle(crew,sign);
      meshes.push(spindle);
      instances.push({...base,mesh:spindle.id});
      continue;
    }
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
