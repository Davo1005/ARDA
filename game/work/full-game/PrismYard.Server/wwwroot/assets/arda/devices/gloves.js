import { face, mesh } from "../../depot/geometry.js";

// First-person-only glove meshes. Each cross section follows a knuckle, a bend
// in the wrist, or the edge of a cuff. Coordinates use the weapon's grip origin.
function sweep(part, rows, material, axis="z", sides=12) {
  let prev;
  for (const [x,y,z,rx,ry,cloth=material] of rows) {
    const row=[];
    for (let i=0;i<sides;i++) {
      const t=(i+.5)*Math.PI*2/sides;
      const fold=axis==="z" && material==="cloth"
        ? 1+.038*Math.sin(t*5+z*56)+.02*Math.sin(t*8-y*111) : 1;
      const u=rx*Math.cos(t)*fold, v=ry*Math.sin(t)*fold;
      row.push(axis==="z" ? [x+u,y+v,z] : axis==="x" ? [x,y+u,z+v] : [x+v,y,z+u]);
    }
    if (!prev) face(part,cloth,[...row].reverse());
    else for (let i=0;i<sides;i++) {
      const j=(i+1)%sides;
      face(part,cloth,[prev[i],prev[j],row[j],row[i]]);
    }
    prev=row;
  }
  face(part,material,prev);
}

function sleeve(part, x,y,z, direction) {
  function cuff(back,rx,ry,style) {
    return [x+direction*back*(direction<0 ? .956 : .78),y-back*.83,z-back,rx*.83,ry*.95,style];
  }
  sweep(part,[
    cuff(.27,.105,.096),cuff(.182,.099,.087),cuff(.147,.103,.083),
    cuff(.133,.091,.077),cuff(.129,.095,.077,"clothDark"),cuff(.124,.102,.087),
    cuff(.107,.099,.086),cuff(.088,.083,.07),cuff(.082,.081,.065,"clothDark"),
    cuff(.074,.093,.075),cuff(.061,.09,.069),cuff(.051,.076,.066,"clothDark"),
    cuff(.048,.085,.068,"clothTrim"),cuff(.042,.086,.071),cuff(.032,.079,.069),
    cuff(.023,.077,.068,"clothDark"),cuff(.02,.07,.059,"stitch"),
    cuff(.014,.071,.058,"glove"),cuff(.009,.072,.058,"palm"),
    cuff(-.026,.068,.055,"palm"),cuff(-.029,.069,.056,"gloveEdge"),
    cuff(-.034,.067,.055,"glove")
  ],"cloth","z",16);
  for (const b of [.004,.001,-.018]) {
    sweep(part,[cuff(b,.073,.059),cuff(b-.002,.073,.059)],"gloveStitch");
  }
}

function gripHand(part,sidearm) {
  const k=sidearm ? -.029 : -.016;
  sleeve(part,.037,-.082,k-.1,1);
  const fingers = (x,y,z,r,h) => [x,y,k+z,r,h];
  sweep(part,[fingers(.026,-.064,-.095,.052,.058),fingers(.013,-.042,-.078,.05,.073),
    fingers(.018,-.036,-.055,.061,.074),fingers(.033,-.04,.007,.044,.069),
    fingers(.034,-.039,.034,.031,.054)],"glove");
  for(let i=0;i<3;i++) {
    const y=-.025-i*.03, z=.04-.012*i;
    sweep(part,[fingers(-.039,y,z-.035,.012,.012),fingers(-.031,y,z-.007,.023,.016),
      fingers(-.018,y,z,.032,.015),fingers(-.003,y,z+.006,.044,.011)],"palm");
  }
  // Folded thumb with a raised leather reinforcement along its outer edge.
  sweep(part,[fingers(-.012,-.036,-.09,.022,.023),fingers(-.033,-.023,-.069,.029,.033),
    fingers(-.043,.004,-.046,.022,.025),fingers(-.052,.008,.003,.019,.02),
    fingers(-.05,.008,.018,.015,.016),fingers(-.049,.007,.024,.009,.009)],"glove");
  sweep(part,[fingers(-.054,-.003,-.051,.01,.014),fingers(-.063,.005,-.033,.008,.012),
    fingers(-.067,.009,-.004,.005,.009)],"gloveEdge");
  sweep(part,[fingers(-.008,-.035,-.082,.016,.018),fingers(-.029,-.016,-.068,.02,.021),
    fingers(-.038,.004,-.049,.019,.024),fingers(-.042,.012,-.032,.012,.014)],"glovePad");
  sweep(part,[fingers(.006,-.022,-.099,.013,.014),fingers(.005,-.007,-.092,.025,.022),
    fingers(-.005,.005,-.077,.026,.023),fingers(-.006,.012,-.062,.021,.018)],"glovePad");
  for (let i=0;i<3;i++) {
    const z=-.093+i*.008,y=.001+i*.006;
    sweep(part,[fingers(-.017,y,z,.002,.0035),fingers(-.01,y+.006,z,.002,.004),
      fingers(.006,y+.01,z,.002,.004),fingers(.014,y+.008,z,.002,.003)],"glove","x",8);
  }
  for (let i=0;i<8;i++) {
    const x=-.033-i*.0046, y=-.01+i*.004, z=-.09+i*.0066;
    sweep(part,[fingers(x,y,z,.0016,.0017),fingers(x-.002,y+.003,z+.004,.0014,.0016)],"gloveEdge","z",6);
  }
}

function supportingHand(part, anchor, sidearm) {
  const [,height,forward]=anchor;
  const z=forward, y=height;
  const section=(x,h,t,rx,ry,style)=>[x*.78,y+h,z+t,rx*.88,ry,style];
  sleeve(part,-.074,y-.089,z-.095,-1);
  sweep(part,[[-.08,y-.094,z-.101,.062,.057],[-.078,y-.092,z-.099,.062,.057]],
    "stitch","z",16);
  sweep(part,[section(-.078,-.066,-.092,.044,.044),section(-.063,-.059,-.059,.058,.054),
    section(-.039,-.045,-.026,.061,.058),section(-.027,-.045,.041,.066,.047),
    section(-.008,-.038,.067,.043,.033)],"glove");
  // Fingers curl underneath the stock, with segmented pads on the near side.
  for (let i=0;i<4;i++) {
    const t=.047-.027*i;
    const lift=sidearm ? -.006 : 0;
    sweep(part,[section(-.085,-.04+lift,t,.012,.01),section(-.077,-.054+lift,t,.024,.015),
      section(-.034,-.064+lift,t,.024,.016),section(.024,-.057+lift,t,.023,.015,"palm"),
      section(.049,-.032+lift,t,.019,.014),section(.047,-.015+lift,t,.011,.012)],"glove","x",10);
    sweep(part,[section(-.093,-.069,t,.01,.008),section(-.095,-.057,t,.017,.012),
      section(-.091,-.039,t,.018,.012),section(-.087,-.033,t,.015,.01)],"glovePad","y",8);
  }
  sweep(part,[section(-.081,-.044,-.087,.027,.028),section(-.085,-.02,-.059,.027,.032),
    section(-.079,.001,-.025,.026,.027),section(-.059,.018,.008,.021,.022),
    section(-.034,.021,.06,.019,.019),section(-.033,.019,.073,.011,.015),
    section(-.027,.018,.079,.006,.009)],"leather");
  sweep(part,[section(-.093,-.013,-.064,.012,.02),section(-.102,-.006,-.051,.011,.017),
    section(-.096,.006,-.02,.011,.015),section(-.077,.023,.01,.007,.01)],"glovePad");
  sweep(part,[section(-.076,.025,.015,.004,.007),section(-.054,.031,.051,.005,.008),
    section(-.045,.028,.066,.002,.007)],"gloveEdge");
  // Double row of stitching follows the raised pad around the thumb.
  for (const edge of [-1,1]) for (let i=0;i<7;i++) {
    const h=-.014+i*.004+edge*.008, t=-.055+i*.0067;
    const x=-.111+Math.pow((i-2)/8,2)*.043;
    sweep(part,[section(x,h,t,.0017,.0016),section(x+.001,h+.002,t+.004,.0017,.0016)],
      "gloveEdge","z",6);
  }
  for (let i=0;i<5;i++) {
    const t=-.083+i*.009;
    sweep(part,[section(-.105,-.036,t,.003,.013),section(-.111,-.031,t+.004,.003,.014)],
      "glovePad","z",8);
  }
  sweep(part,[section(-.119,-.069,-.101,.016,.016),section(-.121,-.057,-.09,.022,.021),
    section(-.122,-.045,-.079,.02,.017),section(-.119,-.043,-.07,.011,.01)],"glovePad");
  sweep(part,[section(-.142,-.055,-.094,.003,.012),section(-.142,-.047,-.085,.003,.012)],
    "stitch","z",8);
}

export function gloveRig(anchor,team,hand="both") {
  const part=mesh("operator-gloves");
  if (hand!=="left") gripHand(part,!anchor);
  if (hand!=="right") supportingHand(part,anchor ?? [0,-.025,.004],!anchor);
  return {mesh:part,materials:gloveMaterials(team)};
}

function gloveMaterials(team) {
  const amber=team==="amber";
  const materials={
    glove:"#3c3e40",gloveEdge:"#656563",glovePad:"#292d32",palm:"#23282a",
    stitch:amber?"#967253":"#576d80",gloveStitch:"#505153",leather:"#505051",
    cloth:amber?"#504d43":"#374656",clothDark:"#272d32",clothTrim:amber?"#786d55":"#526071"
  };
  return Object.fromEntries(Object.entries(materials).map(([name,color])=>[name,{color}]));
}

// The palm closes around a vertical handle. Each digit crosses the front
// and curls back onto the near face. The thumb crosses the index pad.
export function bladeGlove(team, tilt) {
  const part=mesh("operator-gloves");
  const palm=mesh("palm");
  sweep(palm,[
    [.023,-.077,-.091,.033,.035],[.026,-.065,-.064,.05,.05],
    [.03,-.055,-.038,.048,.061],[.034,-.045,-.012,.035,.06],
    [.036,-.04,.015,.028,.054],[.031,-.037,.034,.016,.042]
  ],"glove");
  for(let i=0;i<4;i++){
    const y=.001-.027*i, r=.0145-.0005*i, z=-.0015*i;
    const pad=(x,h,v,a,b,material)=>[x,y+h,z+v,r*a,r*b,material];
    sweep(palm,[
      pad(-.03,-.006,-.022,.48,.52),pad(-.032,-.006,-.017,.86,.74),
      pad(-.034,-.003,.001,.97,.88),pad(-.032,0,.024,1.04,.95,"leather"),
      pad(-.023,.003,.035,1,1,"glovePad")
    ],"glove","z",10);
    sweep(palm,[
      pad(-.032,.001,.028,.8,.89),pad(-.024,.002,.034,1,1),
      pad(-.007,.002,.039,1.06,1.06,"leather"),pad(.005,.001,.04,1,1,"gloveEdge"),
      pad(.022,-.001,.035,.98,1,"glove"),pad(.042,-.008,.02,1.03,1)
    ],"glove","x",10);
  }
  sweep(palm,[
    [-.01,-.063,-.08,.023,.026],[-.017,-.043,-.063,.037,.035],
    [-.031,-.027,-.041,.029,.033],[-.047,-.008,-.021,.022,.022],
    [-.05,.001,-.009,.02,.019],[-.05,.006,.014,.017,.018,"leather"],
    [-.047,.008,.026,.014,.015],[-.045,.009,.032,.007,.008]
  ],"glove");
  sweep(palm,[[-.047,-.024,-.05,.006,.01],[-.057,-.016,-.034,.006,.014],
    [-.065,-.008,-.014,.006,.016],[-.068,0,-.003,.005,.011]],"glovePad");
  sweep(palm,[[-.068,.005,-.005,.002,.005],[-.068,.006,.004,.003,.011],
    [-.065,.009,.018,.003,.01],[-.06,.01,.025,.002,.005]],"glovePad");
  for(let i=0;i<6;i++){
    const z=-.038+i*.006, x=-.058-.002*i, y=-.021+.0026*i;
    sweep(palm,[[x,y,z,.0015,.0011],[x-.001,y+.001,z+.0036,.0015,.0011]],"gloveEdge","z",6);
  }
  // Reuse point identities so the studio can smooth the stitched glove.
  const rotated=new Map();
  for(const {material,indices} of palm.faces){
    face(part,material,indices.map(i=>{
      const p=palm.vertices[i];
      if(!rotated.has(p)) rotated.set(p,tilt(p));
      return rotated.get(p);
    }));
  }
  sleeve(part,.02,-.065,-.106,1);
  // A woven band follows the pitch and radii of the underlying cuff.
  sweep(part,[[.027,-.073,-.115,.061,.059],[.025,-.071,-.113,.064,.061,"glovePad"],
    [.021,-.066,-.107,.064,.061],[.019,-.064,-.105,.061,.058,"glovePad"]],"stitch","z",16);
  return {mesh:part,materials:gloveMaterials(team)};
}
