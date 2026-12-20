// Coordinates in metres on each face of the nursery rack. Stay between
// the old printed tray and the outer timber rail (374 mm from centre).
const ink="rgInk",cloth="rgCloth",fold="rgFold",lip="rgBlank",sail="rgHem";
const green="dwRay",shadow="rgLoam",newLeaf="rgBud",deep="rgStem";
const glint="rgFoam",dew="rgWater",copper="rgCopper";
export const rainfoldMaterials={
  rgLoam:{color:"#422927"},rgBud:{color:"#9ae151"},rgStem:{color:"#32935a"},
  rgWet:{color:"#387689"},rgFibre:{color:"#78aab1"},
  rgCoral:{color:"#ee4579"},rgBlush:{color:"#ffc0bc"},rgGold:{color:"#cc7c12"}
};

function shoot(p,x,y,r,z,lean){
  const stem=x+lean*r;
  p.brace(deep,x,y,stem,y+.62*r,.048*r,z);
  for(const s of [-1,1]){
    const foot=[stem,y+.53*r,z+.001],tip=[stem+s*.59*r,y+(.96+s*lean)*r,z+.001];
    const ridge=[stem+s*.29*r,y+.765*r,z+.004];
    p.patch(s>0?newLeaf:deep,[foot,[stem+s*.28*r,y+.578*r,z+.002],tip,ridge]);
    p.patch(s>0?green:newLeaf,[foot,ridge,tip,[stem+s*.203*r,y+.91*r,z+.002]]);
  }
}

// Split facets give the bent petals a pale edge, even against the cloth.
function cosmos(p,x,y,r,z){
  for(let i=0;i<8;i++){
    const a=i*Math.PI/4+.14;
    const petal=(u,v,d)=>[x+r*(u*Math.cos(a)-v*Math.sin(a)),y+r*(v*Math.cos(a)+u*Math.sin(a)),z+d];
    p.patch("rgCoral",[petal(.08,0,0),petal(.87,-.3,.001),petal(1,.16,.003),petal(.67,.25,.002)]);
    p.patch("rgBlush",[petal(.19,0,.001),petal(.87,-.27,.002),petal(1,.16,.0035)]);
  }
  p.disk(lip,x,y,z+.004,.32*r,8);
  p.disk(sail,x-.053*r,y+.063*r,z+.005,.149*r,6);
}

function rivet(p,x,y,z){
  p.disk(ink,x,y,z,.019,7);
  p.disk(sail,x-.003,y+.004,z+.001,.009,6);
}

function condensation(p,x,y,r,z){
  p.patch(fold,[[x-r,y,z],[x,y+r*1.56,z],[x+r,y,z],[x,y-r,z]]);
  p.disk(dew,x,y,z+.001,r*.78,6);
  p.disk(glint,x-r*.2,y+r*.2,z+.002,r*.36,5);
}

export function ninthTray(p,drop,open){
  p.rect(ink,0,.533,.350,1.037,.4);
  p.rect(shadow,0,.445,.351,.998,.13);
  for(const s of [-1,1]){
    p.rect("rgGold",s*.482,.538,.354,.032,.356);
    p.rect(lip,s*.477,.533,.356,.008,.345);
  }
  // The gold pull is the scanner's hollow ninth cell, with the three cuts
  // from the stake beside the cosmos bed.
  p.rect("rgGold",0,.399,.357,.995,.116);
  p.patch(sail,[[-.498,.457,.357],[.498,.457,.357],[.484,.472,.352],[-.484,.472,.352]]);
  p.rect(lip,0,.413,.358,.981,.077);
  p.rect(ink,.202,.413,.36,.161,.042);
  for(const x of [.162,.202,.242])p.rect(lip,x,.413,.361,.013,.039);
  for(const x of [-.422,.421])rivet(p,x,.413,.36);
  for(const s of [-1,1])shoot(p,.215+s*.138,.469,s<0?.13:.17,.353,s*.12);
  shoot(p,.216,.464,.193,.354,-.114);
  if(open){
    for(const [x,h,lean] of [[-.36,.18,.12],[-.196,.12,-.12],[-.06,.149,.18]])shoot(p,x,.47,h,.353,lean);
    p.brace(deep,-.208,.468,-.166,.603,.011,.359);
    cosmos(p,-.167,.599,.093,.36);
    // Rolled edge and two webbing ties. The opening stays below the next bed.
    p.rect(fold,0,.71,.359,1.012,.07);
    p.rect(cloth,0,.716,.36,1.012,.04);
    p.rect("rgFibre",0,.726,.362,1.012,.009);
    for(const x of [-.392,.392])p.rect(sail,x,.71,.363,.032,.079);
    return;
  }
  // Pleats run from the rail to a corner lifted by the growing shoots.
  // Paired ridges use different depths so the rain catches the fold.
  const pleats=[
    [-.509,-.509,.332,.362,fold],[-.416,-.452,.334,.369,cloth],
    [-.351,-.371,.329,.365,"rgWet"],[-.062,-.074,.342,.367,cloth],
    [.018,-.016,.419,.37,"rgFibre"],[.14,.009,.585,.364,fold],
    [.296,.117,.671,.368,cloth],[.428,.414,.678,.366,"rgWet"],[.509,.512,.686,.363,cloth]
  ];
  for(let j=1;j<pleats.length;j++){
    const [x,u,v,z]=pleats[j-1],[b,c,d,e,mat]=pleats[j];
    const a=[x,.731,.362],corner=[c,d,e];
    p.patch(mat,[a,[u,v,z],corner]);
    p.patch(mat,[a,corner,[b,.731,.362]]);
    p.brace(sail,u,v+.009,c,d+.009,.01,.371);
  }
  p.brace(sail,-.502,.718,.504,.718,.013,.367);
  p.disk(ink,-.222,.54,.37,.136,14);
  drop(p,-.222,.52,.092,.371);
  for(const x of [-.46,.45])rivet(p,x,.702,.372);
  for(const [x,y,r] of [[-.432,.549,.022],[-.405,.478,.011],[-.051,.644,.015],[.221,.694,.012]])
    condensation(p,x,y,r,.37);
}

// The same stamped brass edging and a first bloom on the growers' cart.
export function nurseryCart(p){
  p.rect(shadow,.664,.933,.573,1.676,.118);
  p.rect("rgGold",.664,.943,.577,1.66,.073);
  p.rect(lip,.664,.965,.578,1.656,.021);
  for(const x of [-.077,.401,.926,1.398])rivet(p,x,.935,.58);
  // Keep the upper silhouette clear. Growers hang the two cuttings
  // below the rail so a crouching player remains visible over the cart.
  for(const [x,r,lean] of [[1.134,.088,.042],[-.783,.111,-.058]]){
    p.brace(deep,x,.736,x+lean,.572,.019,.654);
    for(const s of [-1,1]){
      const tip=[x+s*.138,.645,.66],foot=[x+lean*.38,.684,.657];
      p.patch(newLeaf,[foot,[x+s*.087,.68,.658],tip]);
      p.patch(deep,[foot,[x+s*.046,.622,.658],tip]);
    }
    cosmos(p,x+lean,.538,r,.662);
    p.rect(copper,x,.727,.67,.067,.072);
    rivet(p,x,.73,.673);
  }
  for(const s of [-1,1]){
    p.rect(copper,-.882+s*.36,1.076,.602,.049,.475);
    for(const y of [.907,1.236])rivet(p,-.882+s*.36,y,.606);
  }
  for(const [x,y,r] of [[-1.126,1.093,.022],[-1.096,1.01,.012],[-.678,1.208,.021]])condensation(p,x,y,r,.61);
}

export function surveyIris(p){
  // Recess the green optical ring between two bevels. Leave the centre
  // reflection, eight returns and the hollow amber cell unobstructed.
  const y=1.389;
  p.band("flSteel",0,y,.437,.394,.599,.621,18);
  p.band("flAluminium",0,y,.393,.373,.621,.626,18);
  p.band(ink,0,y,.371,.347,.626,.622,18);
  for(let i=0;i<12;i++){
    const a=Math.PI*i/6;
    const x=Math.cos(a),v=Math.sin(a);
    p.brace(i%3===0?dew:"flAluminium",x*.322,y+v*.322,x*.352,y+v*.352,i%3===0?.033:.016,.642);
  }
  for(const s of [-1,1]){
    p.rect("flAluminium",s*.842,1.678,.555,.587,.037);
    p.rect(ink,s*.842,1.738,.556,.585,.06);
    for(let i=0;i<6;i++){
      const x=s*(.641+.083*i);
      p.brace(i===2?dew:"flSteel",x,1.716,x+.019,1.761,.035,.557);
    }
  }
}
