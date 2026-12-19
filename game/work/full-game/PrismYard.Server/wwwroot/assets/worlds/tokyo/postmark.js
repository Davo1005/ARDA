import {printWinderLocker} from "./winder.js";
import {returnSlot, returnColours} from "./return-slot.js";
import {box, strut} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const ivory="postIvory", flap="postFlap", shade="postShadow", stamp="postGold";
const enamel="postBlue", red="postReject", blue="postClear", wax="postWax", oak="postLeather";
const pigments={
  [ivory]:{color:"#fff2cb"},[flap]:{color:"#dec292"},[shade]:{color:"#172330"},
  [stamp]:{color:"#ffca46"},[wax]:{color:"#cd6e1e"},[enamel]:{color:"#17516a"},
  [red]:{color:"#ff5631"},[blue]:{color:"#6af7f2"},[oak]:{color:"#834128"}
};

// Draw in metres. The old chassis, door seams and rack edges stay in place.
function plate(model,side,width,height,depth){
  return panel(model,([x,y,z])=>[x/width,y/height,side*z/depth],side);
}

function courierSeal(p,x,y,z,r){
  p.disk(shade,x,y-.08*r,z,r*1.13,10);
  p.band(wax,x,y,r,r*.84,z+.001,z+.005,10);
  p.disk(stamp,x,y,z+.005,r*.85,10);
  // Press the same split chevron into the wax on the van and the locker.
  for(const k of [-1,1])
    p.brace(oak,x,y-.24*r,x+k*.49*r,y+.17*r,r*.21,z+.006);
}

function envelope(p,x,y,z,w,h,sealed){
  const fold=(material,d,points)=>p.patch(material,points.map(([u,v])=>[x+u*w,y+v*h,z+d]));
  p.rect(shade,x,y-.006,z-.001,w+.019,h+.027);
  p.rect(flap,x,y,z,w,h);
  fold(ivory,.001,[[-.5,-.5],[0,.153],[.5,-.5]]);
  fold(shade,.002,[[-.5,.5],[.5,.5],[0,-.234]]);
  fold(ivory,.003,[[-.5,.5],[.5,.5],[0,-.11]]);
  if(sealed)courierSeal(p,x,y-.083*h,z+.004,h*.264);
  else{
    p.rect(enamel,x+w*.32,y+h*.278,z+.005,w*.177,h*.226);
    p.rect(blue,x+w*.32,y+h*.278,z+.006,w*.108,h*.155);
  }
}

function van(m,side){
  const p=plate(m,side,3.5,1.65,1.4);
  // The near shutter is caught half open. Clip the consignment to its last
  // intact slat. The far shutter carries a deeper leather document wallet.
  const x=-.656,y=side<0?1.353:1.076,w=side<0?.583:.723,h=side<0?.233:.406;
  p.rect(shade,x,y,.661,w+.107,h+.087);
  p.rect(oak,x,y,.664,w+.082,h+.068);
  for(const k of [-1,1]){
    p.rect("dyOchre",x+k*(w*.5+.019),y,.665,.017,h+.047);
    for(const j of [-1,1])p.disk("flAluminium",x+k*(w*.5+.019),y+j*(h*.5-.011),.667,.012,6);
  }
  envelope(p,x,y,.668,w,h,true);
  // A brass door stud connects the small hand-delivery badge to the wallet.
  courierSeal(p,.938,.744,.639,.043);
  for(const k of [-1,1]){
    const u=x+k*.626;
    p.rect("flSteel",u,.994,.675,.062,.23);
    p.rect(shade,u,.997,.676,.042,.117);
    p.rect("flAluminium",u,.991,.677,.054,.02);
  }
}

function lockers(m,side){
  const p=plate(m,side,3.8,1.85,.75);
  const step=3.8*.893/4;
  for(const k of [-1,1]){
    // Two unopened drawers. Only the hand-delivery drawer has a wax seal.
    const x=k*step*.5-.076,y=.935;
    p.rect(shade,x,y,.352,.532,.346);
    p.rect(k<0?oak:enamel,x,y,.354,.502,.32);
    envelope(p,x,y,.357,.421,.251,k<0);
    p.rect("flAluminium",x,y+.148,.365,.328,.022);
    for(const s of [-1,1])p.disk(shade,x+s*.127,y+.148,.367,.007,6);
  }
  // Wayfinding stripe on the top rail, readable from either side of the bank.
  for(const k of [-1,1]){
    const x=k*1.447;
    p.rect(shade,x,1.768,.372,.6,.09);
    for(let j=0;j<5;j++)p.brace("dyOchre",x-.25+j*.113,1.742,x-.203+j*.113,1.795,.036,.373);
  }
}

function sorter(m,side){
  const p=plate(m,side,3.85,2,1.4);
  // The middle envelope sits in transit between two jaws. Keep the three
  // original lamps behind the tray as the machine's status display.
  // The original middle lamp is centred on column 45 of the 100-unit panel.
  const x=side*5*.0055*3.85,y=.496;
  p.rect(shade,x,y,.662,.531,.315);
  p.rect(red,x,y,.664,.504,.301);
  envelope(p,x,y,.666,.401,.229,false);
  for(const k of [-1,1]){
    const u=x+k*.213;
    p.rect(shade,u,y,.675,.083,.244);
    p.rect(red,u,y,.677,.052,.197);
    p.rect("flLamp",u,y,.678,.026,.137);
    for(const j of [-1,1])p.rect("flAluminium",u-k*.019,y+j*.109,.679,.095,.031);
    const reader=k*.851;
    p.rect(shade,reader,1.454,.522,.459,.267);
    for(let j=0;j<5;j++){
      const b=reader+(j-2)*.077;
      p.rect("flSteel",b,1.462,.525,.052,.189);
      p.rect(j===2?red:blue,b,1.42,.528,.04,j===2?.185:.043);
    }
    p.rect("flAluminium",reader,1.591,.529,.477,.025);
  }
  p.rect("flLamp",x,y+.144,.681,.115,.024);
}

// A chain truck has carried the held letter to the inspection gate. Stay
// above the clearance of the existing reader and attach to its cross rail.
function mailCarrier(m,side){
  const beam=3+side*3.57;
  const x=-side*4.337,z=beam+side*.115;
  const p=panel(m,([u,v,d])=>[x+u,v,z+side*d],side);
  box(m,shade,x,4.481,z,1.07,.211,.416);
  box(m,"flSteel",x,4.391,z,.912,.092,.456);
  for(const k of [-1,1]){
    const u=k*.318;
    p.disk(shade,u,4.553,.236,.151,12);
    p.band("flAluminium",u,4.553,.127,.091,.24,.265,12);
    p.disk(enamel,u,4.553,.267,.085,12);
    p.disk("flGlow",u,4.553,.269,.037,8);
    const firstCap=m.faces.length;
    strut(m,"flSteel",[x+u,4.376,z],[x+u*1.24,4.207,z],.073,.112);
    m.faces.splice(firstCap,2); // Both ends seat inside the steel trolley and the lid.
  }
  box(m,enamel,x,4.007,z,.953,.508,.231);
  m.faces.pop(); // The steel-edged lid encloses the top of the case.
  box(m,shade,x,4.229,z,.992,.088,.271);
  p.rect("dyLacquer",0,3.835,.12,.936,.083);
  envelope(p,0,4.002,.126,.572,.307,false);
  for(const k of [-1,1]){
    const u=k*.383;
    box(m,oak,x+u,4.012,z,.101,.522,.278);
    p.rect("dyOchre",u,4.012,.143,.138,.113);
    p.rect(shade,u,4.012,.149,.075,.057);
  }
  p.rect("flLamp",0,4.227,.144,.399,.039);
}

function fitPostmark(models,gate){
  const truck=models.find(m=>m.id==="frontline-salvage");
  const array=models.find(m=>m.id==="frontline-foundry");
  const row=models.find(m=>m.id==="frontline-screen-0");
  returnSlot(models,row);
  printWinderLocker(models.find(m=>m.id==="frontline-screen-4"));
  const firstFitting=array.faces.length;
  for(const side of [-1,1]){
    van(truck,side);
    lockers(row,side);
    sorter(array,side);
    mailCarrier(gate,side);
  }
  // Keep the near-face readers and jaws together at the start of the sorter batches.
  const fittings=array.faces.splice(firstFitting);
  array.faces.unshift(...fittings);
}

function mailMaterials(materials={}){
  // Adjacent brushed-metal finishes share a draw while retaining their individual colours.
  const ordered={};
  for(const [key,material] of Object.entries(materials)){
    ordered[key]=material;
    if(key==="bearingPlate" && materials.latch)ordered.latch=materials.latch;
  }
  return {...ordered,...pigments,...returnColours};
}

export function withPostmark(city){
  const dress=base=>({...base,fitPostmark,materials:mailMaterials(base.materials)});
  const scene=dress(city);
  if(city.prepareBackground)scene.prepareBackground=async()=>dress(await city.prepareBackground());
  return scene;
}
