import {box, face, strut} from "../../depot/geometry.js";

// The map carries the physics for these four surfaces. The tread noses follow its
// continuous incline, so the window, door and furniture align in Explore and Play.
function stoneFlight(model, surface, inside) {
  const acrossX = surface.axis === "x";
  const length = acrossX ? surface.width : surface.depth;
  const count = inside ? 7 : 6;
  for (let i = 0; i < count; i++) {
    const offset = length * ((i + .5) / count - .5);
    const top = surface.startY + (surface.endY - surface.startY) * (i + .5) / count;
    const x = surface.x + (acrossX ? offset : 0);
    const z = surface.z + (acrossX ? 0 : offset);
    const w = acrossX ? length / count : surface.width;
    const d = acrossX ? surface.depth : length / count;
    box(model, inside ? "deepElm" : "smokedStone", x, top / 2, z, w, top, d);
    box(model, inside ? "floorHoney" : "paleStone", x, top + .012, z, w, .024, d);
    box(model, inside ? "oiledElm" : "coping", x - (acrossX ? w / 2 : 0), top - .023,
      z - (acrossX ? 0 : d / 2), acrossX ? .047 : w + .03, .06, acrossX ? d + .03 : .058);
  }
}

function plasterBay(model, x, z, width, height, bottom, alongX) {
  const solid = (mat, y, span, h, depth) =>
    box(model, mat, x, y, z, alongX ? span : depth, h, alongX ? depth : span);
  solid("plasterWarm", bottom + height / 2, width, height, .27);
  solid("deepElm", bottom + .25, width + .025, .49, .32);
  solid("oiledElm", bottom + height - .10, width + .07, .2, .36);
  const bays = Math.ceil(width / 2.5);
  for (let i = 0; i <= bays; i++) {
    const offset = (i / bays - .5) * width;
    box(model, "deepElm", x + (alongX ? offset : 0), bottom + height / 2,
      z + (alongX ? 0 : offset), .155, height, .32);
  }
}

function turned(model, material, x, y, z, profile, sides = 12) {
  const ring = ([r,h], i) => [x + r*Math.cos(i*2*Math.PI/sides), y+h, z+r*Math.sin(i*2*Math.PI/sides)];
  for (let j=1; j<profile.length; j++) for (let i=0; i<sides; i++)
    face(model, material, [ring(profile[j-1],i), ring(profile[j],i), ring(profile[j],i+1), ring(profile[j-1],i+1)]);
  face(model, material, Array.from({length:sides}, (_,i)=>ring(profile.at(-1),sides-1-i)));
}

function bowl(model,x,y,z,r) {
  turned(model,"jadeEdge",x,y,z,[[r*.4,0],[r*.58,.025],[r,.10],[r*.9,.116],[r*.7,.09]]);
}

function teaTable(model) {
  const x=8.13,z=34.30,y=.84;
  box(model,"oiledElm",x,y+.455,z,1.77,.105,.98);
  box(model,"deepElm",x,y+.362,z,1.64,.09,.86);
  for(const dx of [-.70,.70]) for(const dz of [-.33,.33]) {
    strut(model,"oiledElm",[x+dx,y+.05,z+dz],[x+dx*.87,y+.37,z+dz*.80],.084,.094);
    box(model,"deepElm",x+dx,y+.057,z+dz,.16,.073,.145);
  }
  for(const dz of [-.80,.80]) {
    box(model,"dyed",x,y+.04,z+dz,.82,.07,.44);
    box(model,"paleDye",x,y+.079,z+dz,.75,.02,.37);
  }
  box(model,"heartwood",x+.18,y+.523,z,.83,.035,.48);
  const teaY=y+.543;
  for(const [dx,dz] of [[.30,-.12],[.45,.10],[-.35,-.20]]) bowl(model,x+dx,teaY,z+dz,.105);
  turned(model,"celadon",x-.10,teaY,z+.09,[[.11,0],[.18,.06],[.185,.18],[.114,.24],[.117,.26]]);
  turned(model,"jadeEdge",x-.10,teaY+.26,z+.09,[[.12,0],[.068,.035],[.03,.064]]);
  strut(model,"celadon",[x-.25,teaY+.11,z+.09],[x-.41,teaY+.265,z+.09],.084,.076);
  for(const [a,b] of [[[.04,.17],[.15,.245]],[[.15,.245],[.16,.08]],[[.16,.08],[.03,.06]]])
    strut(model,"celadon",[x+a[0],teaY+a[1],z+.09],[x+b[0],teaY+b[1],z+.09],.035);
  for(const level of [1.17,1.72,2.30]) {
    box(model,"oiledElm",6.66,level,34.03,.66,.087,2.12);
    for (const dz of [-.64,.04,.64]) {
      if(level<2) bowl(model,6.70,level+.046,34.03+dz,.15);
      else turned(model,"glaze",6.68,level+.044,34.03+dz,[[.095,0],[.18,.10],[.14,.27],[.089,.32]]);
    }
  }
  for(const zEnd of [33,35.06]) box(model,"deepElm",6.55,1.70,zEnd,.45,1.71,.067);
}

function sleepingRoom(model) {
  const floor=2.02;
  // The mattress sits low on the warm ondol floor; the folded quilts have coloured bindings.
  for(const [i,[material,w,d]] of [["dyed",1.62,2.28],["newPaper",1.55,2.20],["paleDye",1.54,1.64]].entries())
    box(model,material,15.53,floor+.065+i*.065,34.51+(i===2?.26:0),w,.093,d);
  for(const dx of [-.69,.69]) box(model,"dyed",15.53+dx,floor+.244,34.77,.055,.021,1.61);
  for(let i=0;i<6;i++) box(model,"jadeEdge",15.53,floor+.244,34.06+i*.25,1.35,.012,.016);
  box(model,"unbleached",15.53,floor+.22,33.65,.73,.24,.36);
  for(const dx of [-.31,.31]) box(model,"persimmon",15.53+dx,floor+.225,33.65,.07,.247,.37);
  box(model,"deepElm",17.72,2.73,34.67,.66,1.39,2.0);
  box(model,"oiledElm",17.72,3.47,34.67,.75,.11,2.13);
  for(const dz of [-.48,.48]) {
    box(model,"oiledElm",17.372,2.76,34.67+dz,.06,1.13,.88);
    box(model,"deepElm",17.334,2.76,34.67+dz,.018,.87,.68);
    box(model,"bronze",17.31,2.86,34.67+dz,.05,.12,.12);
  }
  for(const [i,mat] of ["dyed","newPaper","paleDye"].entries())
    box(model,mat,17.68,3.56+i*.093,35,.50,.093,.91);
  turned(model,"jar",17.65,3.53,34.10,[[.10,0],[.17,.09],[.16,.22],[.083,.30]]);
}

function courtWindow(model) {
  const z=30.30, left=13.65, right=17.20;
  box(model,"plasterWarm",14.82,1.42,z,6.85,2.84,.34);
  for(const [x,w] of [[12.52,2.26],[17.71,1.02]]) plasterBay(model,x,z,w,2.37,2.84,true);
  box(model,"deepElm",(left+right)/2,2.88,z,right-left+.20,.14,.53);
  box(model,"deepElm",(left+right)/2,4.66,z,right-left+.20,.16,.47);
  box(model,"plasterWarm",(left+right)/2,4.99,z,right-left,.52,.28);
  for(const x of [left,right]) box(model,"oiledElm",x,3.79,z,.17,1.88,.48);
  // Hinged shutters fold up above the opening. Thin crossbars leave the gate in view.
  for(const x of [14.50,16.34]) {
    box(model,"screenPaper",x,4.68,29.85,1.63,.093,.87);
    for(const dx of [-.77,-.25,.25,.77]) box(model,"oiledElm",x+dx,4.675,29.85,.045,.11,.91);
    box(model,"oiledElm",x,4.675,29.41,1.68,.12,.065);
    strut(model,"bronze",[x,4.69,29.46],[x,5.01,30.08],.03);
  }
  box(model,"oiledElm",14.82,2.74,30.09,6.86,.14,.10);
}

function floorsAndLight(model) {
  box(model,"smokedStone",8.70,.404,33.28,5.02,.81,6.16);
  for(let i=0;i<10;i++) {
    const x=6.45+i*.50;
    box(model,i%3?"floorElm":"floorHoney",x,.824,33.28,.493,.036,6.15);
    for(const z of [30.58,33.15+(i%3)*.22,35.98]) box(model,"deepElm",x,.845,z,.028,.006,.035);
  }
  box(model,"smokedStone",15.81,.995,33.28,4.92,1.99,6.16);
  for(let i=0;i<7;i++) for(let j=0;j<6;j++) {
    box(model,(i+j)%4?"unbleached":"fibre",13.70+i*.70,2.009,30.73+j*1.02,.697,.021,1.016);
  }
  // Fall of light from the door and raised window, then contact shade below the furniture.
  function patch(mat,y,x0,x1,z0,z1,skew) {
    face(model,mat,[[x0,y,z0],[x0+skew,y,z1],[x1+skew,y,z1],[x1,y,z0]]);
  }
  patch("floorLight",.849,7.27,9.41,30.47,32.05,.48);
  patch("deepElm",.85,7.28,8.99,33.84,34.89,.19);
  patch("newPaper",2.024,13.84,17.0,30.51,32.19,.37);
  for(const x of [14.49,16.32]) patch("unbleached",2.029,x,x+.055,30.51,32.19,.37);
  patch("weathered",2.026,14.73,16.4,33.43,35.79,.17);
}

export function buildPineHanok(model, roof, layout) {
  const surfaces=layout.walkSurfaces.filter(s=>s.id?.startsWith("hanok-"));
  for(const s of surfaces) if(s.startY!==s.endY) stoneFlight(model,s,s.axis==="x");
  floorsAndLight(model);
  plasterBay(model,6.2,33.28,6.20,4.40,.84,false);
  plasterBay(model,18.2,33.28,6.20,3.22,2.02,false);
  plasterBay(model,12.2,36.25,12.25,4.40,.84,true);
  plasterBay(model,6.72,30.30,1.06,4.40,.84,true);
  plasterBay(model,10.42,30.30,1.94,4.40,.84,true);
  plasterBay(model,11.48,31.16,1.65,4.40,.84,false);
  plasterBay(model,11.48,35.53,1.37,4.40,.84,false);
  for(const [z,depth] of [[31.15,1.68],[35.56,1.42]]) {
    box(model,"smokedStone",12.275,1.01,z,2.15,2.02,depth);
    box(model,"plasterWarm",12.37,3.60,z,1.96,3.16,depth);
    box(model,"deepElm",12.37,2.22,z,1.98,.40,depth+.035);
  }
  for(const z of [32.01,34.82]) box(model,"deepElm",11.48,2.96,z,.33,4.13,.20);
  box(model,"deepElm",11.48,4.38,33.415,.36,.25,3.04);
  for(const x of [7.20,9.50]) box(model,"oiledElm",x,2.73,30.26,.21,3.77,.43);
  box(model,"deepElm",8.35,3.79,30.26,2.50,.23,.45);
  box(model,"screenPaper",8.35,4.54,30.29,2.21,1.27,.19);
  for(const x of [7.55,7.95,8.35,8.75,9.15]) box(model,"oiledElm",x,4.54,30.29,.062,1.30,.24);
  courtWindow(model);
  for(const x of [6.22,9.51,13.65,18.18]) {
    box(model,"deepElm",x,2.86,30.04,.20,4.79,.26);
    box(model,"paleStone",x,.50,30.04,.36,.25,.40);
    strut(model,"oiledElm",[x,4.28,30.06],[x,5.16,29.28],.14,.17);
  }
  box(model,"deepElm",12.2,5.11,30.0,12.62,.25,.34);
  box(model,"floorElm",12.20,5.29,33.27,12.72,.15,6.99);
  for(let i=0;i<21;i++) box(model,"deepElm",6.06+i*.61,5.24,33.23,.095,.175,7.77);
  roof(model,12.2,5.44,33.23,13.41,7.55,1.54);
  teaTable(model);
  sleepingRoom(model);
}
