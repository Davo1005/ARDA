import {box,face,instance,mesh,solid,strut} from "./depot/geometry.js";

const iron="flIron", alloy="flAluminium", steel="flSteel", tyre="flRubber", cream="flPlaster",
  paint="flPaintSteel", teal="flGlazedDark", amber="flLamp", cold="flGlow", hide="flCloth",
  brass="dyOchre", glass="dyGlass", vermilion="dyLacquer", paper="dyPaper", ink="dyEnamel",
  patina="dyPatina", cedar="flCedar", copper="flCopper", salt="flFrost";

// The vehicle and portable cover use the unit volume fitted by the server.
// These inlays face outwards on both long sides without overlapping the edges.
function flank(m,side){
  const patch=(mat,z,points)=>face(m,mat,(side>0?points:points.slice().reverse()).map(([x,y])=>[x,y,side*z]));
  const rect=(mat,x,y,w,h,z)=>patch(mat,z,[[x-w/2,y-h/2],[x+w/2,y-h/2],[x+w/2,y+h/2],[x-w/2,y+h/2]]);
  const seal=(x,y,w,h,z)=>{
    const mark=(mat,d,points)=>patch(mat,z+d,points.map(([u,v])=>[x+w*u,y+h*v]));
    mark(paper,0,[[-.5,-.47],[.5,-.47],[.5,.42],[-.5,.42]]);
    mark(vermilion,.002,[[-.5,.42],[0,-.22],[.5,.42],[.5,.29],[0,-.37],[-.5,.29]]);
    mark(brass,.003,[[-.18,.38],[0,.14],[.18,.38]]);
  };
  return {rect,patch,seal};
}

// Box order is -Z, +Z, -X, +X, bottom, top; on a strut the first two are its end caps.
// Remove only faces buried in an adjoining opaque component. Preserve exterior winding and order.
function omitBuriedSides(m,...sides){
  const first=m.faces.length-6;
  for(const side of sides.sort((a,b)=>b-a))m.faces.splice(first+side,1);
}

function undercarriage(m,drum,courier){
  // Each bumper pad and step is closed above its underside. Their bottoms are
  // at most 0.37 m high on the courier, below a crouched eye on the lowest paving.
  function lowPad(material,...dimensions){
    box(m,material,...dimensions);
    if(courier)m.faces.splice(m.faces.length-2,1); // Bottom is face 4 of 6.
  }
  box(m,tyre,0,.191,0,.97,.198,.755);
  if(courier)omitBuriedSides(m,5);
  box(m,iron,0,.313,0,.988,.137,.88);
  for(const s of [-1,1]){
    const x=s*.321,ry=courier ? .164 : .19,r=.081;
    // The rolling radius is the same in metres on either axis.
    drum(m,tyre,x,ry,0,r,ry,.94,16);
    drum(m,steel,x,ry,0,r*.67,ry*.67,.946,14);
    drum(m,ink,x,ry,0,r*.52,ry*.52,.955,12);
    drum(m,alloy,x,ry,0,r*.25,ry*.25,.965,8);
    for(const k of [-1,1]){
      const z=k*.461;
      lowPad(iron,s*.476,.158,z*.894,.048,.099,.128);
      lowPad(cream,s*.486,.231,z*.9,.027,.022,.106);
      box(m,s>0?cold:vermilion,s*.49,.366,k*.32,.018,.099,.167);
      if(courier)omitBuriedSides(m,s>0?2:3);
      box(m,amber,s*.49,.43,k*.32,.018,.028,.167);
      // At the rear the inward lamp edge also enters the cargo rack.
      if(courier && s<0)omitBuriedSides(m,3,k>0?0:1);
      else if(courier)omitBuriedSides(m,2);
      const guard=(a,b)=>strut(m,iron,[x+a[0],a[1],z],[x+b[0],b[1],z],.023,.047);
      const y=ry*2+.024;
      guard([-.11,.198],[-.076,y]);
      guard([-.076,y],[.076,y]);
      guard([.076,y],[.11,.198]);
    }
    lowPad(iron,0,.156,s*.432,.402,.047,.092);
    box(m,alloy,0,.178,s*.44,.37,.012,.067);
    if(courier)omitBuriedSides(m,4);
  }
  box(m,tyre,.494,.325,0,.012,.142,.433);
  for(let i=0;i<3;i++){
    box(m,steel,.499,.284+.04*i,0,.002,.012,.411);
    if(courier)omitBuriedSides(m,0,1,2,4,5); // Only the outward face is proud of the grille.
  }
  box(m,brass,.494,.207,0,.011,.078,.237);
  box(m,iron,-.497,.253,0,.006,.06,.702);
}

function courierBody(m){
  // Compact cab and a deep parcel rack with one shutter caught halfway.
  box(m,paint,.294,.467,0,.39,.235,.88);
  omitBuriedSides(m,2,4); // The rack uprights and chassis enclose the cab heel.
  solid(m,glass,[[.114,.569,-.422],[.477,.569,-.422],[.38,.872,-.391],[.114,.872,-.391],
    [.114,.569,.422],[.477,.569,.422],[.38,.872,.391],[.114,.872,.391]]);
  omitBuriedSides(m,2,4,5); // Windshield behind the rack, body and cab roof.
  box(m,cream,.251,.889,0,.298,.044,.851);
  omitBuriedSides(m,2);
  box(m,vermilion,.249,.917,0,.266,.017,.778);
  omitBuriedSides(m,4);
  box(m,steel,-.187,.632,0,.603,.664,.877);
  omitBuriedSides(m,4,5); // Rack floor and ceiling overlap the chassis and roof cap.
  box(m,cream,-.187,.978,0,.61,.044,.922);
  box(m,ink,-.493,.644,0,.013,.582,.789);
  omitBuriedSides(m,3);
  for(const side of [-1,1]){
    const {rect,patch}=flank(m,side);
    const inward=side>0?0:1;
    for(const x of [-.476,.099]){
      box(m,alloy,x,.644,side*.443,.024,.615,.033);
      omitBuriedSides(m,inward);
    }
    box(m,vermilion,-.189,.934,side*.444,.566,.048,.025);
    omitBuriedSides(m,inward,5);
    rect(ink,-.19,.618,.542,.546,.445);
    for(let row=0;row<3;row++){
      const y=.43+row*.176;
      for(let j=0;j<3;j++){
        const x=-.364+.174*j;
        const odd=(row*3+j)%4;
        if(odd===2 && row===0)continue;
        rect(odd===1?cedar:odd===2?hide:brass,x,y,.163,.148,.453);
        rect(odd===1?paper:copper,x-.016,y,.018,.148,.455);
        rect(cream,x+.043,y+.016,.045,.046,.458);
        rect(ink,x+.043,y+.021,.031,.009,.46);
        if(odd===0)rect(vermilion,x-.057,y-.035,.023,.032,.456);
      }
      box(m,steel,-.19,y-.085,side*.452,.538,.014,.045);
      omitBuriedSides(m,inward);
    }
    const lower=side<0 ? .73 : .415;
    for(let y=.89;y>lower;y-=.043)rect(cream,-.19,y,.542,.039,.467);
    box(m,vermilion,-.19,lower,side*.467,.548,.03,.028);
    for(const x of [-.4,.02])box(m,iron,x,.624,side*.477,.016,.574,.024);
    box(m,ink,.128,.727,side*.411,.038,.324,.027);
    omitBuriedSides(m,2,4,5);
    strut(m,cream,[.465,.575,side*.429],[.377,.868,side*.4],.029);
    strut(m,steel,[.36,.577,side*.434],[.346,.875,side*.406],.012);
    omitBuriedSides(m,0,1);
    box(m,tyre,.401,.64,side*.46,.053,.102,.04);
    box(m,steel,.389,.606,side*.434,.057,.014,.066);
    omitBuriedSides(m,inward);
    rect(iron,.151,.494,.06,.018,.451);
    rect(cream,.295,.552,.349,.019,.448);
    patch(steel,.427,[[.17,.599],[.278,.841],[.307,.841],[.201,.599]]);
    box(m,alloy,-.498,.683,side*.22,.004,.481,.022);
    omitBuriedSides(m,3);
    for(const y of [.49,.851]){
      box(m,iron,-.498,y,side*.22,.004,.022,.086);
      omitBuriedSides(m,3);
    }
    strut(m,tyre,[.481,.58,side*.363],[.45,.682,side*.104],.009);
    omitBuriedSides(m,0);
  }
}

function surveyBody(m,drum){
  // A field laboratory with a slanted windscreen, insulated rear and
  // a pair of telescoping levelling staffs strapped into the roof cradle.
  box(m,patina,0,.475,0,.962,.211,.867);
  solid(m,glass,[[-.473,.55,-.424],[.445,.55,-.424],[.31,.841,-.391],[-.454,.841,-.391],
    [-.473,.55,.424],[.445,.55,.424],[.31,.841,.391],[-.454,.841,.391]]);
  box(m,cream,-.074,.86,0,.81,.044,.855);
  box(m,brass,-.243,.671,0,.469,.35,.861);
  box(m,iron,-.475,.64,0,.043,.432,.867);
  for(const side of [-1,1]){
    const {patch,rect}=flank(m,side);
    box(m,patina,.106,.697,side*.412,.027,.306,.031);
    strut(m,brass,[.444,.565,side*.433],[.307,.845,side*.411],.027);
    box(m,ink,.374,.683,side*.452,.035,.121,.052);
    box(m,steel,.34,.646,side*.439,.065,.018,.038);
    rect(paper,.176,.519,.594,.042,.437);
    rect(ink,.071,.475,.061,.016,.443);
    rect(teal,-.238,.661,.401,.29,.44);
    rect(cream,-.238,.661,.382,.252,.443);
    for(const s of [-1,1]){
      const cx=-.24+s*.114;
      patch(ink,.447,[[cx-.07,.557],[cx+.07,.557],[cx,.762]]);
      patch(brass,.451,[[cx-.045,.58],[cx+.045,.58],[cx,.704]]);
      rect(iron,cx,.614,.008,.147,.455);
    }
    // Survey staff against a graduated brass sill.
    for(let i=0;i<15;i++)rect(i%5===0?cream:ink,-.419+i*.024,.797,.006,i%5===0 ? .045 : .022,.449);
    for(let i=0;i<8;i++)rect(iron,-.294+.017*i,.456,.009,.061,.438);
    for(const x of [-.394,.179]){
      if(side>0)box(m,iron,x,.92,0,.023,.066,.905);
      box(m,tyre,x,.894,side*.38,.054,.052,.052);
    }
    const z=side*.358;
    for(let i=0;i<12;i++)box(m,i%2?vermilion:paper,-.427+i*.064,.964,z,.064,.056,.083);
    for(const x of [-.394,.179])box(m,brass,x,.962,z,.029,.076,.098);
    box(m,alloy,-.498,.637,side*.256,.004,.309,.042);
    box(m,tyre,-.494,.472,side*.212,.011,.045,.174);
  }
  // Tool roll, measuring spool and a padded instrument case on the rack.
  box(m,hide,-.212,.94,0,.351,.114,.501);
  box(m,ink,-.196,.951,0,.325,.021,.525);
  drum(m,iron,.071,.944,0,.063,.054,.467,10);
  drum(m,brass,.071,.944,0,.049,.043,.521,10);
}

export function fieldVehicle(key,drum){
  const m=mesh("frontline-salvage"),courier=key==="tokyo";
  undercarriage(m,drum,courier);
  if(courier)courierBody(m);
  else surveyBody(m,drum);
  return m;
}

// Packing lockers, extensible survey targets and salt-bleached tide markers.
// Only the long faces vary with length. Feet and rails touch the exact bounds.
// The clinic crew has bolted a hand winch over the automatic hoist controls.
// Local +Z faces the wheel. The opposite side still carries the machine readout.
function salvageWinch(m,b){
  const ratio=Math.max(b.w,b.d)/b.h;
  const radius=.164/ratio;
  const disc=(mat,x,y,z,r,n=16)=>{
    const points=[];
    for(let j=0;j<n;j++){
      const a=j*Math.PI*2/n;
      points.push([x+r*Math.cos(a),y+ratio*r*Math.sin(a),z]);
    }
    face(m,mat,z>0?points:points.reverse());
  };
  box(m,ink,0,.507,0,.922,.942,.73);
  box(m,steel,0,.061,0,1,.122,1);
  box(m,teal,0,.176,0,.987,.124,.899);
  box(m,brass,0,.96,0,1,.08,1);
  box(m,iron,0,.994,0,.81,.012,.82);
  for(const side of [-1,1]){
    const panel=(mat,x,y,z,w,h,d)=>box(m,mat,x,y,side*z,w,h,d);
    const {rect,patch}=flank(m,side);
    for(const x of [-.438,.438]){
      panel(patina,x,.573,.412,.097,.695,.159);
      for(const y of [.262,.867])rect(alloy,x,y,.045,.022,.494);
    }
    panel(steel,0,.346,.38,.765,.231,.084);
    for(let j=0;j<4;j++)rect(ink,0,.267+j*.049,.574,.022,.425);
    panel(brass,0,.456,.421,.76,.042,.074);
    panel(teal,0,.688,.373,.752,.409,.042);
    panel(ink,0,.866,.413,.754,.082,.067);
    for(let j=0;j<4;j++){
      const x=-.362+.174*j;
      patch(brass,.449,[[x,.836],[x+.088,.836],[x+.147,.895],[x+.059,.895]]);
    }
    if(side<0){
      rect(ink,0,.689,.622,.193,.399);
      for(let j=0;j<8;j++)rect(j<5?cold:steel,-.237+.068*j,.683,.039,.039+.023*(j%4),.402);
      rect(alloy,0,.543,.387,.044,.4);
      panel(vermilion,.215,.543,.431,.118,.053,.068);
    }
    // Plated side doors, manual release lever and the clinic's two white bars.
    box(m,patina,side*.468,.569,0,.05,.673,.682);
    box(m,ink,side*.49,.685,0,.016,.231,.447);
    box(m,paper,side*.499,.685,0,.002,.142,.094);
    for(const k of [-1,1])box(m,paper,side*.499,.685,k*.108,.002,.039,.122);
    box(m,steel,side*.485,.434,0,.026,.186,.394);
    box(m,vermilion,side*.495,.434,0,.01,.032,.319);
  }
  disc(iron,0,.646,.399,radius);
  disc(alloy,0,.646,.408,radius*.92);
  disc(tyre,0,.646,.416,radius*.79);
  // A corroded cable on the drum, with an unwound end hooked to the base.
  for(let j=0;j<4;j++){
    disc(j%2?iron:copper,0,.646,.42+j*.005,radius*(.73-j*.073));
  }
  const rim=(i,r)=>[r*radius*Math.cos(i*Math.PI/9),.646+r*.164*Math.sin(i*Math.PI/9),.469];
  for(let j=0;j<18;j++){
    face(m,j<6?brass:paint,[rim(j,.86),rim(j+1,.86),rim(j+1,.75),rim(j,.75)]);
    if(j%3===0)strut(m,brass,[0,.646,.455],rim(j,.81),.021,.029);
  }
  disc(ink,0,.646,.483,radius*.34,8);
  disc(brass,0,.646,.488,radius*.22,8);
  box(m,vermilion,.81*radius,.646,.464,.076,.041,.068);
  strut(m,copper,[-.74*radius,.65,.455],[-.328,.36,.483],.018);
  strut(m,copper,[-.328,.36,.483],[-.242,.305,.483],.018);
  strut(m,copper,[-.242,.305,.483],[-.192,.341,.483],.018);
  return m;
}

// A low, lacquered strap guard on the west end of the courier rack.
// Like the other covers, the scene scales this unit mesh to the server solid.
function strapGuard(m){
  let base=0;
  for(const [top,material] of [[.12,tyre],[.18,brass],[.69,steel],[.76,vermilion],
                                [.84,paper],[.91,vermilion],[1,iron]]){
    box(m,material,0,(top+base)/2,0,1,top-base,1);
    if(top<1)omitBuriedSides(m,4,5);
    else omitBuriedSides(m,4);
    base=top;
  }
  return m;
}

export function dispatchScreen(key,b,index,paintFace){
  const m=mesh("frontline-screen-"+index),length=Math.max(b.w,b.d);
  if(key==="saffron-tideworks" && index===2)return salvageWinch(m,b);
  // The rack guard and the return locker's folded edge use the same
  // lacquer bands. Both meshes fit the exact server cover volume.
  if(key==="tokyo" && (index===5 || index===6))return strapGuard(m);
  const depot=key==="tokyo",survey=key==="opal-viaduct";
  const colour=depot?vermilion:survey?patina:teal;
  box(m,iron,0,.5,0,.984,.955,.897);
  box(m,tyre,0,.058,0,1,.116,1);
  box(m,colour,0,.956,0,1,.088,.99);
  const bays=Math.max(1,Math.round(length/(depot ? .87 : 1.3))),step=.893/bays;
  for(const side of [-1,1]){
    const {patch,rect,seal}=flank(m,side);
    box(m,alloy,side*.473,.51,0,.039,.789,.972);
    box(m,tyre,side*.492,.568,0,.015,.18,.52);
    box(m,steel,side*.495,.602,0,.01,.05,.418);
    if(paintFace)paintFace(m,b,side);
    else for(let j=0;j<bays;j++){
      const x=(j-(bays-1)*.5)*step;
      const card=(mat,u,y,w,h,z)=>rect(mat,x+u*step,y,w*step,h,z);
      const shape=(mat,z,p)=>patch(mat,z,p.map(([u,v])=>[x+u*step,v]));
      const n=index+j;
      card(ink,0,.505,.98,.758,.452);
      if(depot){
        for(let i=0;i<3;i++){
          const y=.271+i*.235;
          card((i+n)%4===0?vermilion:steel,0,y,.888,.218,.458);
          card(iron,.289,y,.164,.154,.462);
          card(n===i?amber:cold,.289,y+.028,.083,.028,.465);
          card(paper,-.224,y+.03,.284,.067,.462);
          for(let k=0;k<6;k++)card(ink,-.334+k*.042,y+.033,k%3 ? .015 : .029,.043,.465);
          card(ink,-.132,y-.057,.465,.019,.463);
        }
        if(index!==0 && n%3===1)seal(x-step*.081,.506,.34*step,.12,.466);
      }else if(survey){
        card(patina,0,.51,.918,.672,.457);
        card(paper,0,.55,.651,.372,.463);
        for(const k of [-1,1]){
          card(ink,k*.154,.55+k*.091,.311,.183,.467);
          for(let i=0;i<10;i++)card(i%2?cream:vermilion,k*.417,.221+i*.062,.064,.062,.466);
          card(brass,k*.152,.254,.245,.027,.467);
        }
        shape(vermilion,.472,[[0,.616],[-.082,.552],[0,.483],[.082,.552]]);
        card(iron,0,.55,.054,.035,.475);
      }else{
        card(copper,0,.516,.914,.686,.457);
        for(let i=0;i<6;i++)card(i===n%6?brass:teal,0,.248+i*.106,.867,.095,.463);
        for(const k of [-1,1]){
          card(salt,k*.364,.509,.069,.681,.468);
          for(let i=0;i<8;i++)card(ink,k*.355,.226+i*.082,.04,.023,.471);
          shape(paper,.47,[[0,.5],[k*.252,.611],[k*.252,.692],[0,.581]]);
          shape(brass,.47,[[0,.355],[k*.252,.466],[k*.252,.533],[0,.422]]);
        }
      }
    }
    for(const h of [.119,.899])box(m,colour,0,h,side*.474,.937,.043,.047);
  }
  return m;
}

// All points on these instrument faces are measured from their own centre.
// A negative step projects toward the player on the south side of the wall.
function panel(m,cx,cy,cz,dir=-1){
  // Local right points toward decreasing world X on the return approach.
  const patch=(mat,h,points)=>face(m,mat,points.slice().reverse().map(([u,v])=>[cx-dir*u,cy+v,cz+dir*h]));
  const rect=(mat,x,y,w,d,h)=>patch(mat,h,[[x-w/2,y-d/2],[x+w/2,y-d/2],[x+w/2,y+d/2],[x-w/2,y+d/2]]);
  const arc=(mat,x,y,r,inner,a,b,h,n=16)=>{
    const p=(t,radius)=>[x+Math.cos(t)*radius,y+Math.sin(t)*radius];
    for(let i=0;i<n;i++){
      const l=a+(b-a)*i/n,t=a+(b-a)*(i+1)/n;
      patch(mat,h,[p(l,r),p(t,r),p(t,inner),p(l,inner)]);
    }
  };
  return {patch,rect,arc};
}

function dispatchGantry(m,fixture,drum){
  // Both approaches share the dispatch mark and their own stop lamps.
  for(const side of [-1,1]){
    const z=3+side*3.57;
    box(m,ink,0,4.744,z,5.62,1.61,.467);
    box(m,steel,0,5.558,z,5.83,.105,.591);
    box(m,vermilion,0,3.945,z,5.635,.125,.498);
    const {rect,patch}=panel(m,0,4.747,z,side);
    rect(paper,0,0,5.314,1.289,.238);
    rect(vermilion,-1.585,0,1.754,1.2,.243);
    rect(cream,-1.585,0,1.236,.77,.248);
    for(const k of [-1,1]){
      patch(vermilion,.254,[[-1.585,-.21],[-1.585+k*.618,.27],[-1.585+k*.618,.388],[-1.585,-.092]]);
      const x=k*2.356;
      box(m,iron,x,5.7,3+side*3.38,.111,.812,.118);
      strut(m,steel,[x,5.648,z],[x,6.34,3+side*3.18],.061);
      box(m,iron,k*3.12,4.754,z,.451,1.242,.416);
      for(let i=0;i<3;i++){
        drum(m,tyre,k*3.12,4.412+i*.336,z,.155,.155,.471,12);
        drum(m,i===(side===k?2:0)?(i?amber:cold):steel,k*3.12,4.412+i*.336,z,.117,.117,.488,12);
      }
    }
    // Painted bay number 07 and a torn sequence of machine-read bars.
    rect(ink,-.074,0,.737,.86,.245);
    rect(paper,-.074,0,.378,.563,.251);
    rect(ink,.816,.357,.708,.146,.245);
    patch(ink,.246,[[.596,-.43],[.816,-.43],[1.17,.284],[.905,.284]]);
    for(let i=0;i<14;i++){
      const w=[.019,.05,.037,.023,.063][i%5];
      rect(ink,1.403+i*.077,.067,w,.723-.085*(i%3),.246);
    }
    rect(vermilion,1.9,-.362,1.09,.082,.247);
    // Chain drive and the paired scanning heads beside the old crosswalk.
    for(const s of [-1,1]){
      box(m,teal,s*5.49,4.713,z,4.24,.526,.398);
      box(m,alloy,s*5.49,4.458,z,4.29,.087,.486);
      for(let j=0;j<11;j++){
        const x=(3.74+j*.347)*s;
        strut(m,steel,[x,4.526,z+side*.217],[x+s*.207,4.904,z+side*.217],.066);
      }
      const x=s*(side===s?5.143:6.69);
      box(m,ink,x,4.152,z,.89,.558,.679);
      box(m,brass,x,4.142,z,.931,.272,.698);
      drum(m,iron,x,4.082,z,.211,.211,.733,14);
      drum(m,cold,x,4.082,z,.131,.131,.769,14);
      drum(m,glass,x,4.082,z,.081,.081,.794,12);
    }
  }
  // Parcel manifest bolted to the old west pier.
  const x=-8.6;
  box(fixture,iron,x,1.59,-.459,1.081,1.598,.056);
  const {rect,patch}=panel(fixture,x,1.59,-.487);
  rect(teal,0,0,.987,1.501,.003);
  rect(paper,0,.45,.825,.44,.006);
  for(let j=0;j<8;j++){
    const u=-.37+j*.106;
    for(let k=0;k<4;k++){
      const v=.28+.103*k;
      rect((k+j*3)%7===1?vermilion:steel,u,v,.089,.089,.01);
    }
  }
  for(let i=0;i<4;i++){
    const y=.094-i*.204;
    rect(ink,0,y,.862,.181,.009);
    rect(i===2?brass:cream,-.066,y,.573,.114,.012);
    rect(i<2?cold:i===2?amber:steel,.32,y,.073,.073,.018);
    for(let j=0;j<9;j++)rect(ink,-.28+j*.048,y,j%3===0 ? .03 : .012,.077,.015);
  }
  patch(vermilion,.019,[[.35,-.34],[.46,-.296],[.46,-.387]]);
}

function surveyStation(m,fixture,drum){
  // Optical carriage carried by the gable, clear of the four-metre passage.
  box(m,patina,0,5.568,-14.345,8.986,.18,.947);
  box(m,copper,0,5.504,-14.839,9.183,.086,.084);
  for(const s of [-1,1]){
    const x=s*3.886;
    box(m,iron,x,4.968,-14.288,.287,1.134,.212);
    strut(m,brass,[x,4.502,-14.295],[x,5.5,-14.808],.115);
    strut(m,teal,[s*.601,6.453,-14.64],[s*2.748,5.666,-14.64],.123);
    for(let i=0;i<12;i++){
      const u=s*(1.54+i*.226);
      box(m,i%2?cream:vermilion,u,5.81,-14.623,.226,.284,.22);
      box(m,ink,u,5.746,-14.748,.036,i%3 ? .105 : .193,.035);
    }
    box(m,iron,s*1.21,6.468,-14.492,.261,1.614,.51);
    box(m,alloy,s*1.21,7.266,-14.492,.345,.188,.61);
  }
  drum(m,iron,0,6.943,-14.49,1.18,1.18,.888,24);
  drum(m,brass,0,6.943,-14.49,1.08,1.08,.969,24);
  drum(m,ink,0,6.943,-14.49,.963,.963,.998,24);
  const lens=panel(m,0,6.943,-15.001);
  for(let i=0;i<12;i++){
    const a=i*Math.PI/6;
    lens.arc(i===2?vermilion:i%3===0?cold:patina,0,0,.906,.741,a,a+.439,.004,3);
    const edge=t=>[Math.cos(t),Math.sin(t)];
    const pt=(r,t)=>edge(t).map(c=>c*r);
    lens.patch(i%2?steel:teal,.012,[pt(.717,a),pt(.717,a+.525),pt(.32,a+1.047),pt(.32,a+.522)]);
  }
  drum(m,cold,0,6.943,-15.039,.315,.315,.089,16);
  drum(m,glass,0,6.943,-15.059,.216,.216,.107,16);
  drum(m,cream,-.067,7.008,-15.123,.062,.062,.023,10);
  // The surveyors left a section through the viaduct and their vertical datum.
  const x=4.602;
  box(fixture,teal,x,1.481,-14.244,2.714,1.829,.055);
  const p=panel(fixture,x,1.481,-14.272);
  p.rect(brass,0,0,2.68,1.718,.002);
  p.rect(ink,0,0,2.605,1.633,.005);
  for(let j=-9;j<=9;j++)p.rect(steel,.13*j,0,.007,1.515,.007);
  for(let j=-5;j<=5;j++)p.rect(steel,0,j*.144,2.467,.007,.008);
  for(let j=-1;j<=1;j++){
    const u=j*.788;
    p.arc(cream,u,-.167,.393,.361,0,Math.PI,.012);
    p.arc(brass,u,-.167,.332,.323,0,Math.PI,.016);
    for(const s of [-1,1])p.rect(paper,u+s*.378,-.341,.032,.362,.014);
    p.rect(brass,u,.294,.759,.034,.014);
  }
  p.rect(cold,0,-.525,2.437,.041,.019);
  p.rect(vermilion,.398,.041,.024,1.38,.022);
  p.patch(brass,.025,[[.333,-.29],[.462,-.29],[.398,-.462]]);
  p.arc(paper,-.705,.538,.181,.166,0,2*Math.PI,.026);
  p.patch(cold,.028,[[-.822,.427],[-.648,.686],[-.689,.516]]);
}

function tideGauge(m,fixture,drum){
  // One driven scoop wheel and a missing paddle on the saltworks roof.
  const cx=4.5,cy=6.946,z=-6.736;
  for(const s of [-1,1]){
    const foot=cx+s*2.884;
    box(m,iron,foot,4.686,-6.31,.424,1.43,.612);
    strut(m,teal,[foot,4.812,-6.36],[cx+s*.73,7.424,-6.36],.303);
    strut(m,brass,[foot,4.531,-7.229],[cx+s*.204,cy,-7.229],.236);
    box(m,steel,foot,4.61,z,.461,.241,1.411);
  }
  const polar=(r,a,d)=>[cx+r*Math.cos(a),cy+r*Math.sin(a),z+d];
  for(let i=0;i<16;i++){
    const a=i*Math.PI/8;
    for(const d of [-.382,.382]){
      strut(m,copper,polar(2.298,a,d),polar(2.298,a+Math.PI/8,d),.162);
      if(i%2===0)strut(m,patina,polar(.24,a-.318,d),polar(2.25,a,d),.108);
    }
    if(i===6)continue;
    strut(m,i%4?brass:salt,polar(2.373,a,-.462),polar(2.373,a,.462),.335,.256);
    strut(m,i%4?cream:vermilion,polar(2.373,a,-.481),polar(2.373,a,-.458),.226,.184);
  }
  drum(m,iron,cx,cy,z,.541,.541,1.256,16);
  drum(m,cold,cx,cy,z,.372,.372,1.31,16);
  drum(m,ink,cx,cy,z,.252,.252,1.35,14);
  // Twin leads run back into the elevated relay.
  for(const h of [0,.223]){
    const wire=t=>[cx-5.48*t,cy+h-.936*Math.sin(Math.PI*t)+3.77*t,z+12.2*t];
    for(let j=0;j<10;j++)strut(m,iron,wire(j/10),wire((j+1)/10),.055);
  }
  const x=6.11;
  box(fixture,steel,x,1.624,-6.221,2.072,1.679,.055);
  const p=panel(fixture,x,1.624,-6.251);
  p.rect(ink,0,0,1.98,1.591,.005);
  for(let j=0;j<15;j++){
    const a=j*Math.PI/14;
    p.arc(j<3?vermilion:j<9?brass:cold,0,-.265,.762,.624,a-.07,a+.07,.009,2);
    p.arc(paper,0,-.265,.583,j%2 ? .542 : .482,a-.018,a+.018,.012,1);
  }
  p.patch(cream,.019,[[-.078,-.295],[.415,.26],[.061,-.32]]);
  drum(fixture,brass,x,1.359,-6.285,.089,.089,.034,12);
  for(let i=0;i<13;i++)p.rect(i%2?patina:teal,-.764+i*.127,-.582,.094,.086,.016);
}

export function saltTreads(layer,w,d,plates,pitch,track,level){
  for(const k of [-1,1]){
    const u=k*(track+.172);
    for(let i=0;i<plates;i++){
      const v=-d+(i+.5)*pitch;
      const mark=(mat,r,h,t)=>layer(mat,[[u-r,v-t],[u-r,v+t],[u+r,v+t],[u+r,v-t]],h);
      mark(ink,.104,.012,pitch*.436);
      mark(i%3===0?brass:patina,.078,.014,pitch*.404);
      mark(salt,.073,.016,pitch*.07);
      if(level)continue;
      const x=k*.381;
      layer(cream,[[x-.119,v],[x,v+.129],[x+.119,v],[x,v-.129]],.013);
      layer(teal,[[x-.071,v],[x,v+.071],[x+.071,v],[x,v-.071]],.016);
    }
  }
}

const sites={tokyo:dispatchGantry,"opal-viaduct":surveyStation,"saffron-tideworks":tideGauge};
export function addDispatchSite(scene,key,drum){
  const build=sites[key];
  if(!build)return;
  Object.assign(scene.materials,{
    [brass]:{color:"#e4a940"},[glass]:{color:"#173043"},[vermilion]:{color:"#db4331"},
    [paper]:{color:"#f9e8bc"},[ink]:{color:"#172433"},[patina]:{color:"#26877d"}
  });
  if(key==="tokyo"){
    // In combat, the gate occupies the two historic enamel plate mounts.
    scene.instances=scene.instances.filter(p=>p.mesh!=="tokyo-enamel-nameplate");
  }
  const m=mesh("frontline-dispatch"),fixture=mesh("frontline-workbench");
  build(m,fixture,drum);
  scene.fitPostmark?.(scene.meshes,m);
  scene.meshes.push(m,fixture);
  scene.instances.push(instance(m.id,0,0,0),instance(fixture.id,0,0,0));
}
