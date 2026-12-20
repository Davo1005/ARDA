import {panel} from "../../depot/panel.js";

export const semaphorePaint={
  snFish:{color:"#ffd15a"},snEye:{color:"#162c3b"},snLinen:{color:"#fff1c9"},
  snHem:{color:"#226879"},snShadow:{color:"#985728"},snHook:{color:"#f082b9"},
  snBarb:{color:"#ffb8dd"},snIron:{color:"#453b53"}
};

// Each panel is cut separately. The empty triangle between the two tail
// points is real negative space; it remains open against the pane or case.
function fish(p){
  p.brace("wgBrass",-.537,-.302,-.537,.33,.026,.18);
  for(const v of [-.266,.263])p.brace("snLinen",-.537,v,-.435,v*.9,.025,.22);
  const cloth=(mat,z,points)=>p.patch(mat,points.map(([x,y])=>[x,y,z]));
  cloth("snHem",.13,[[-.49,.32],[-.175,.16],[-.124,.035],[-.184,-.002],[-.41,.109]]);
  cloth("snHem",.13,[[-.49,-.31],[-.41,-.095],[-.181,.039],[-.133,-.054],[-.196,-.176]]);
  cloth("snFish",.24,[[-.466,.283],[-.174,.139],[-.145,.05],[-.207,.024],[-.397,.121]]);
  cloth("snShadow",.25,[[-.464,-.28],[-.4,-.12],[-.197,.018],[-.143,-.053],[-.203,-.147]]);
  cloth("snFish",.28,[[-.43,-.235],[-.196,-.017],[-.155,-.055],[-.208,-.134]]);
  cloth("snHem",.2,[[-.23,.067],[-.084,.201],[.153,.243],[.335,.173],[.47,.029],
    [.412,-.071],[.216,-.19],[-.038,-.193],[-.238,-.06]]);
  cloth("snFish",.31,[[-.21,.04],[-.073,.173],[.149,.209],[.314,.147],[.441,.031],
    [.39,-.046],[.215,-.151],[-.029,-.155],[-.217,-.045]]);
  cloth("snShadow",.36,[[-.13,-.045],[.175,-.084],[.362,-.027],[.21,-.155],[-.025,-.15]]);
  cloth("snLinen",.39,[[-.125,.063],[-.045,.137],[.075,.158],[.106,.145],[-.011,.106]]);
  cloth("snFish",.35,[[-.037,.157],[.112,.284],[.205,.166]]);
  p.brace("snHem",.184,.087,.129,.017,.024,.50);
  p.brace("snHem",.129,.017,.167,-.058,.024,.50);
  p.disk("snLinen",.276,.061,.51,.073,10);
  p.disk("snEye",.276,.061,.60,.046,8);
  p.patch("snLinen",[[.266,.072,.63],[.283,.078,.63],[.284,.063,.63]]);
  for(const x of [-.065,.004,.073])p.brace("snShadow",x,.025,x+.024,.044,.014,.50);
}

// The false signal starts like a folded pennant and comes back to a
// pointed barb. A square scanner rivet replaces the crew's round eyelet.
function hook(p){
  const cut=(mat,z,points)=>p.patch(mat,points.map(([x,y])=>[x,y,z]));
  cut("snIron",.15,[[-.47,.15],[-.349,.278],[.207,.278],[.37,.18],[.218,.082],[-.38,.07]]);
  cut("snHook",.28,[[-.443,.158],[-.333,.245],[.198,.245],[.32,.18],[.192,.112],[-.365,.1]]);
  cut("snIron",.16,[[.162,.177],[.36,.188],[.437,.066],[.436,-.151],[.272,-.307],[.116,-.203],[.278,-.127],[.29,.038]]);
  cut("snHook",.32,[[.176,.181],[.345,.162],[.402,.055],[.404,-.128],[.267,-.267],[.15,-.209],[.304,-.117],[.32,.044]]);
  cut("snBarb",.44,[[.274,-.266],[.076,-.222],[-.104,.026],[.058,-.032],[.083,.103],[.178,-.107]]);
  p.rect("snIron",-.281,.169,.48,.109,.107);
  p.rect("wgFlow",-.281,.169,.54,.047,.047);
  for(const x of [-.16,-.084,-.008])p.brace("snIron",x,.123,x+.047,.224,.02,.47);
}

export function fitSounding(folio,models){
  const project=(m,s,cx,cy,z,w,h,width,height,depth,draw)=>{
    draw(panel(m,([u,v,r])=>[(cx-s*u*w)/width,(cy+v*h)/height,s*(z+r*.0013)/depth],s));
  };
  const find=id=>models.find(m=>m.id===id);
  for(const s of [-1,1]){
    project(find("frontline-salvage"),s,.469,.805,.4292,.261,.109,2.1,1.65,.95,fish);
    // The cargo hatch has a slender open bay between two deep rubber fenders.
    // Hang the pennant by its short spar so both tail points clear those edges.
    fish(panel(find("frontline-screen-1"),([u,v,r])=>[
      (-1.052-s*(.155*u+.235*v))/3.4,(1.083-.507*u+.072*v)/1.85,
      s*(.2926+r*.0015)/.72],s));
    project(find("frontline-foundry"),s,-s*.521,.771,.45145,.533,.281,2.45,2,.95,hook);
    project(find("frontline-foundry"),s,-.544,1.900,.4082,.394,.239,2.45,2,.95,hook);
    // The pennant is stitched to the second pane of the raked wheelhouse,
    // inside its cream mullions. Its reverse is readable on the opposite pane.
    fish(panel(folio,([u,v,r])=>{
      const y=2.199+v*.9;
      return [-11.013-s*u*.873,y,-18.462+s*(1.411+(y-1.72)*.149/.997+.006+r*.003)];
    },s));
    // The lower arc of the opaque tank cap leaves the droplet, sandglass
    // and orange level gauge unobscured on both faces.
    hook(panel(folio,([u,v,r])=>[-10.05-s*u*.86,5.103+v*.55,s*(1.799+r*.0013)],s));
  }
}

// Delivery mark on the raked wheelhouse pane, in metres.
// Positive u follows the visitor's right. The fish is on the next pane.
function freshWaterMark(){
  const faces=[], cream=[255,239,193], aqua=[60,225,222], pool=[25,139,166];
  function paint(color,depth,points){
    faces.push({color,opacity:1,points:points.map(([u,v])=>[
      -9.962-u+.130*v/.997,2.2185+v,-16.9765+.149*v/.997+depth
    ])});
  }
  // A brushed rim, a low band of turquoise and one reflected fleck.
  paint(cream,.006,[[.012,.413],[.093,.296],[.202,.157],[.241,.072],[.228,-.008],
    [.172,-.083],[.083,-.122],[-.008,-.131],[-.118,-.106],[-.202,-.051],
    [-.236,.022],[-.226,.098],[-.166,.193],[-.082,.294]]);
  paint(aqua,.008,[[.007,.324],[.088,.219],[.161,.120],[.182,.056],[.164,-.008],
    [.108,-.056],[.01,-.081],[-.083,-.067],[-.149,-.023],[-.178,.042],
    [-.158,.115],[-.089,.202]]);
  paint(pool,.010,[[-.151,-.019],[-.087,-.063],[.01,-.08],[.107,-.055],
    [.163,-.007],[.179,.044],[.118,.009],[.021,-.017],[-.077,-.021]]);
  paint(cream,.012,[[-.058,.206],[-.041,.163],[-.088,.083],[-.106,.018],
    [-.139,.043],[-.132,.105]]);
  // Two tapering, uneven brush strokes. Split into convex strips for both renderers.
  function swell(color,y,scale,reverse){
    const line=[[-.366,-.009,.021],[-.27,.029,.053],[-.197,.029,.061],[-.076,-.012,.063],
      [.011,-.014,.058],[.135,.03,.059],[.213,.032,.056],[.289,.003,.058],[.367,-.015,.022]];
    const pt=([u,v,h],k)=>[u*scale*reverse,y+v+k*h];
    for(let i=1;i<line.length;i++){
      const a=line[i-1],b=line[i];
      paint(color,.006,[pt(a,.5),pt(b,.5),pt(b,-.5),pt(a,-.5)]);
    }
  }
  swell(cream,-.208,1,1);
  swell(aqua,-.332,.867,-1);
  return faces;
}
let waterPaint;
export function tugSignal(camera,eye,{active,player}){
  if(!active && player?.tugWater && camera.z>-16.88)return waterPaint??=freshWaterMark();
}
