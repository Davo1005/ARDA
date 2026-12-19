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
