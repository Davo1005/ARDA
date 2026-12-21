import {foldsignal} from "./foldsignal.js";
import {withRivet} from "./rivet.js";
import {handDelivery} from "./waxwing.js";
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

// Foldline occupies the recessed doors of two existing banks. Coordinates
// are in metres as seen from the aisle. The steel end trim stands at .3645.
function drawerFace(m,side,width){
  return panel(m,([x,y,z])=>[-side*x/width,y/1.85,side*z/.75],side);
}

function tile(p,x,y,width,manual){
  p.rect(shade,x,y,.351,width,.348);
  p.rect(manual?stamp:"flAluminium",x,y,.352,width-.017,.33);
  p.rect(manual?enamel:"flIron",x,y,.353,width-.037,.31);
  for(const s of [-1,1])p.disk(shade,x+s*(width/2-.039),y+.123,.354,.012,6);
}

// The messenger chose a kite that would still read as a diamond when
// the six doors were closed. Two bows on the tail point to the red spools.
function kiteBank(m,side){
  const p=drawerFace(m,side,3.8),manual=side<0;
  const half=3.8*.893/8,x=side*.079;
  for(const col of [-1,1]){
    const u=x+col*half;
    for(const y of [.501,.936,1.371])tile(p,u,y,.556,manual);
    const edge=u-col*.229,tip=u+col*.191;
    p.patch(manual?(col<0?ivory:stamp):"flSteel",
      [[edge,1.241,.355],[tip,1.241,.355],[edge,1.497,.355]]);
    p.patch(manual?(col<0?red:ivory):"flAluminium",
      [[edge,1.066,.355],[tip,1.066,.355],[edge,.804,.355]]);
    for(const y of [1.261,1.045]){
      p.brace(shade,edge,y,tip-col*.026,y,.017,.356);
      p.disk(manual?wax:blue,edge+col*.052,y,.357,.019,8);
    }
    // A split red bow on each door becomes a pair of tracking brackets.
    if(manual){
      p.brace(ivory,edge,.83,u,.511,.011,.356);
      const a=(u+edge)/2,b=.674;
      for(const s of [-1,1])
        p.patch(red,[[a,b,.358],[a+s*.098,b-.048,.358],[a+s*.085,b+.051,.358]]);
      p.disk(stamp,a,b,.36,.023,8);
    }else{
      for(const y of [.889,1.399]){
        p.rect(blue,u,y,.358,.448,.015);
        p.rect(blue,u+col*.217,y,.358,.015,.073);
      }
      for(let i=0;i<6;i++)p.rect(i===3?red:blue,u+(i-2.5)*.062,.505,.356,i%2?.022:.041,.164);
      for(const s of [-1,1])p.brace(red,u-.195,.505+s*.114,u+.195,.505-s*.114,.026,.359);
    }
  }
  if(manual){
    // A removable bamboo spar joins the paper quadrants across the seams.
    for(const s of [-1,1]){
      const tip=x+s*(half+.191);
      p.brace(stamp,tip,1.15,x,1.537,.012,.357);
      p.brace(stamp,tip,1.15,x,.747,.012,.357);
      p.disk(ivory,tip,1.15,.36,.018,8);
    }
    p.rect(stamp,x,1.142,.358,.016,.786);
    p.rect(stamp,x,1.15,.358,1.226,.013);
    p.disk(red,x,1.15,.359,.07,16);
    p.disk(stamp,x,1.15,.36,.041,12);
    // The two halves of the reel sit on separate drawer fronts.
    for(const s of [-1,1]){
      const u=x+s*half;
      p.rect(ivory,u,.473,.357,.301,.1);
      for(let i=-2;i<=2;i++)p.brace(red,u+i*.048-.017,.421,u+i*.048+.017,.526,.034,.359);
      for(const k of [-1,1])p.rect(stamp,u+k*.161,.473,.36,.029,.174);
    }
  }
}

function ribbonBank(m,side){
  const p=drawerFace(m,side,2.4),manual=side<0;
  const pitch=2.4*.893/3,centre=side*.066;
  for(const col of [-1,1]){
    const x=centre+col*pitch;
    tile(p,x,.936,.468,manual);
    // A pair of wheels keeps a courier ribbon taut on the two outer doors.
    // The powered jaws replace the wheels on the back of the same bank.
    p.disk(shade,x,.936,.354,.139,20);
    p.band(manual?stamp:"flAluminium",x,.936,.128,.107,.355,.357,20);
    if(manual){
      for(let k=0;k<3;k++){
        const theta=Math.PI*k/3,dx=.109*Math.cos(theta),dy=.109*Math.sin(theta);
        p.brace(stamp,x-dx,.936-dy,x+dx,.936+dy,.015,.358);
      }
      p.disk(red,x,.936,.359,.047,12);
      p.disk(ivory,x,.936,.36,.018,8);
      p.brace(red,x,1.047,x-col*.294,1.047,.027,.359);
      p.brace(red,x-col*.294,1.047,centre+col*.158,.829,.027,.359);
      for(const [u,v] of [[x-col*.294,1.047],[centre+col*.158,.829]]){
        p.disk(stamp,u,v,.361,.022,8);
        p.disk(oak,u,v,.362,.011,6);
      }
    }else{
      p.disk(blue,x,.936,.358,.088,16);
      p.rect(shade,x,.936,.359,.041,.135);
      const edge=centre+col*.231;
      p.rect(red,edge,.93,.358,.034,.218);
      for(const s of [-1,1])p.rect(red,edge-col*.043,.93+s*.102,.358,.111,.023);
    }
  }
  if(manual){
    courierSeal(p,centre,.908,.354,.052);
    for(const s of [-1,1])p.brace(red,centre+s*.158,.829,centre,.908,.027,.357);
  }else{
    p.rect(blue,centre,.936,.361,.422,.017);
    for(let k=-2;k<=2;k++)p.rect(red,centre+k*.071,.803,.358,.044,.017);
  }
}

// The umbrella occupies three recessed drawer panels to the left of the
// original steel pulls. The highest bamboo knot sits behind the end trim.
function umbrellaLocker(m,side){
  const p=plate(m,side,.9,1.85,.65),manual=side<0;
  for(const y of [.501,.936,1.371]){
    p.rect(manual?wax:"flSteel",-.101,y,.303,.510,.389);
    p.rect(manual?enamel:shade,-.101,y,.304,.494,.373);
  }

  // Each rib bows twice. The paper dips between ribs and rises at the
  // middle of every scallop. These are sloping faces, even in a side view.
  const crown=[-.105,1.511,.310];
  const knees=[[-.301,1.368],[-.246,1.405],[-.180,1.429],[-.106,1.437],
    [-.035,1.425],[.030,1.400],[.093,1.350]];
  const tips=[[-.342,1.189],[-.283,1.208],[-.199,1.224],[-.111,1.233],
    [-.023,1.224],[.061,1.207],[.139,1.185]];
  function sector(i,offsetX,offsetY,first,second){
    const point=([x,y],d)=>[x+offsetX,y+offsetY,d];
    const ridge=(a,b,d)=>point([(a[0]+b[0])/2,(a[1]+b[1])/2],d);
    const a=point(knees[i],.313),b=point(knees[i+1],.313);
    const c=point(tips[i],.312),d=point(tips[i+1],.312);
    const mid=ridge(knees[i],knees[i+1],.307),hem=ridge(tips[i],tips[i+1],.307);
    hem[1]+=.027;
    const top=point(crown,.310);
    p.patch(first,[top,a,mid]);p.patch(second,[top,mid,b]);
    p.patch(first,[a,c,hem,mid]);p.patch(second,[mid,hem,d,b]);
    for(const edge of [c,d]){
      const back=[edge[0],edge[1]-.012,.305];
      p.patch(oak,[edge,hem,back]);
    }
  }
  for(let i=0;i<6;i++){
    if(!manual && i===4)continue;
    const bright=i===4?stamp:i%2?red:"dyLacquer";
    const folded=i===4?wax:i%2?"dyLacquer":red;
    sector(i,0,0,manual?bright:"flSteel",manual?folded:enamel);
  }
  p.disk(manual?stamp:blue,crown[0],crown[1],.314,.021,8);
  if(manual){
    // A ferrule and bent cane project just above the underpainting. The
    // umbrella maker ties the folded letter to the shaft under the canopy.
    p.brace(oak,-.106,1.232,-.106,.601,.032,.309);
    p.rect(stamp,-.106,1.189,.311,.040,.054);
    const hook=[[-.106,.606],[-.123,.559],[-.166,.535],[-.217,.543],[-.247,.580],[-.250,.622]];
    for(let i=1;i<hook.length;i++)p.brace(oak,...hook[i-1],...hook[i],.035,.310);
    p.disk(stamp,-.250,.623,.312,.023,8);
    for(const [x,y] of tips)p.disk(flap,x,y,.314,.011,6);
    p.brace(stamp,-.105,1.077,-.205,1.015,.013,.310);
    envelope(p,-.097,.920,.305,.373,.197,true);
  }else{
    // The reader lifts out the same gold fold, intact, and stores it in
    // the bottom drawer. The letter stops between two opposed steel jaws.
    sector(4,-.085,-.812,stamp,wax);
    p.rect(blue,-.020,1.357,.314,.013,.163);
    for(const x of [-.295,.083]){
      p.rect("flSteel",x,1.133,.307,.075,.050);
      p.rect(blue,x,1.131,.309,.046,.021);
    }
    p.rect(blue,-.106,1.154,.313,.391,.012);
    p.rect("flSteel",-.113,.363,.309,.280,.032);
    envelope(p,-.103,.902,.305,.312,.167,true);
    for(const s of [-1,1]){
      const x=-.103+s*.182;
      p.rect("flSteel",x,.903,.308,.059,.171);
      for(const y of [.846,.960]){
        p.brace("flAluminium",x,y,x-s*.047,y+(y>.9?-.018:.018),.031,.312);
      }
      p.rect(red,x,.903,.314,.028,.065);
    }
  }
}

function fitPostmark(models,gate){
  const truck=models.find(m=>m.id==="frontline-salvage");
  const array=models.find(m=>m.id==="frontline-foundry");
  const row=models.find(m=>m.id==="frontline-screen-0");
  returnSlot(models,row);
  printWinderLocker(models.find(m=>m.id==="frontline-screen-4"));
  const kite=models.find(m=>m.id==="frontline-screen-1");
  const ribbon=models.find(m=>m.id==="frontline-screen-3");
  const umbrella=models.find(m=>m.id==="frontline-screen-2");
  const firstFitting=array.faces.length;
  for(const side of [-1,1]){
    van(truck,side);
    lockers(row,side);
    kiteBank(kite,side);
    ribbonBank(ribbon,side);
    umbrellaLocker(umbrella,side);
    sorter(array,side);
    mailCarrier(gate,side);
    foldsignal(gate,side);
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
  const dress=base=>({...withRivet(base),fitPostmark,materials:mailMaterials(base.materials),
    viewFaces(camera,eye,context){
      const street=base.viewFaces(camera,eye,context);
      const letter=handDelivery(camera,eye,context);
      return letter ? street.concat(letter) : street;
    }
  });
  const scene=dress(city);
  if(city.prepareBackground)scene.prepareBackground=async()=>dress(await city.prepareBackground());
  return scene;
}
