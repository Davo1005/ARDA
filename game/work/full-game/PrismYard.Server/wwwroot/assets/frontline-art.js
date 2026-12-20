import {instrumentFaces} from "./machine-panels.js";
import {enamelPlate} from "./crew-marks.js";
import {kilnTrolley} from "./kiln-trolley.js";
import {addOuterWorks} from "./outer-works.js";
import {addFolioSite,bookCase,evacCab,waterPost} from "./folio-works.js";
import {addCrownSite,crownScreen} from "./glass-crown.js";
import {addCanopySite,canopyScreen,canopyTreads} from "./canopy-works.js";
import {addArraySite,arrayScreen} from "./array-yard.js";
import {addDispatchSite,dispatchScreen,fieldVehicle,saltTreads} from "./dispatch-yard.js";
import lines from "./frontlines.json" with {type:"json"};
import {addSignalSite,signalScreen,tileInlay} from "./signal-works.js";
import {addRelayLandmark,relayScreen} from "./relay-yard.js";
import {sectors,approaches} from "./sector-profiles.js";
import {mesh,box,face,solid,strut,instance} from "./depot/geometry.js";

// The footprint, top and grade are the server's. Only the detailing is local.
// Build the equipment in a unit envelope so its longest side can face either lane.
const dark="flIron", rim="flSteel", ink="flRubber", trim="flAluminium", paint="flPaintSteel",
  tarpaulin="flCloth", amber="flLamp", signal="flSignal", light="flGlow", glass="flGlass",
  pale="flPlaster", wood="flTimber", plant="flLeaf", brick="flStone";

function palette(profile) {
  const colors={
    [dark]:"#38444c",[rim]:"#647279",[ink]:"#19252c",[trim]:"#a5b4b0",[paint]:profile.paint,
    [tarpaulin]:"#848660",[amber]:"#ff7336",[signal]:"#ffe0a2",[light]:profile.glow,[glass]:"#25485b",
    [pale]:"#ebdfc2",[wood]:"#886345",[plant]:"#759459",[brick]:"#807976",
    flGlazedJade:"#327e79",flGlazedMist:"#a0c3b0",flGlazedDark:"#255453",flArchiveZinc:"#94735b",
    flFrost:"#deeaf0",flCopper:"#b66d42",flChalk:"#ffbf42",flAsh:"#505258",flConcrete:"#acaaa3",flVine:"#3e674c",flCedar:"#af8455"
  };
  return Object.fromEntries(Object.entries(colors).map(([id,color])=>[id,{color}]));
}

function drum(m,color,x,y,z,rx,ry,length,segments=10) {
  const ring=(angle,depth)=>[x+rx*Math.cos(angle),y+ry*Math.sin(angle),z+depth*length/2];
  const front=[],back=[];
  for(let i=0;i<segments;i++){
    const a=i*Math.PI*2/segments,b=(i+1)*Math.PI*2/segments;
    face(m,color,[ring(a,-1),ring(b,-1),ring(b,1),ring(a,1)]);
    front.push(ring(a,1)); back.unshift(ring(a,-1));
  }
  face(m,color,front);face(m,color,back);
}

function resistance(type,key,{fitNursery,fitFieldRadio,fitSeedTray}) {
  const m=mesh("frontline-salvage");
  const part=(...args)=>box(m,...args);
  const bar=(...args)=>strut(m,...args);
  const van=type==="van",radio=type==="radio",pump=type==="pump",grow=type==="grow";
  part(ink,0,.19,0,.95,.31,.82);
  part(dark,0,.045,0,.99,.085,.94);
  part(paint,0,.375,0,.985,.38,.902);
  part(rim,0,.532,0,1,.036,.94);
  part(wood,0,.561,0,.974,.035,.88);
  if(van){
    // A crushed runabout with a sloping windscreen and a strapped roof case.
    solid(m,glass,[[-.45,.55,-.404],[.405,.55,-.404],[.25,.926,-.37],[-.42,.926,-.37],
      [-.45,.55,.404],[.405,.55,.404],[.25,.926,.37],[-.42,.926,.37]]);
    part(pale,-.087,.93,0,.73,.045,.82);
    part(dark,-.235,.976,0,.38,.048,.63);
    for(const x of [-.32,.32]){
      drum(m,ink,x,.161,0,.103,.161,.966);
      drum(m,rim,x,.161,0,.061,.096,.982);
      drum(m,dark,x,.161,0,.032,.051,.997,6);
    }
    for(const side of [-1,1]){
      bar(pale,[.4,.564,side*.42],[.25,.92,side*.39],.033);
      for(const x of [-.42,-.21,.046])bar(paint,[x,.55,side*.41],[x,.91,side*.38],.03);
      part(signal,.494,.424,side*.3,.012,.073,.148);
      part(amber,-.494,.343,side*.319,.012,.14,.09);
      // Spider fracture and a taped door.
      for(const [x,y] of [[.27,.76],[.085,.858],[.14,.598]])bar(trim,[.164,.724,side*.416],[x,y,side*.416],.006);
    }
    part(ink,.496,.284,0,.008,.122,.441);
    // Steel sill, rear shutter, radiator slats and repair patches.
    part(trim,0,.176,0,.997,.054,.923);
    part(paint,-.474,.644,0,.043,.319,.811);
    part(glass,-.496,.691,0,.008,.158,.699);
    part(ink,-.496,.64,0,.007,.205,.023);
    for(const x of [-.36,-.22,-.1])part(rim,x,.995,0,.019,.01,.717);
    for(let j=0;j<3;j++)part(rim,.498,.244+j*.035,0,.004,.012,.419);
    for(const k of [-1,1]){
      const z=k*.454;
      bar(trim,[-.4,.842,z*.903],[-.275,.611,z*.903],.008);
      part(dark,.049,.366,z,.008,.332,.009);
      part(trim,.11,.503,z,.082,.017,.015);
      part(dark,.175,.734,z,.201,.019,.013);
      part(rim,.247,.731,z,.046,.092,.088);
      part(ink,.114,.401,z,.066,.039,.014);
      part("flCopper",-.027,.238,z,.31,.032,.017);
      part(amber,.411,.448,z,.052,.021,.013);
      part(ink,.486,.163,k*.36,.022,.07,.19);
    }
  }else{
    // A reinforced utility body. Recess a distinct work surface into each silhouette.
    part(wood,0,.071,0,.99,.115,.99);
    part(dark,-.272,.765,0,.427,.398,.85);
    part(tarpaulin,-.272,.952,0,.438,.091,.874);
    for(const x of [-.413,-.154])part(ink,x,.814,0,.025,.37,.887);
    for(const y of [.145,.203,.261])part(wood,.193,y,0,.552,.041,.93);
    if(radio){
      part(rim,.159,.739,0,.417,.325,.74);
      part(ink,.176,.906,0,.235,.034,.47);
      bar(rim,[.341,.864,0],[.435,.989,0],.018);
      bar(trim,[.435,.989,0],[.488,.934,0],.011);
      if(fitFieldRadio)fitFieldRadio(m);
      else{
        for(const sign of [-1,1]){
          part(ink,.151,.774,sign*.382,.312,.152,.029);
          for(const [i,w] of [.18,.094,.138].entries())part(i===1?amber:signal,.075+w/2,.814-i*.035,sign*.4,w,.013,.009);
        }
        for(const x of [.045,.12,.27])drum(m,dark,x,.632,0,.021,.033,.797,8);
      }
    }else if(pump){
      for(const x of [.056,.228,.394]){
        part(paint,x,.736,0,.142,.316,.715);
        part(dark,x,.897,0,.091,.05,.36);
        part(trim,x,.724,0,.154,.056,.735);
        for(const side of [-1,1])bar(rim,[x-.058,.634,side*.376],[x+.058,.848,side*.376],.019);
      }
      drum(m,ink,-.267,.763,0,.111,.165,.911);
      drum(m,"flCopper",-.267,.763,0,.089,.137,.938);
      drum(m,dark,-.267,.763,0,.054,.085,.949);
    }else if(grow){
      for(const y of [.619,.74])part(wood,.21,y,0,.537,.115,.808);
      fitNursery?.(m);
      fitSeedTray?.(m);
      for(let i=0;i<13;i++){
        const x=.014+.036*i,z=Math.sin(i*1.97)*.281,y=.903+.087*Math.cos(i*4);
        const end=[x+.044*Math.cos(i*3),y,z+.11*Math.sin(i)];
        const a=[x-.051,.78,z],b=[x+.044,.78,z+.062];
        face(m,fitSeedTray?"seedLeaf":plant,[a,b,end]);face(m,fitSeedTray?(i%2?"seedVein":"seedLeaf"):"flVine",[b,a,end]);
      }
    }else{
      for(let i=0;i<3;i++){
        part(i===1?tarpaulin:pale,.216-i*.018,.631+i*.116,0,.45,.104,.72+i*.05);
        for(const x of [.071,.31])part(dark,x,.636+i*.116,0,.029,.108,.735+i*.05);
      }
      part(paint,-.281,.763,0,.179,.264,.931);
      part(pale,-.281,.763,0,.044,.202,.946);
      part(pale,-.281,.763,0,.142,.062,.948);
    }
    for(const x of [-.463,.463])part(rim,x,.317,0,.032,.423,.965);
    for(const k of [-1,1]){
      // Folded handles, latch catches, cargo rivets, air vents.
      part(ink,.494*k,.392,0,.009,.104,.499);
      part(trim,.497*k,.403,0,.006,.032,.357);
      for(const z of [-.298,.298])part("flCopper",.494*k,.468,z,.009,.134,.063);
      for(let i=0;i<4;i++)part(ink,.494*k,.218+i*.025,0,.011,.009,.539);
      for(const x of [-.44,-.093,.084,.45]){
        part(trim,x,.54,.423*k,.034,.122,.083);
        part(ink,x,.535,.476*k,.021,.029,.021);
      }
    }
  }
  // Paint the split chevron directly on the side panel. The evacuation
  // cab has a stretcher clipped to the rear, leaving a narrower strip.
  for(const side of [-1,1]){
    const z=side*.455;
    const stripe=(mat,x,u)=>{
      const pts=[[x,.328,z],[x+.022,.332,z],[u+.022,.466,z],[u,.47,z]];
      face(m,mat,side>0?pts:pts.reverse());
    };
    if(key==="depot"){
      stripe(pale,-.181,-.132);
      stripe("flChalk",-.069,-.11);
    }else{
      stripe(pale,-.131,-.073);
      stripe(pale,-.077,-.019);
      stripe("flChalk",.042,-.011);
    }
    for(const x of van?[-.412,.376]:[-.4,-.236,.376]){
      const pts=[[x-.01,.461,z],[x+.01,.461,z],[x+.01,.485,z],[x-.01,.485,z]];
      face(m,trim,side>0?pts:pts.reverse());
    }
  }
  return m;
}

function automaton(type,key,{fitReceiver,fitSorter}) {
  const m=mesh("frontline-foundry");
  const part=(...args)=>box(m,...args);
  const bar=(...args)=>strut(m,...args);
  part(ink,0,.205,0,.966,.403,.904);
  part(dark,0,.064,0,1,.124,.99);
  part(rim,0,.386,0,.996,.093,.949);
  part(ink,0,.49,0,.901,.125,.811);
  part(light,0,.459,0,.918,.022,.846);
  for(const k of [-1,1]){
    part(trim,.399*k,.261,0,.157,.267,.948);
    for(let i=0;i<3;i++)part(dark,.399*k,.187+i*.061,0,.099,.025,.974);
    bar(rim,[.459*k,.411,0],[.365*k,.981,0],.077,.63);
    part(amber,.464*k,.377,0,.036,.041,.984);
  }
  if(type==="lens"){
    part(dark,0,.687,0,.69,.313,.66);
    part(trim,0,.904,0,.787,.152,.775);
    part(ink,0,.969,0,.383,.06,.611);
    drum(m,rim,0,.731,0,.149,.241,.788,14);
    drum(m,ink,0,.731,0,.127,.207,.861,14);
    drum(m,light,0,.731,0,.088,.155,.9,14);
    drum(m,glass,0,.731,0,.072,.131,.939,14);
    drum(m,light,0,.731,0,.031,.067,.947,8);
    drum(m,pale,-.026,.78,0,.013,.024,.954,6);
    for(const x of [-.24,.24])part(light,x,.73,0,.095,.025,.713);
  }else if(type==="forge" && fitSorter){
    fitSorter(m,drum);
  }else if(type==="forge"){
    part(dark,0,.71,0,.666,.355,.527);
    part(rim,-.118,.911,0,.494,.155,.58);
    bar(trim,[-.254,.567,0],[-.183,.856,0],.109,.779);
    bar(rim,[-.183,.856,0],[.161,.725,0],.793,.122);
    drum(m,ink,-.183,.856,0,.076,.14,.856);
    drum(m,light,-.183,.856,0,.046,.085,.894);
    drum(m,dark,-.183,.856,0,.031,.062,.916);
    drum(m,trim,.161,.725,0,.056,.097,.846);
    for(const k of [-1,1]){
      bar(ink,[.162,.705,0],[.162+k*.092,.627,0],.841,.043);
      bar(trim,[.162+k*.092,.633,0],[.162+k*.057,.569,0],.823,.024);
    }
    part(amber,.162,.559,0,.1,.052,.764);
  }else if(type==="cell"){
    for(let i=-2;i<=2;i++){
      const x=i*.142,y=.753-.023*Math.abs(i);
      part(glass,x,y,0,.122,.394,.709);
      part(light,x,y,0,.072,.312,.753);
      for(let j=0;j<4;j++)part(rim,x,y-.102+j*.077,0,.123,.022,.766);
    }
    part(trim,0,.949,0,.755,.097,.841);
    part(ink,0,.951,0,.51,.098,.858);
  }else{
    part(rim,0,.734,0,.704,.447,.643);
    part(glass,0,.734,0,.66,.382,.727);
    part(ink,0,.968,0,.611,.056,.523);
    if(fitReceiver)fitReceiver(m);
    else for(let i=-7;i<=7;i++){
      const h=.055+.211*Math.cos(i*1.7)**2*(1-Math.abs(i)/9);
      part(light,.039*i,.735,0,.016,h,.742);
    }
    part(amber,.241,.892,0,.076,.025,.764);
  }
  // Removable service panels with an identification code on the short ends.
  for(const k of [-1,1]){
    part(ink,.484*k,.264,0,.012,.205,.694);
    part(rim,.42*k,.546,0,.031,.127,.694);
    for(const j of [-1,1]){
      bar(ink,[k*.44,.48,j*.334],[k*.357,.911,j*.334],.027);
      bar(light,[k*.442,.506,j*.35],[k*.414,.63,j*.35],.013);
    }
  }
  instrumentFaces(m,key);
  return m;
}

// The surface height, axis and extent come straight from server movement data.
// Keep every bolt, strip and guide inside the deck. Raised parts are paint-depth.
function deck(surfaces,profile,floorAt) {
  const m=mesh("frontline-crossing");
  const design=profile.skyline;
  const quay=profile===sectors["cape-town"];
  const timber=quay||["ribs","vault"].includes(design);
  const rail=!quay && ["ruin","gantry","bridge","cable"].includes(design);
  const dock=quay||["derrick","sluice"].includes(design);
  const frost=profile.weather==="snow", rescue=frost && design==="bridge";
  const finish=frost?"flFrost":timber?wood:dock?"flCopper":rail?"flConcrete":rim;

  for(const {x,z,width,depth,axis,startY,endY} of surfaces){
    const alongX=axis==="x",w=(alongX?depth:width)/2,d=(alongX?width:depth)/2;
    const at=(u,v,h=0)=>[x+(alongX?v:u),startY+(endY-startY)*(v+d)/(2*d)+h,z+(alongX?-u:v)];
    // Some paving lies below the movement datum. Bury the skirt and taper
    // the bottom edge into that paving without adding a step to the ramp.
    const foot=(u,v)=>[x+(alongX?v:u),-.26,z+(alongX?-u:v)];
    const layer=(mat,uv,h)=>face(m,mat,uv.map(([u,v])=>at(u,v,h)));
    const panel=(mat,l,r,n,f,h)=>layer(mat,[[l,n],[l,f],[r,f],[r,n]],h);
    const level=startY===endY, sign=endY>startY?1:-1;
    solid(m,dark,[foot(-w,-d),foot(w,-d),at(w,-d),at(-w,-d),foot(-w,d),foot(w,d),at(w,d),at(-w,d)]);
    if(!level){
      const entry=-sign*d;
      const skirt=u=>{
        const p=at(u,entry-sign*.36);
        p[1]=Math.min(0,floorAt(p[0],p[2]))-.008;
        return p;
      };
      const l=skirt(-w),r=skirt(w);
      if(l[1]<-.018||r[1]<-.018)
        face(m,rim,[at(-w,entry),at(w,entry),r,l]);
    }
    const plates=Math.ceil(2*d/(timber ? .27 : .49)),pitch=2*d/plates;
    const track=(w-.16)*.68;
    for(let i=0;i<plates;i++){
      const v=-d+i*pitch;
      const material=(rescue||quay) && (i===0 || i===plates-1)?paint:timber && i%3===2?"flCedar":finish;
      panel(material,-w+.14,w-.14,v+.016,v+pitch,.004);
      if(!level&&!timber){
        for(const t of [-1,1]){
          // Split treads appear as a climbing chevron from either end.
          const reach=(w-.25)*t,n=v+pitch*.53;
          layer(frost?rim:dark,[[0,n],[reach,n-sign*.095],[reach,n-sign*.095+.05],[0,n+.05]],.006);
          layer(trim,[[0,n+.035],[reach,n-sign*.095+.035],[reach,n-sign*.095+.05],[0,n+.05]],.008);
        }
      }
      for(const k of [-1,1]){
        const edge=k*(w-.075);
        const v0=v+pitch*.17,v1=v+pitch*.8;
        layer(i%2?ink:"flChalk",[[edge-.056,v0-.043],[edge-.056,v1-.043],
          [edge+.056,v1+.043],[edge+.056,v0+.043]],.007);
        const bolt=k*(w-.213);
        panel(ink,bolt-.024,bolt+.024,v+.058,v+.11,.01);
        panel(trim,bolt-.012,bolt+.012,v+.071,v+.096,.013);
        if(level){
          const u=k*w;
          // Place the side paint 2 mm outside the collision face to prevent depth flicker.
          const side=(color,points)=>face(m,color,points.map(([t,y])=>at(u+k*.002,t,y-startY)));
          side(ink,[[v,.066],[v,startY-.064],[v+pitch,startY-.064],[v+pitch,.066]]);
          const l=i%2?v:v+pitch,r=i%2?v+pitch:v;
          side(i%3===0?paint:rim,[[l,.066],[r,startY-.156],[r,startY-.064],[l,.158]]);
          side(trim,[[v,startY-.064],[v,startY-.044],[v+pitch,startY-.044],[v+pitch,startY-.064]]);
        }
      }
    }
    for(const k of [-1,1]){
      const u=k*track;
      panel(ink,u-.079,u+.079,-d,d,.011);
      if(rail){
        // Worn rail heads and the fishplates bolted across the joins.
        panel(trim,u-.038,u+.038,-d,d,.013);
        panel(rim,u-.021,u+.021,-d,d,.014);
      }else if(dock){
        // Recessed chain channels with alternating links and drain slots.
        for(let i=0;i<plates*2;i++){
          const link=-d+(i+.5)*pitch/2;
          panel(i%2?rim:trim,u-.032,u+.032,link-.046,link+.046,.013);
          panel(ink,u-.012,u+.012,link-.029,link+.029,.015);
        }
      }else{
        panel(timber?"flCopper":paint,u-.049,u+.049,-d,d,.013);
      }
      for(const edge of [-1,1]){
        const v=edge*(d-.162);
        panel(dark,u-.098,u+.098,v-.102,v+.102,.015);
        panel(k===1?signal:light,u-.042,u+.042,v-.073,v+.073,.017);
      }
    }
    if(profile===sectors["saffron-tideworks"])saltTreads(layer,w,d,plates,pitch,track,level);
    if(profile===sectors.marrakesh || profile===sectors["cloudbell-conservatory"])
      canopyTreads(layer,profile===sectors.marrakesh,plates,pitch,d,w,level);
    if(profile===sectors.lisbon)tileInlay(layer,w,d,plates,pitch,track,level);
    if(rescue){
      // Heated tracks through accumulated ice. Fit the bars inside the ramp.
      for(const side of [-1,1]){
        const edge=(w-.31)*side,tread=track*side;
        for(let j=0;j<plates*3;j++){
          const v=-d+.061+j*pitch/3;
          panel(j%3===1?trim:rim,tread-.071,tread+.071,v,v+.045,.016);
        }
        for(let j=0;j<plates;j++){
          const v=-d+j*pitch+.109;
          layer("flFrost",[[edge,v],[edge+side*.112,v+.09],[edge,v+.217],[edge-side*.042,v+.175]],.014);
        }
      }
    }
    if(level){
      // Flush inspection port with a district emblem.
      const radius=Math.min(track-.125,d*.32,.38);
      const circle=(mat,r,h)=>{
        const points=Array.from({length:16},(_,i)=>[r*Math.sin(i*Math.PI/8),r*Math.cos(i*Math.PI/8)]);
        layer(mat,points,h);
      };
      circle(ink,radius,.009);
      circle(dock?"flCopper":trim,radius*.87,.011);
      circle(dark,radius*.71,.013);
      const mark=(mat,points)=>layer(mat,points.map(([u,v])=>[u*radius,v*radius]),.016);
      if(rescue){
        circle(paint,radius*.64,.014);
        mark(pale,[[-.121,-.5],[-.121,.5],[.121,.5],[.121,-.5]]);
        layer(pale,[[-.5,-.121],[-.5,.121],[.5,.121],[.5,-.121]].map(([x,y])=>[x*radius,y*radius]),.017);
      }else if(quay){
        mark(pale,[[-.47,-.31],[-.09,.55],[-.09,-.31]]);
        mark(paint,[[.016,-.31],[.016,.56],[.483,-.31]]);
        mark(trim,[[-.522,-.39],[-.41,-.51],[.41,-.51],[.522,-.39]]);
      }else if(timber){
        for(const k of [-1,1])mark(plant,[[0,-.48],[k*.46,-.06],[k*.41,.41],[k*.07,.18]]);
      }else if(rail){
        for(const k of [-1,1])mark(k===1?"flChalk":pale,[[k*.42,-.47],[k*.21,-.47],[0,.51],[k*.18,.51]]);
      }else if(dock){
        for(const v of [-.22,.19]){
          mark(light,[[-.55,v],[-.55,v+.13],[0,v+.29],[0,v+.16]]);
          mark(light,[[0,v+.16],[0,v+.29],[.55,v+.13],[.55,v]]);
        }
      }else{
        circle(paint,radius*.5,.015);
        circle(light,radius*.22,.017);
      }
      for(const k of [-1,1]){
        const len=d*.72,side=Math.min(track-.122,.38);
        for(const t of [-1,1])layer(k<0?paint:dark,[[0,k*len],[t*side,k*(len-.217)],
          [t*side,k*(len-.068)],[0,k*(len+.149)]],.01);
      }
    }
  }
  return m;
}

// A distant silhouette outside the boundary. The moving player's parallax comes
// from the same projection and depth test as the buildings in the playable yard.
function landmark(kind) {
  const m=mesh("frontline-horizon");
  serviceWing(m,kind);
  const part=(...args)=>box(m,...args);
  const bar=(...args)=>strut(m,...args);
  const mast=(x,h,w)=> {
    for(const s of [-1,1])bar(dark,[x+s*w,0,0],[x+s*.6,h,0],.55,1.3);
    for(let i=0;i<6;i++){
      const span=w-(w-.6)*i/6,k=i%2?-1:1;
      bar(rim,[x+k*span,h*i/6,0],[x-k*(span-(w-.6)/6),h*(i+1)/6,0],.23);
    }
    part(dark,x,h,0,3,.7,2.1);
    part(amber,x,h+.6,0,.5,.54,.5);
  };
  if(kind==="dish"){
    mast(0,14,3.2);
    for(let i=0;i<14;i++){
      const point=(i,r)=>[r*Math.cos(i*Math.PI/7),15+r*Math.sin(i*Math.PI/7),r*r*.053];
      face(m,i%2?rim:trim,[[0,15,0],point(i,6),point(i+1,6)]);
      bar(dark,point(i,6),point(i+1,6),.24);
      if(i%4===0)bar(dark,point(i,6),[0,15,6],.15);
    }
    part(light,0,15,6,1.1,1.1,1.3); mast(-10,21,1.4);
  }else if(kind==="gantry"||kind==="derrick"){
    const crane=kind==="derrick";
    mast(-6,19,2.7);
    if(!crane)mast(8,16,2.2);
    part(paint,-6,16,0,4,3,3);part(glass,-6,16.3,0,4.2,1.3,3.2);
    bar(paint,[-13,15,0],[13,crane?22:15,0],1.05,1.35);
    bar(dark,[-6,19,0],[11,crane?21.7:15,0],.18);
    bar(dark,[-6,19,0],[-12,15,0],.18);
    for(const x of [2.5,5.5])bar(ink,[x,crane?19:15,0],[x,10,0],.105);
    part(rim,4,9,0,4,2.1,2);part("flChalk",4,9,0,4.1,.47,2.1);
  }else if(kind==="smelter"||kind==="needle"){
    const hot=kind==="smelter";
    for(const [i,h] of (hot?[12,21,16,14]:[14,18,24,19,12]).entries()){
      const x=i*4-7;
      part(hot?brick:glass,x,h/2,0,3.43,h,3.8);
      for(const k of [-1,1])bar(rim,[x+k*1.8,0,2],[x+k*1.47,h,2],.26);
      if(hot)for(let j=0;j<3;j++)part(j===1?amber:dark,x,h-1-j*1.2,0,3.65,.56,4.03);
      else bar(light,[x,h*.6,2],[x,h+1,2],.15);
      part(dark,x,h+.4,0,hot?3:1,.8,hot?3:1);
    }
  }else if(kind==="ribs"||kind==="vault"){
    const open=kind==="ribs";
    for(const z of [-4,0,4]){
      const arch=i=>[11*Math.cos(i*.314),6+12*Math.sin(i*.314),z];
      for(let i=0;i<10;i++){
        if(open&&i===6)continue;
        bar(rim,arch(i),arch(i+1),.45);
        if(z<4 && (!open||i<4))bar(i===4?light:dark,arch(i),[...arch(i).slice(0,2),z+4],.19);
        if(z===-4&&!open)face(m,i%2?glass:rim,[[0,6,z],arch(i),arch(i+1)]);
      }
    }
    for(const k of [-1,1])part(brick,k*11,3,0,1.7,6,9);
  }else if(kind==="cable"||kind==="bridge"||kind==="sluice"){
    const ferry=kind==="sluice",lift=kind==="cable";
    for(const k of [-1,1]){
      const h=ferry?14:19;
      part(brick,k*9,h/2,0,2,h,3);part(light,k*9,h-.9,0,2.1,.32,3.1);
      if(!ferry)bar(dark,[k*9,18,0],[k*21,10,0],.24);
      if(!lift)bar(paint,[k*9,h-1,0],[0,11,0],.48);
    }
    part(dark,0,lift?16:11,0,lift?31:38,lift ? .22 : 1.19,lift ? .24 : 2.5);
    if(lift){
      part(rim,1,15,0,.21,2,.21);
      for(const k of [-1,1])bar(ink,[k*15,16,0],[k*32,5,0],.14);
      part(paint,1,13,0,4,2.54,2.1);part(glass,1,13.4,0,4.1,1.05,2.23);
    }else if(ferry)for(let i=0;i<7;i++)part(rim,i*2.24-6.7,5,0,1.97,10,1);
    else for(let i=-7;i<=7;i++)part(rim,i,11+Math.abs(i)*.39,0,.13,.48+Math.abs(i)*.78,.17);
  }else{
    // A severed office stair and exposed joists, with a live emergency riser.
    part(brick,-5,6,0,8,12,5);part(dark,-8,9,0,2,18,5);
    part(amber,-8,14,0,2.12,.47,5.12);
    for(let i=0;i<7;i++){
      const x=i<4?0:-(i-3)*1.56;
      part(rim,x,2+i*2.49,0,15+x, .41,4.9);
      for(const j of [-5,-.14,5.31])if(i<3||j<0&&i<6)part(dark,j,3+i*2.49,1.93,.36,2.64,.33);
      if(i<4)part(glass,2,3.1+i*2.49,-1.73,6,1.65,.23);
    }
    bar(brick,[-.5,14,0],[8.1,9.7,0],.66,3.21);
    bar(ink,[-4,15,0],[-2,19,0],.15);
    bar(ink,[-6,14,0],[-5,20,0],.19);
  }
  return m;
}


// Flat damage, cable runs and the remnants of a surface treatment are in
// metres. They never contribute collision or change a boot's contact material.
function apron(profile,line,floorAt){
  const m=mesh("frontline-ground");
  m.decoration=true;
  for(const block of line.cover){
    // A continuous plinth stops daylight under a block at paving seams.
    box(m,ink,block.x,-.127,block.z,block.w*.986,.266,block.d*.986);
  }
  for(const [i,unit] of line.cover.slice(0,2).entries()){
    const alongX=unit.w>=unit.d,span=Math.max(unit.w,unit.d)*.5,depth=Math.min(unit.w,unit.d)*.5;
    const point=(u,v,y=.018)=>{
      const x=unit.x+(alongX?u:v),z=unit.z+(alongX?v:-u);
      return [x,y+Math.min(.045,floorAt(x,z)),z];
    };
    const strip=(color,u,v,a,b,t,y)=>{
      const length=Math.hypot(a-u,b-v);
      const x=t*(v-b)/length,z=t*(a-u)/length;
      face(m,color,[point(u-x,v-z,y),point(u+x,v+z,y),point(a+x,b+z,y),point(a-x,b-z,y)]);
    };
    for(const k of [-1,1]){
      const edge=k*(depth+.22);
      if(i===1){
        // Saw-cut service hatch and insulated twin conduits.
        for(const r of [-1,1]){
          const x=r*(span+.21);
          strip(rim,x,-depth-.27,x,depth+.27,.038);
          strip(ink,x-.01,edge,x-r*.412,edge,.09);
          strip(light,x-r*.064,edge,x-r*.346,edge,.012,.024);
          strip(rim,x-r*.45,edge,x-r*.85,edge,.032);
        }
        for(let a=0;a<9;a++){
          const x=-.436+a*.102;
          strip(a%3?ink:"flChalk",x,edge,x+.072,edge+k*.118,.028);
        }
      }else if(profile.relief==="van"){
        for(let j=0;j<11;j++){
          const x=-span-.163*j;
          strip("flAsh",x,k*depth*.82,x-.127,k*depth*.82,.084);
        }
      }else{
        const hose=profile.relief==="pump"||profile.relief==="radio";
        for(let j=0;j<9;j++){
          const x=span*(j/5-1);
          const bend=u=>k*(depth+.12+.42*Math.sin(Math.PI*(u+span)/(2*span)));
          if(hose)strip(ink,x,bend(x),x+span*.2,bend(x+span*.2),.022,.022);
          else if(j!==3)strip(pale,x,edge,x+.14,edge,.021);
        }
      }
      // Broken stone chips, shards, drifted snow or fallen leaves. Keep a low
      // relief even in profile so they cannot be mistaken for a solid barrier.
      const count=profile.weather==="snow"?22:14;
      for(let j=0;j<count;j++){
        const a=j*2.4+profile.frequency+i,t=Math.cos(a*7.47);
        const u=Math.sin(a)*(span+.28)+Math.cos(a*.93)*.21,v=k*(depth+.07+(1+t)*.48);
        const snow=profile.weather==="snow",green=profile.weather==="pollen"||profile.relief==="grow";
        const radius=(snow ? .164 : green ? .059 : .083)*(.75+.44*Math.cos(a*6));
        const mat=snow?(j%2?"flFrost":pale):green?(j%2?plant:"flVine"):[brick,dark,"flConcrete",rim,wood][j%5];
        const l=point(u-radius,v),r=point(u+radius*.9,v+t*radius),n=point(u+radius*.218,v-radius*.76),
          h=point(u,v,.019+.44*radius);
        face(m,mat,[l,h,n]);face(m,mat,[n,h,r]);face(m,snow?"flFrost":green?plant:brick,[l,r,h]);
      }
    }
  }
  return m;
}

// Outlying service buildings tie the tall silhouette to the old streets.
function serviceWing(m,kind){
  const wired=["dish","cable","gantry","derrick","bridge"].includes(kind);
  const wet=["sluice","ribs","vault"].includes(kind);
  const hot=kind==="smelter"||kind==="ruin";
  const segments=wired?[7,4,3,5]:wet?[4,5,2,3]:hot?[5,9,6,4]:[6,8,5,7];
  for(const [i,h] of segments.entries()){
    const x=[-17,-10,11,18][i],z=-3-i%2;
    const finish=wet?rim:hot?brick:dark;
    box(m,finish,x,h/2,z,7,h,4);
    box(m,dark,x,h,z,7.42,.3,4.6);
    for(let row=1;row<h-1;row+=2){
      box(m,glass,x,row+.34,z,6.55,1,4.2);
      for(let col=0;col<5;col++){
        const cx=x-2.7+col*1.32;
        box(m,finish,cx,row+.34,z+2.16,.18,1,.164);
        if((col+row+i)%5===0)box(m,hot?amber:signal,cx+.64,row+.34,z+2.12,.92,.614,.05);
      }
    }
    if(i%2===0){
      box(m,rim,x-1,h+.62,z,2.93,1.21,1.94);
      box(m,ink,x-1,h+.71,z+1,2.52,.68,.089);
      for(let j=0;j<3;j++)box(m,dark,x-1,h+.47+j*.21,z+1.05,2.52,.062,.088);
    }
    if(wired||hot){
      const top=h+(wired?5:2);
      box(m,ink,x,(top+h)/2,0,.117,top-h,.12);
      box(m,amber,x,top,0,.175,.178,.18);
      if(i===0||i===2){
        strut(m,dark,[x,top-.8,0],[x+3.5,h+.812,0],.083);
        strut(m,dark,[x+3.5,h+.812,0],[x+7,segments[i+1]+(wired?4.2:1.2),0],.083);
      }
    }
  }
}

// Blast shutters, set beyond the spawn slots to split direct fire lanes.
function shutter(id) {
  const m=mesh(id);
  box(m,dark,0,.47,0,.956,.91,.72);
  box(m,"flConcrete",0,.123,0,1,.246,1);
  box(m,rim,0,.962,0,1,.076,.84);
  for(const x of [-.475,0,.475])box(m,paint,x,.602,0,.037,.728,.894);
  for(let i=0;i<6;i++){
    box(m,i%2?rim:dark,0,.298+.108*i,0,.922,.078,.761);
    if(i===4)for(let a=0;a<14;a++)box(m,a%2?ink:"flChalk",-.417+a*.064,.731,0,.063,.07,.782);
  }
  for(const x of [-.474,.474])box(m,amber,x,.899,0,.022,.045,.913);
  return m;
}

// Salvaged equipment sits inside the same unit envelope as the server cover.
// Circular details compensate for the varying length of each barricade.
function recoveredScreen(key,block,index) {
  const m=mesh("frontline-screen-"+index);
  const aspect=block.h/Math.max(block.w,block.d);
  const timber=key==="reedline-conservatory", quay=key==="harbor";
  box(m,"flConcrete",0,.079,0,1,.158,1);
  box(m,timber?wood:dark,0,.544,0,.976,.794,.79);
  for(const sign of [-1,1]){
    box(m,dark,.466*sign,.565,0,.056,.848,.988);
    box(m,quay?"flChalk":trim,.466*sign,.874,0,.057,.047,.993);
    // Recessed carrying handles, end straps and rivets on both faces.
    const end=sign*.497;
    box(m,ink,end,.674,0,.006,.118,.626);
    box(m,rim,end,.745,0,.006,.022,.485);
    for(const y of [.221,.796]){
      box(m,rim,end,y,0,.006,.055,.972);
      drum(m,trim,.465*sign,y,0,.012*aspect,.012,.998,6);
    }
  }
  box(m,timber?"flCedar":paint,0,.966,0,.996,.068,.956);
  if(timber){
    // A greenhouse shutter, cross-braced and patched with planks from the seed beds.
    for(let i=0;i<8;i++)box(m,[wood,"flCedar",tarpaulin,paint][(i+index)%4],
      0,.211+i*.096,0,.874,.087,.821);
    for(const sign of [-1,1]){
      const z=sign*.444;
      strut(m,dark,[-.419,.187,z],[.419,.896,z],.052,.045);
      for(const x of [-.33,.33])box(m,trim,x,.547,.444*sign,.025,.753,.043);
      if(index===1)continue; // The nursery screen carries a droplet and humidity dial.
      box(m,paint,0,.546,.472*sign,.258*aspect,.286,.036);
      // Paired leaves mark the seed reserve on both faces.
      for(const side of [-1,1]){
        const points=[[0,.48],[.015,.573],[.105,.645],[.093,.545]];
        face(m,pale,points.map(([x,y])=>[x*aspect*side,y,.493*sign]));
      }
      box(m,pale,0,.49,.493*sign,.013*aspect,.109,.006);
    }
  }else if(quay){
    // Worn fenders and a rescue ring bolted to a section of cargo hatch.
    box(m,paint,0,.555,0,.868,.734,.811);
    const fender=.23+.09*Math.max(0,aspect-1);
    for(const x of [-.389,-fender,fender,.389])box(m,ink,x,.552,0,.061,.692,.966);
    for(const y of [.255,.819])box(m,rim,0,y,0,.867,.041,.974);
    for(const sign of [-1,1]){
      const point=(i,r,z)=>[Math.cos(i*Math.PI/10)*r*aspect,.544+Math.sin(i*Math.PI/10)*r,sign*z];
      for(let i=0;i<20;i++){
        const stripe=i%5===0?pale:amber;
        face(m,stripe,[point(i,.118,.491),point(i,.184,.491),point(i+1,.184,.491),point(i+1,.118,.491)]);
        for(const r of [.118,.184])face(m,i%5===0?trim:paint,
          [point(i,r,.491),point(i,r,.405),point(i+1,r,.405),point(i+1,r,.491)]);
      }
    }
  }else{
    // A sluice door with a calibrated sight strip and a copper handwheel.
    for(const y of [.261,.55,.842])box(m,paint,0,y,0,.877,.077,.838);
    box(m,ink,-.287,.554,0,.171,.715,.882);
    box(m,glass,-.318,.553,0,.051,.658,.895);
    for(let i=0;i<13;i++)box(m,pale,-.257,.256+.049*i,0,i%3===0?.089:.041,.012,.905);
    box(m,"flChalk",-.318,index%2?.676:.468,0,.062,.037,.919);
    drum(m,rim,.124,.549,0,.096*aspect,.096,.925);
    drum(m,trim,.124,.549,0,.04*aspect,.04,.993);
    for(const sign of [-1,1]){
      const hub=[.124,.549,.466*sign];
      const point=i=>[.124+.18*aspect*Math.cos(i*Math.PI/8),.549+.18*Math.sin(i*Math.PI/8),hub[2]];
      for(let i=0;i<16;i++){
        strut(m,"flCopper",point(i),point(i+1),.045,.031);
        if(i%4===0)strut(m,"flCopper",hub,point(i),.03,.026);
      }
    }
  }
  return m;
}

// The old kilns and the records stacks both provided heavy armour. The long
// axis is local X, so adjust circular fittings for each block's aspect ratio.
function salvageWall(key,block,index,eastPost){
  const m=mesh("frontline-screen-"+index);
  const width=Math.max(block.w,block.d), aspect=block.h/width;
  const kiln=key==="seoul";
  const body=kiln?"flGlazedJade":"flArchiveZinc";
  box(m,ink,0,.52,0,.984,.918,.826);
  box(m,"flConcrete",0,.067,0,1,.134,1);
  box(m,dark,0,.936,0,.998,.128,.961);
  box(m,body,0,.951,0,.976,.078,.982);
  for(const k of [-1,1]){
    if(k===1 && eastPost)eastPost(m,block);
    else{
      box(m,rim,k*.466,.501,0,.063,.75,.981);
      box(m,ink,k*.484,.538,0,.032,.531,.76);
    }
    for(const y of [.246,.764])box(m,trim,k*.488,y,0,.024,.048,.965);
    for(const y of [.174,.858])drum(m,ink,k*.465,y,0,.011*aspect,.011,.992,6);
  }
  for(const side of [-1,1]){
    const patch=(mat,z,points)=>face(m,mat,points.map(([x,y])=>[x,y,z*side]));
    const strip=(mat,x,y,w,h,z)=>patch(mat,z,[[x,y],[x+w,y],[x+w,y+h],[x,y+h]]);
    if(kiln){
      // Glazed refractory blocks. Damaged corners expose the dark backing.
      const cols=Math.max(4,Math.round(width/.295)),dx=.86/cols,dy=.138;
      for(let row=0;row<5;row++)for(let col=0;col<cols;col++){
        const x=-.43+dx*col,y=.155+row*dy,chip=(col*7+row*11+index*3)%13;
        const tile=[body,"flGlazedMist",paint,body,"flGlazedDark"][(col+row*3+index)%5];
        const r=x+dx*.955,t=y+dy*.934;
        patch(tile,.424,chip===0?[[x,y],[r,y],[r,t-.05],[r-dx*.44,t],[x,t]]:[[x,y],[r,y],[r,t],[x,t]]);
        strip(trim,x,y,dx*.955,.004,.427);
        if(chip===2 || chip===8){
          patch(ink,.428,[[x,y+.08],[x+dx*.53,y+.056],[r,y+.03],[r,y+.037]]);
          patch("flCopper",.429,[[x+dx*.53,y+.055],[x+dx*.49,y+.12],[x+dx*.58,y+.07]]);
        }
      }
      // A return at the neighbouring kiln hides the main flue on the way
      // back. The long furnace vents heat through both outer bays too.
      if(index===0){
        for(const x of [-.3,.3]){
          strip(trim,x-.066,.403,.132,.204,.432);
          strip(ink,x-.06,.415,.12,.18,.437);
          for(const j of [-1,0,1]){
            strip("flCopper",x-.05,.486+j*.051,.1,.036,.441);
            strip(j===0?signal:amber,x-.045,.492+j*.051,.09,.022,.445);
          }
        }
      }
      // A circular kiln door with a split firebrick lining and a sliding latch.
      const r=Math.min(.24,.333/aspect);
      const arc=(i,scale)=>[Math.cos(i*Math.PI/12)*r*scale*aspect,.505+Math.sin(i*Math.PI/12)*r*scale];
      for(let i=0;i<24;i++){
        const band=(mat,inner,outer,z)=>patch(mat,z,[arc(i,inner),arc(i,outer),arc(i+1,outer),arc(i+1,inner)]);
        patch(ink,.432,[[0,.505],arc(i,1.10),arc(i+1,1.10)]);
        band(i%3?rim:trim,.88,1.03,.443);
        band(i%4?brick:pale,.61,.84,.45);
        band("flCopper",.42,.57,.452);
      }
      for(let j=-1;j<=1;j++)strip(j===0?signal:amber,-r*.22*aspect,.499+j*.048,r*.44*aspect,.014,.462);
      box(m,dark,.88*r*aspect,.505,.457*side,.049*aspect,.254,.058);
      for(const h of [.408,.602])box(m,trim,.891*r*aspect,h,.478*side,.061*aspect,.025,.022);
    }else{
      // Salvaged archive drawers, paper seals and a bank of machine readers.
      const cols=Math.max(2,Math.round(width/.63)),dx=.85/cols;
      for(let col=0;col<cols;col++){
        const x=-.425+col*dx;
        const scanner=col===(index+(side>0?1:0))%cols;
        if(scanner){
          strip(body,x,.158,.958*dx,.702,.416);
          strip(ink,x+dx*.144,.224,.67*dx,.556,.429);
          for(let j=0;j<11;j++){
            const fraction=.14+.031*((index*3+j*7)%12);
            strip(j===index%11?signal:light,x+dx*.231,.302+.035*j,fraction*dx,.012,.437);
          }
          strip(trim,x+dx*.209,.698,.518*dx,.031,.437);
        }else for(let row=0;row<3;row++){
          const y=.16+row*.235;
          const id=(index+col*5+row*3)%7;
          box(m,id===4?rim:body,x+dx*.48,y+.108,side*.428,dx*.957,.216,.043);
          strip(id===1?trim:pale,x+dx*.128,y+.113,.48*dx,.068,.453);
          strip(ink,x+dx*.184,y+.136,.321*dx,.008,.457);
          box(m,dark,x+dx*.477,y+.057,side*.464,dx*.503,.028,.046);
          strip(id===6?amber:paint,x+dx*.714,y+.113,.098*dx,.068,.457);
        }
      }
    }
    for(const x of [-.422,.422])strip("flChalk",x-.005,.91,.01,.077,.495);
  }
  return m;
}

// Distinct rooftop silhouettes mark the workshops from the surrounding lanes.
// Their supports land on the roofs, above traversable floors and door lintels.
function roofBeacon(key){
  const m=mesh("frontline-roof");
  const bar=(mat,a,b,w)=>strut(m,mat,a,b,w);
  if(key==="seoul"){
    // The firing plant now vents through two ceramic-lined flues. The lower
    // stack lost its cap and the catwalk stops at a buckled guard rail.
    const z=-17.3;
    for(const [x,top,broken] of [[2.09,10.7,false],[4.18,8.72,true]]){
      const ring=(i,r,y)=>[x+r*Math.cos(i*Math.PI/6),y,z+r*Math.sin(i*Math.PI/6)];
      const band=(mat,y0,y1,r0,r1)=>{
        for(let i=0;i<12;i++)face(m,mat,[ring(i,r0,y0),ring(i,r1,y1),ring(i+1,r1,y1),ring(i+1,r0,y0)]);
      };
      band(dark,4.5,6.1,.974,.765);
      band("flGlazedDark",6.1,top-.33,.75,.53);
      for(let j=0;j<4;j++){
        const h=6.13+(top-6.55)*j/4,r=.772-.055*j;
        band("flCopper",h,h+.11,r,r);
      }
      for(let i=0;i<12;i+=3)bar(rim,ring(i,.762,6.18),ring(i,.544,top-.37),.075);
      band(amber,top-.34,top-.19,.53,.53);
      band(dark,top-.19,top,.641,.617);
      band(ink,top,top,.617,.417);
      if(!broken){
        for(let i=0;i<12;i+=3)bar(rim,ring(i,.54,top),ring(i,.546,top+.39),.074);
        band("flCopper",top+.38,top+.613,.766,.064);
      }
    }
    box(m,rim,3.14,6.04,z,5.18,.18,2.57);
    for(const side of [-1,1]){
      const edge=z+side*1.21;
      for(const x of [.64,1.88,3.12,4.36,5.6])bar(dark,[x,6,edge],[x,6.89,edge],.061);
      bar(paint,[.64,6.89,edge],[4.36,6.89,edge],.077);
      bar(paint,[4.36,6.89,edge],[5.6,6.24,edge],.077);
      for(const x of [.72,5.47])bar(dark,[x,4.2,edge],[x,6,edge],.21);
    }
  }else if(key==="salt-archive"){
    // An optical dish looks over the salt pan. Three missing petals expose
    // the lattice and the warm pickup suspended in front of the mirror.
    const point=(i,r)=>{
      const a=i*Math.PI/12,alt=r*Math.sin(a),sag=.179*r*r;
      return [8.42+.94*sag-.342*alt,8.25+.342*sag+.94*alt,2.58+r*Math.cos(a)];
    };
    for(const x of [7.12,9.65])for(const z of [.94,4.23]){
      box(m,dark,x,4.72,z,.64,.98,.67);
      bar(rim,[x,5.06,z],[8.35,8.36,2.6],.235);
    }
    box(m,paint,8.32,7.68,2.57,1.06,.947,1.18);
    const focus=[10.81,9.12,2.58];
    for(let i=0;i<24;i++){
      if(![5,6,15].includes(i)){
        face(m,i%3?trim:rim,[point(i,0),point(i+1,1.12),point(i,1.12)]);
        face(m,i%3?rim:trim,[point(i,1.12),point(i+1,1.12),point(i+1,2.34),point(i,2.34)]);
      }
      bar(dark,point(i,2.34),point(i+1,2.34),.089);
      bar(ink,point(i,0),point(i,1.12),.055);
      bar(ink,point(i,1.12),point(i,2.34),.055);
      if(i%8===1)bar(paint,point(i,2.34),focus,.067);
    }
    box(m,ink,...focus,.395,.395,.397);
    box(m,light,11.02,9.12,2.58,.051,.22,.22);
    for(let i=0;i<3;i++){
      const z=-5.6+i*1.02;
      box(m,rim,10.93,5.77,z,.76,2.72,.88);
      for(let j=0;j<7;j++)box(m,j===i+1?light:ink,11.32,5+j*.285,z,.042,.125,.77);
    }
  }else if(key==="montreal"){
    // A wheel rescued from the press marks the former field hospital.
    const point=(i,r)=>[7+r*Math.cos(i*Math.PI/12),8.14+r*Math.sin(i*Math.PI/12),-4.7];
    for(const side of [-1,1]){
      const x=7+2.02*side;
      bar(dark,[x,5.04,-5.81],[7,8.14,-4.7],.254);
      bar(dark,[x,5.74,-3.41],[7,8.14,-4.7],.254);
      box(m,"flFrost",x,5.48,-5.81,.93,.154,.696);
    }
    for(let i=0;i<24;i++){
      bar(paint,point(i,2.08),point(i+1,2.08),.284);
      bar(trim,point(i,1.82),point(i+1,1.82),.091);
      if(i<12)bar("flFrost",point(i,2.24),point(i+1,2.24),.062);
      if(i%2===0)bar("fwGold",point(i,1.82),point(i+1,.53),.079);
      if(i%3===0)box(m,light,...point(i,2.08),.131,.131,.31);
    }
    drum(m,rim,7,8.14,-4.7,.87,.87,.55,24);
    drum(m,paint,7,8.14,-4.7,.774,.774,.589,24);
    for(const side of [-1,1]){
      const z=-4.7+side*.314;
      box(m,pale,7,8.14,z,.322,1.146,.043);
      box(m,pale,7,8.14,z,1.146,.322,.045);
    }
  }
  return m;
}

// Hang an emergency strip or an optical pickup from an actual ceiling.
// Do not bridge an open skylight or lower the clearance of an elevated floor.
function overhead(scene,arena) {
  const ceiling=ceilingLookup(scene);
  const m=mesh("frontline-overhead");
  for(const [i,{x,z}] of (arena.rooms??[]).entries()){
    const y=ceiling(x,z,1.5);
    if(y<2.94 || y>8.2)continue;
    if(arena.walkSurfaces?.some(s=>Math.abs(x-s.x)<s.width/2+1 && Math.abs(z-s.z)<s.depth/2+1 &&
        y-Math.max(s.startY,s.endY)<2.94))continue;
    const a=ceiling(x-.48,z,1.5),b=ceiling(x+.48,z,1.5);
    if(Math.max(Math.abs(a-y),Math.abs(b-y))>.13)continue;
    const lens=i%2===1;
    const rail=Math.min(a,b,y)-.179;
    for(const [side,h] of [[-1,a],[1,b]]){
      strut(m,ink,[x+side*.48,h+.01,z],[x+side*.48,rail,z],.034);
    }
    box(m,dark,x,rail,z,1.34,.103,.226);
    box(m,lens?light:signal,x,rail-.058,z,1.16,.036,.134);
    for(const sign of [-1,1])box(m,lens?rim:amber,x+sign*.633,rail,z,.111,.119,.247);
    if(lens){
      box(m,rim,x,rail-.103,z,.204,.234,.21);
      box(m,ink,x,rail-.209,z,.278,.164,.244);
      drum(m,light,x,rail-.209,z,.056,.056,.251,8);
      drum(m,glass,x,rail-.209,z,.037,.037,.262,8);
    }else{
      for(const sign of [-1,1]){
        strut(m,ink,[x,rail+.035,z],[x+sign*.285,rail+.132,z-.05],.016);
        strut(m,ink,[x+sign*.285,rail+.132,z-.05],[x+sign*.52,rail+.028,z],.016);
      }
    }
  }
  if(m.faces.length){
    scene.meshes.push(m);
    scene.instances.push(instance(m.id,0,0,0));
  }
  scene.shelterAt=(x,z,eye)=>Number.isFinite(ceiling(x,z,eye));
}

const dressed=new WeakMap();
function matches(layout,parts){
  return parts.every(part=>layout?.some(item=>Object.keys(part).every(key=>item[key]===part[key])));
}
export function dressSector(base,arena,floorAt=()=>0) {
  const key=arena.world??"depot", profile=sectors[key], line=lines[key];
  if(!profile||!line||!matches(arena.blocks,line.cover)||!matches(arena.walkSurfaces,line.walkSurfaces))return base;
  if(dressed.has(base))return dressed.get(base);
  const relief=key==="tokyo"||key==="opal-viaduct" ? fieldVehicle(key,drum) : resistance(profile.relief,key,base);
  enamelPlate(relief,key,line.cover[0]);
  if(key==="depot")evacCab(relief);
  const machine=automaton(profile.machine,key,base);
  base.fitKilnEquipment?.(relief,machine);
  base.fitPressEquipment?.(relief,machine);
  base.fitPressRecovery?.(relief,machine);
  base.fitClinic?.(relief);
  const crossing=deck(line.walkSurfaces,profile,floorAt), horizon=landmark(profile.skyline), ground=apron(profile,line,floorAt);
  const extra=line.cover.slice(2);
  const custom=key==="yerevan" ? base.platformBarrier :
    key==="cinder-library" ? bookCase :
    ["tideglass-works","reedline-conservatory","harbor"].includes(key) ? recoveredScreen :
    ["seoul","salt-archive"].includes(key) ? salvageWall :
    ["depot","kestrel-cableway"].includes(key) ? relayScreen :
    ["melbourne","rio-de-janeiro"].includes(key) ? signalScreen :
    key==="observatory" ? arrayScreen :
    ["tokyo","opal-viaduct","saffron-tideworks"].includes(key) ? dispatchScreen :
    key==="cloudbell-conservatory" ? crownScreen :
    ["rain-gardens","kiln-arcade","marrakesh"].includes(key) ? canopyScreen : null;
  const shutters=custom ? extra.map((block,i)=>{
    if(key==="reedline-conservatory" && i===1)return base.nurseryScreen(custom(key,{...block,w:1.75},i),block);
    if(key==="salt-archive" && i===5)return base.foilmark(custom(key,block,i),block);
    if(key==="salt-archive" && i===6)return custom(key,block,i,base.threadwell);
    if(key==="salt-archive" && (i===1 || i===4))return base.bindCase(custom,key,block,i);
    if(key==="seoul" && i===3)return base.seedVault(custom(key,block,i),block);
    if(key==="seoul" && i===4)return base.paperShuttle(custom(key,block,i),block);
    if(key==="seoul" && i===5)return base.kilnPost(i);
    if(key==="seoul" && i>=6 && i<=8)return base.vaultEdge(i);
    if(key==="melbourne" && i===0)return base.streetPress(custom(key,block,i),block);
    if(key==="melbourne" && i===4)return base.gateReader(i);
    if(key==="yerevan" && i===7)return base.conductor(block,i);
    if(key==="depot" && i===9)return base.bellcrank(block,i);
    if(key==="depot" && i>=6 && i<=8)return base.lockplate(block,i);
    if(key==="saffron-tideworks" && i===0)return custom(key,block,i,base.lockerFace);
    if(key==="saffron-tideworks" && i===3)return base.telltale(block,i);
    if(key==="kestrel-cableway" && i>=4)return base.windbreak(block,i);
    if(key==="harbor" && i===2)return base.paintCrossing(custom(key,block,i),block);
    if(key==="harbor" && (i===8 || i===9))return base.dockFender(i);
    if(key==="harbor" && i>=5)return waterPost(key,block,i);
    if(key==="kiln-arcade" && i===3)return kilnTrolley(key,block,i);
    return custom(key,block,i);
  }) :
    extra.length ? [shutter("frontline-screen")] : [];
  const place=(model,{x,z,w,d,h})=>instance(model.id,x,0,z,w<d?Math.PI/2:0,[Math.max(w,d),h,Math.min(w,d)]);
  const [a,b]=line.cover;
  const size=arena.halfSize, scale=Math.min(1.36,.56+size*.014);
  const pose=approaches[key];
  const angle=pose.yaw+.23;
  const edge=Math.round(angle/(Math.PI/2))*Math.PI/2;
  const span=(size+12-Math.sin(edge)*pose.x-Math.cos(edge)*pose.z)/Math.cos(angle-edge);
  const scene={...base,frontline:line,atmosphere:profile,
    materials:{...base.materials,...palette(profile)},
    meshes:[...base.meshes,relief,machine,crossing,horizon,ground,...shutters],
    instances:[...base.instances,place(relief,a),place(machine,b),instance(crossing.id,0,0,0),instance(ground.id,0,0,0),
      ...extra.map((block,i)=>place(shutters[custom?i:0],block)),
      instance(horizon.id,pose.x+Math.sin(angle)*span,0,pose.z+Math.cos(angle)*span,edge+Math.PI,[scale,scale,scale])]};
  for(const [key,change] of Object.entries(base)){
    if(key.endsWith("Scene")&&typeof change==="function")
      scene[key]=(...args)=>dressSector(change.apply(base,args),arena,floorAt);
  }
  if(["seoul","salt-archive","montreal"].includes(key)){
    const beacon=roofBeacon(key);
    scene.meshes.push(beacon);
    scene.instances.push(instance(beacon.id,0,0,0));
  }
  addRelayLandmark(scene,key,drum);
  addSignalSite(scene,key,drum);
  if(key==="observatory")addArraySite(scene,drum);
  addDispatchSite(scene,key,drum);
  if(key==="cloudbell-conservatory")addCrownSite(scene,drum);
  addCanopySite(scene,key,drum);
  addFolioSite(scene,key,drum);
  addOuterWorks(scene,arena);
  overhead(scene,arena);
  dressed.set(base,scene);
  return scene;
}

// Index ceiling faces once. A vertical test avoids rain under an awning even
// when angled sunlight reaches the doorway. Keep sloping and open roofs distinct.
function ceilingLookup(scene){
  const models=new Map(scene.meshes.map(m=>[m.id,m])), cells=new Map();
  for(const {mesh,position:[x,y,z],scale:[w,h,d],rotationY} of scene.instances){
    const model=models.get(mesh);
    if(!model.vertices.some(v=>v[1]*h+y>1.55))continue;
    const c=Math.cos(rotationY),s=Math.sin(rotationY);
    const points=model.vertices.map(([a,b,t])=>[x+c*a*w+s*t*d,y+b*h,z+c*t*d-s*a*w]);
    for(const {indices} of model.faces){
      const [ax,ay,az]=points[indices[0]];
      if(ay<1.55)continue;
      for(let i=1;i+1<indices.length;i++){
        const [bx,by,bz]=points[indices[i]],[cx,cy,cz]=points[indices[i+1]];
        const det=(bx-ax)*(cz-az)-(bz-az)*(cx-ax);
        if(Math.abs(det)<.12)continue;
        const tri={ax,ay,az,bx:bx-ax,by:by-ay,bz:bz-az,cx:cx-ax,cy:cy-ay,cz:cz-az,inv:1/det};
        for(let u=Math.floor(Math.min(ax,bx,cx)/5);u<=Math.floor(Math.max(ax,bx,cx)/5);u++)
          for(let v=Math.floor(Math.min(az,bz,cz)/5);v<=Math.floor(Math.max(az,bz,cz)/5);v++){
            const key=1024*u+v;
            if(!cells.has(key))cells.set(key,[]);
            cells.get(key).push(tri);
          }
      }
    }
  }
  return (x,z,eye)=>{
    const hits=cells.get(Math.floor(x/5)*1024+Math.floor(z/5));
    let ceiling=Infinity;
    if(hits)for(const f of hits){
      const dx=x-f.ax,dz=z-f.az,u=(dx*f.cz-dz*f.cx)*f.inv,v=(f.bx*dz-f.bz*dx)*f.inv;
      if(u>=0&&v>=0&&u+v<=1){
        const height=f.ay+u*f.by+v*f.cy;
        if(height>eye+.22 && height<ceiling)ceiling=height;
      }
    }
    return ceiling;
  };
}

export function gradeSky(ctx,width,horizon,profile,yaw,focal) {
  if(!profile)return;
  const wash=ctx.createLinearGradient(0,0,0,horizon);
  wash.addColorStop(0,profile.sky+"b5");
  wash.addColorStop(.62,profile.hazeColor+"36");
  wash.addColorStop(1,profile.hazeColor+"5a");
  ctx.fillStyle=wash;
  ctx.fillRect(0,0,width,horizon);
  // High, silent survey craft. Never draw aircraft over a character or sightline.
  const dir=profile.frequency*.14-yaw;
  if(Math.cos(dir)<.63)return;
  const x=width*.5+Math.tan(dir)*focal,y=horizon*.27;
  ctx.save();
  ctx.translate(x,y);
  const size=focal/530;
  ctx.scale(size,size);
  ctx.globalAlpha=.68;
  ctx.fillStyle="#3b4a57";
  for(const [dx,dy,r] of [[0,0,1],[-69,17,.37],[73,-6,.54]]){
    ctx.beginPath();
    for(const [a,b] of [[-32,-3],[-9,1],[0,-2],[9,1],[29,-4],[22,1],[0,5],[-24,1]])
      ctx.lineTo(dx+a*r,dy+b*r);
    ctx.fill();
    ctx.fillStyle=profile.glow;ctx.fillRect(dx-3*r,dy+2*r,6*r,1.5*r);
    ctx.fillStyle="#3b4a57";
  }
  ctx.restore();
}

// The service hologram goes through the normal depth buffer. Keep it below
// a handspan over the unit, fade it by distance and omit it when scoped.
export function machineSignal(scene,camera,yaw,now){
  const {x,z,h}=scene.frontline.cover[1],dx=x-camera.x,dz=z-camera.z;
  const dist=Math.hypot(dx,dz);
  if(dist>13 || dx*Math.sin(yaw)+dz*Math.cos(yaw)<dist*.65)return [];
  const profile=scene.atmosphere, color=[1,3,5].map(i=>parseInt(profile.glow.slice(i,i+2),16));
  const opacity=Math.min(.61,(13-dist)*.13),faces=[];
  const theta=now*.00069+profile.frequency;
  const at=(a,r,y)=>[x+Math.cos(a)*r,h+y,z+Math.sin(a)*r];
  const add=(points,strength)=>faces.push({points,color,opacity:opacity*strength});
  const count=({lens:10,cell:6,relay:14,forge:8})[profile.machine];
  for(let i=0;i<count;i++){
    const a=theta+i*Math.PI*2/count,b=a+Math.PI*1.55/count;
    const top=.105+.061*Math.sin(theta+i)**2;
    add([at(a,.26,.03),at(b,.26,.03),at(b,.26,top),at(a,.26,top)],.31);
    add([at(a,.26,top),at(b,.26,top),at(b,.26,top+.021),at(a,.26,top+.021)],.99);
    add([at(a,.23,.011),at(b,.23,.011),at(b,.326,.011),at(a,.326,.011)],.42);
  }
  for(let i=0;i<4;i++){
    const a=theta*-1.2+Math.PI*i/2;
    add([at(a,.099,.176),at(a+Math.PI*.5,.099,.176),[x,h+.295,z]],i%2 ? .85 : .47);
    add([at(a,.099,.176),at(a+Math.PI*.5,.099,.176),[x,h+.057,z]],i%2 ? .52 : .26);
  }
  return faces;
}

const weatherStyle={
  rain:["#dcf5ff",.28,1.1,51],snow:["#fbffff",.62,.13,43],
  dust:["#ffdeb4",.5,.056,24],pollen:["#fff3ae",.64,-.043,22],ash:["#ffa770",.64,-.092,32]
};
export function airborne(ctx,w,h,profile,yaw,now,detail){
  const [color,alpha,speed,count]=weatherStyle[profile.weather];
  const t=now*.001, rain=profile.weather==="rain";
  const drift=rain?-.14:profile.weather==="dust" ? .092 : .029;
  ctx.save();
  ctx.strokeStyle=color;ctx.fillStyle=color;ctx.lineWidth=Math.max(.65,w/1320);
  if(rain)ctx.beginPath();
  for(let i=0;i<count*detail;i++){
    const scale=.57+.43*Math.cos(i*7.68)**2;
    const u=.61803*i+profile.frequency*.067+t*drift*scale-yaw*3/Math.PI+(rain?0:.02*Math.sin(i+t));
    const v=.3461*i+speed*t*scale;
    const x=w*(u-Math.floor(u)),y=h*(v-Math.floor(v));
    if(Math.abs(x-w*.5)<w*.111&&Math.abs(y-h*.5)<h*.18)continue;
    if(rain){ctx.moveTo(x,y);ctx.lineTo(x-scale*w*.0018,y+scale*h*.019);}
    else{
      ctx.globalAlpha=alpha*scale;
      ctx.beginPath();ctx.arc(x,y,Math.max(.64,scale*h*.0027),0,2*Math.PI);ctx.fill();
    }
  }
  if(rain){ctx.globalAlpha=alpha;ctx.stroke();}
  ctx.restore();
}
