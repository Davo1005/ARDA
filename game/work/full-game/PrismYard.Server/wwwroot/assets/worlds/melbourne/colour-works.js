import {box, face, mesh, strut} from "../../depot/geometry.js";
import {sign} from "./arcade.js";

function floorTile(model,material,x0,z0,x1,z1,y) {
  face(model,material,[[x0,y,z0],[x0,y,z1],[x1,y,z1],[x1,y,z0]]);
}

// The doorway plane supplies a local horizontal axis as seen from outside.
function entrance(model,door,sideLabel,innerLabel) {
  const {x,z,width,height}=door;
  const square=door.axis==="x";
  const at=(u,y,d)=>square?[x+u,y,z-d]:[x+d,y,z+u];
  function part(material,u,y,d,w,h,t) {
    box(model,material,...at(u,y,d),square?w:t,h,square?t:w);
  }
  const wallHeight=4.60;
  part("umber",0,(height+wallHeight)/2,0,width,wallHeight-height,.20);
  for(const edge of [-1,1]) {
    const u=edge*(width/2+.055);
    part("ink",u,height/2,0,.106,height,.25);
    part("bluestone",u,.13,.02,.11,.26,.28);
  }
  part("ink",0,height+.045,0,width+.22,.09,.27);
  // Blue and warm-grey aggregate in the threshold match the exterior lane paving.
  part("bluestone",0,.016,0,width,.032,.48);
  for(const u of [-.36,-.18,0,.18,.36]) part("steel",u,.035,.115,.030,.004,.173);
  if(square) {
    const panelY=height+.255;
    part("sandstone",0,panelY,.105,3.82,.53,.17);
    part("ink",0,panelY,.201,3.66,.44,.065);
    for(const dy of [-.185,.185]) part("gold",0,panelY+dy,.24,3.55,.019,.015);
    sign(model,sideLabel,.063,(u,v)=>at(u,panelY+v,.249));
    for(const u of [-1.51,1.51]) for(const [i,color] of ["coral","pollen","jade"].entries()) {
      const y=panelY+.105-.105*i;
      face(model,color,[[u-.08,y+.028],[u+.08,y+.028],[u+.055,y-.028],[u-.105,y-.028]]
        .map(([p,h])=>at(p,h,.247)));
    }
    // Narrow glazed sidelights fit the remaining brick piers on the square.
    for(const u of [-1.53,1.43]) {
      part("ink",u,1.43,.116,.48,1.60,.10);
      part("skyPane",u,1.44,.174,.36,1.43,.037);
      for(const h of [1.05,1.68]) part("mint",u,h,.198,.39,.038,.030);
      part("ecru",u,.61,.143,.56,.08,.19);
    }
    part("verandaShade",0,3.34,.28,3.97,.085,.65);
    part("patina",0,3.295,.611,3.98,.131,.042);
    for(const u of [-1.53,1.50]) {
      strut(model,"steel",at(u,3.33,.53),at(u,3.83,.105),.031);
    }
  } else {
    part("green",0,height+.23,.142,1.60,.34,.10);
    part("copper",0,height+.397,.145,1.70,.045,.16);
    sign(model,sideLabel,.050,(u,v)=>at(u,height+.23+v,.202));
    // A narrow protected sill at each edge leaves the centre clear for hand deliveries.
    for(const u of [-width/2-.105,width/2+.105]) {
      part("frame",u,.50,.11,.114,.88,.085);
      part("steel",u,.96,.116,.13,.042,.099);
    }
  }
  part("green",0,height+.17,-.145,1.40,.29,.078);
  sign(model,innerLabel,.041,(u,v)=>at(-u,height+.17+v,-.191));
}

function enamelBadge(model) {
  // A little die-cut ink drop on the square-side brick pier carries three registration colours.
  const x=17.54,z=-14.548,y=1.48;
  const at=(u,h,d)=>[x+u,y+h,z-d];
  box(model,"ink",x,y,z-.18,.49,.68,.04);
  for(const [color,u,h] of [["jade",-.071,-.040],["coral",.065,-.042],["pollen",0,.080]]) {
    const outline=[[0,.15],[.078,.036],[.099,-.034],[.080,-.093],[.033,-.128],[-.032,-.128],[-.080,-.094],[-.099,-.034],[-.078,.036]];
    face(model,color,outline.map(([dx,dy])=>at(u+dx,h+dy,.209+(color==="pollen"?.003:0))));
  }
  for(const dx of [-.19,.19]) for(const dy of [-.275,.275])
    box(model,"copper",x+dx,y+dy,z-.205,.030,.030,.016);
}

// Spring clips hold three ink drawdowns just above the washproof lining.
function drawdownRail(model,x,z) {
  box(model,"green",x,1.94,z,.045,.078,1.66);
  for(const [i,tone] of ["colourTurquoise","colourYellow","colourVermilion"].entries()) {
    const cz=z+(i-1)*.49, tilt=(i-1)*.027;
    const paper=(u,v,depth)=>[x+depth,1.714+v-u*tilt,cz+u+v*tilt];
    const sheet=(mat,points,depth)=>face(model,mat,points.map(([u,v])=>paper(u,v,depth)));
    sheet("colourPaper",[[-.198,.215],[.198,.215],[.198,-.215],[-.198,-.215]],.034);
    sheet(tone,[[-.157,.107],[.143,.114],[.151,.059],[.144,.007],[.155,-.051],[-.142,-.057],[-.15,-.038],[-.137,-.019],[-.155,.02]],.039);
    for(let j=0;j<3;j++)
      sheet("ecru",[[-.14+j*.053,-.016],[-.111+j*.053,-.016],[-.104+j*.053,-.034],[-.134+j*.053,-.034]],.042);
    for(let j=0;j<=i;j++)
      sheet("ink",[[-.15+j*.038,-.105],[-.13+j*.038,-.105],[-.13+j*.038,-.145],[-.15+j*.038,-.145]],.042);
    box(model,"steel",x+.054,1.918,cz,.041,.064,.078);
  }
}

function interior(model,west,east,south,north) {
  const x=(west+east)/2,z=(south+north)/2,w=east-west,d=north-south;
  floorTile(model,"grout",west,south,east,north,.006);
  // Long, staggered terrazzo tiles make the open east side of the bench easy to read.
  for(let row=0;row<15;row++){
    const z0=south+row*d/15,z1=z0+d/15;
    for(let col=-1;col<5;col++) {
      const start=west+(col+(row%2)*.5)*w/4;
      const x0=Math.max(west,start),x1=Math.min(east,start+w/4);
      if(x1-x0<.1) continue;
      floorTile(model,(col+row*3)%7===1?"softFloor":"terrazzo",x0+.009,z0+.009,x1-.009,z1-.009,.015);
    }
  }
  // An enamel splashback faces the working side of the bench. The surrounding brick stays exposed.
  box(model,"ecru",west+.210,1.68,z,.027,3.36,d-.41);
  box(model,"blueTile",west+.230,.674,z,.032,1.23,d-.42);
  for(let i=0;i<23;i++) {
    const cz=south+.30+i*.377;
    box(model,"patina",west+.25,.674,cz,.011,1.22,.011);
  }
  for(const h of [.265,.64,1.016]) box(model,"patina",west+.25,h,z,.011,.012,d-.42);
  box(model,"mint",west+.251,1.306,z,.042,.065,d-.42);
  box(model,"frame",west+.243,.096,z,.071,.144,d-.42);
  box(model,"ecru",x,1.69,north-.21,w-.42,3.38,.041);
  box(model,"blueTile",x,.53,north-.237,w-.42,.91,.032);
  box(model,"mint",x,1.02,north-.257,w-.42,.066,.039);
  // Restored inner steel windows are set above the carrying route.
  for(const cz of [-12.69,-10.37]) {
    box(model,"frame",east-.209,2.32,cz,.055,1.04,1.96);
    for(const k of [-1,0,1]) {
      box(model,"skyPane",east-.243,2.32,cz+k*.61,.033,.90,.56);
      box(model,"mint",east-.267,2.42,cz+k*.61,.025,.029,.56);
    }
    box(model,"sandstone",east-.25,1.775,cz,.158,.075,2.06);
  }
  // A shallow clerestory ceiling sits beneath the original flat parapet.
  box(model,"ecru",x,3.55,z,w-.30,.14,d-.28);
  for(const cz of [-13.72,-11.31,-8.89,-6.47]){
    box(model,"frame",x,3.39,cz,w-.28,.18,.11);
    box(model,"ink",x,3.316,cz,w-.28,.032,.18);
  }
  for(const cz of [-12.49,-10.10,-7.70]) {
    box(model,"steel",x+.82,3.465,cz,.94,.038,1.76);
    box(model,"skylight",x+.82,3.439,cz,.845,.022,1.65);
    for(const n of [-.49,0,.49]) box(model,"mint",x+.82,3.424,cz+n,.854,.020,.032);
  }
}

export function buildColourWorks(layout) {
  const model=mesh("melbourne-colour-works");
  const walls=layout.blocks.filter(b=>b.id.startsWith("colour-")&&b.kind==="wall");
  for(const b of walls) box(model,"umber",b.x,b.h/2,b.z,b.w,b.h,b.d);
  const back=walls.find(b=>b.id==="colour-north"), westWall=walls.find(b=>b.id==="colour-ribbon-wall");
  const west=back.x-back.w/2,east=back.x+back.w/2;
  const south=westWall.z-westWall.d/2,north=westWall.z+westWall.d/2;
  // Same cornice, roof heights, and north-end bays as the old colour shop.
  box(model,"frame",back.x,back.h+.075,westWall.z,back.w+.15,.15,westWall.d+.15);
  for(const cx of [18,20]) {
    box(model,"ink",cx,2.05,north+.04,1.36,2.90,.08);
    box(model,"pane",cx,2.24,north+.092,1.102,2.10,.028);
    box(model,"copper",cx,2.55,north+.114,1.17,.075,.035);
    box(model,"ecru",cx,3.62,north+.074,1.57,.20,.17);
  }
  for(const cz of [-13,-10,-7]) {
    // The west ribbon mural is a separate original mesh. Keep its foreground unobstructed.
    for(const dx of [-1,1]) {
      const edge=dx<0?west:east;
      const lift=dx>0&&cz===-7?.47:0;
      const depth=dx<0?.008:.07;
      box(model,"ink",edge+dx*depth,3.37+lift,cz,.03,1.43,2.16);
      box(model,"pane",edge+dx*(depth+.014),3.37+lift,cz,.018,1.18,1.97);
      box(model,"ecru",edge+dx*(depth+.021),2.66+lift,cz,.035,.10,2.33);
    }
  }
  for(const d of layout.doors.filter(d=>d.id.startsWith("colour-"))) {
    if(d.id==="colour-square-door") entrance(model,d,"INK WORKS","EXIT");
    else entrance(model,d,"INK","PRESS");
  }
  for(let i=0;i<7;i++) {
    const x=17.45+i*.516;
    box(model,"frame",x,3.99,south-.046,.498,.59,.078);
    box(model,"skyPane",x,3.99,south-.104,.446,.50,.039);
  }
  interior(model,west,east,south,north);
  const bench=layout.blocks.find(b=>b.id==="colour-ink-bench");
  drawdownRail(model,west+.255,bench.z);
  enamelBadge(model);
  return model;
}
