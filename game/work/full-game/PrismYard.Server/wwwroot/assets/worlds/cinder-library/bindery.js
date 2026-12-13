import {box, face, instance, mesh, strut} from "../../depot/geometry.js";
import plan from "../../maps/cinder-library.json" with {type:"json"};

// GAME-LEGAL-03 · Original UX/UI 04 artwork for Prism Yard. Distances are metres.
const colors = {
  bindPitch: "#3e3934", bindHeartwood: "#684334", bindOak: "#a57348",
  bindEndgrain: "#d1a472", bindCut: "#bc8b54", bindBronze: "#82705a",
  bindCloth: "#314f4d", bindCover: "#975248", bindStock: "#e8d7b0",
  bindDeckle: "#fff1c9", bindFold: "#bba888", bindLime: "#d9c5a4",
  bindSlate: "#627d77", bindMortar: "#807266", bindTile: "#af8165",
  bindBrick: "#ac6c55", bindDusk: "#966952", bindGlass: "#bbd5c5",
  bindOakLate: "#805736", bindOakPore: "#93613d", bindOakRay: "#bd8b58",
  bindRubbedOak: "#d0a273"
};
const materials = Object.fromEntries(Object.entries(colors).map(([id, color]) => [id, {color}]));

const press = mesh("cinder-bindery-standing-press");
const workshop = mesh("cinder-bindery-workshop");
const path = mesh("cinder-bindery-court-paving");

function pedestalRing(model, material, lowY, highY, lowRadius, highRadius) {
  const sectors = 16;
  const rim = (i, y, r) => [r * Math.cos(i * 2 * Math.PI / sectors), y, r * Math.sin(i * 2 * Math.PI / sectors)];
  for (let i = 0; i < sectors; i++) {
    face(model, material, [rim(i,lowY,lowRadius), rim(i,highY,highRadius),
      rim(i+1,highY,highRadius), rim(i+1,lowY,lowRadius)]);
  }
  face(model, material, Array.from({length:sectors}, (_,i) => rim(sectors-i, highY, highRadius)));
}

// The near upright is quartered oak. Longitudinal ribbons follow its two
// exposed planes. Only the small patch at hand height rounds the front arris.
function nearOakUpright() {
  const left = .465, right = .667, back = -.295, front = .005;
  const sections = [[.38,0],[1.22,0],[1.256,.009],[1.28,.024],
    [1.306,.020],[1.34,.027],[1.38,.017],[1.412,.011],[1.435,0],[2.36,0]];
  function corners(y, wear) {
    return [[left,y,back],[left,y,front],[right-wear,y,front],
      [right,y,front-wear],[right,y,back]];
  }
  const rings = sections.map(([y,wear]) => corners(y,wear));
  for (let i=1; i<rings.length; i++) {
    const lower = rings[i-1], upper = rings[i];
    for (let side=0; side<5; side++) {
      const next = (side+1)%5;
      if (side===2) {
        const [lowWear, highWear] = [sections[i-1][1],sections[i][1]];
        if (lowWear || highWear) {
          const bevel = [lower[side],lower[next],upper[next],upper[side]];
          if (!lowWear) bevel.splice(1,1);
          if (!highWear) bevel.pop();
          face(press,"bindRubbedOak",bevel);
        }
      } else {
        face(press,"bindOak",[lower[side],lower[next],upper[next],upper[side]]);
      }
    }
  }
  face(press,"bindOak", [rings[0][4],rings[0][2],rings[0][1],rings[0][0]]);
  const top = rings.at(-1);
  face(press,"bindEndgrain", [top[0],top[1],top[2],top[4]]);

  // Each station sets height, position across the board, and grain width.
  // Use separate paths for latewood and rays so their widths and ends vary.
  function grain(onSide, material, stations) {
    const point = (y,u) => onSide ? [right+.0007,y,back+u] : [right-u,y,front+.0007];
    for (let i=1; i<stations.length; i++) {
      const [y0,u0,w0]=stations[i-1], [y1,u1,w1]=stations[i];
      face(press,material,[point(y0,u0+w0/2),point(y0,u0-w0/2),
        point(y1,u1-w1/2),point(y1,u1+w1/2)]);
    }
  }
  grain(true,"bindOakLate",[[.49,.080,.004],[.79,.105,.017],[1.07,.101,.028],
    [1.29,.081,.021],[1.47,.073,.011],[1.68,.091,.020],[1.99,.132,.013],[2.26,.138,.004]]);
  grain(true,"bindOakRay",[[.76,.141,.005],[1.03,.151,.015],[1.27,.117,.020],
    [1.45,.102,.012],[1.67,.127,.005]]);
  grain(true,"bindOakPore",[[1.04,.151,.006],[1.25,.176,.013],[1.46,.171,.018],
    [1.68,.153,.010],[1.91,.147,.003]]);
  grain(true,"bindOakRay",[[1.53,.202,.004],[1.73,.214,.013],[1.96,.200,.011],[2.20,.178,.003]]);
  grain(true,"bindOakLate",[[.55,.239,.004],[.91,.250,.017],[1.19,.235,.011],[1.34,.210,.003]]);
  grain(false,"bindOakLate",[[.53,.051,.004],[.82,.060,.010],[1.15,.049,.015],
    [1.43,.054,.012],[1.64,.066,.006],[1.91,.059,.003]]);
  grain(false,"bindOakRay",[[.84,.119,.003],[1.08,.112,.008],[1.37,.130,.014],
    [1.59,.135,.009],[1.88,.112,.005],[2.15,.097,.002]]);
  grain(false,"bindOakPore",[[1.31,.170,.004],[1.57,.164,.009],[1.80,.142,.008],[2.06,.129,.002]]);
}

// A freestanding bookbinder's press. Lifted rails, wedged uprights, a lead screw
// and a stack of sewn signatures leave negative space around the mechanism.
for (const side of [-1,1]) {
  box(press, "bindPitch", side*.51, .064, 0, .38, .128, 1.60);
  box(press, "bindHeartwood", side*.51, .39, 0, .255, .60, 1.18);
  if (side===1) {
    nearOakUpright();
  } else {
    box(press, "bindOak", side*.566, 1.37, -.145, .202, 1.98, .30);
    box(press, "bindCut", side*.566, 1.41, .009, .062, 1.77, .009);
  }
  for (const y of [.78, 2.05]) {
    box(press, "bindBronze", side*.566, y, -.145, .222, .075, .324);
    box(press, "bindPitch", side*.566, y, .026, .038, .036, .012);
  }
}
box(press, "bindHeartwood", 0, .57, .025, 1.33, .25, 1.37);
box(press, "bindOak", 0, .735, .025, 1.40, .105, 1.43);
box(press, "bindCloth", 0, .82, .04, 1.08, .074, 1.23);
const signatures = ["bindStock", "bindFold", "bindDeckle", "bindStock"];
for (let i=0; i<16; i++) {
  const offset = .012 * Math.sin(i*2.1);
  const y = .86 + .032*i;
  box(press, signatures[i%signatures.length], offset, y, .045+.008*Math.cos(i), .943, .032, 1.134);
  if (i%4===1) box(press, "bindCover", offset, y+.012, .045, .99, .013, 1.15);
}
box(press, "bindCloth", 0, 1.38, .04, 1.048, .05, 1.21);
box(press, "bindEndgrain", 0, 1.472, .02, 1.085, .136, 1.23);
box(press, "bindHeartwood", 0, 2.1, -.145, 1.39, .25, .36);
for (const side of [-1,1]) {
  box(press, "bindEndgrain", side*.565, 2.305, -.145, .162, .19, .24);
  box(press, "bindBronze", side*.565, 2.104, .047, .09, .087, .024);
}
pedestalRing(press, "bindBronze", 1.54, 1.59, .17, .202);
pedestalRing(press, "bindHeartwood", 1.59, 1.72, .202, .115);
pedestalRing(press, "bindHeartwood", 1.72, 2.33, .089, .089);
const pitch = .095, stepsPerTurn = 18;
const threadPoint = (step, radius, rise) => {
  const angle = step*2*Math.PI/stepsPerTurn;
  return [radius*Math.cos(angle), 1.73 + pitch*step/stepsPerTurn + rise, radius*Math.sin(angle)];
};
for (let i=0; i<6*stepsPerTurn; i++) {
  face(press, "bindCut", [threadPoint(i,.084,.044), threadPoint(i+1,.084,.044),
    threadPoint(i+1,.136,.024), threadPoint(i,.136,.024)]);
  face(press, "bindOak", [threadPoint(i,.136,.024), threadPoint(i+1,.136,.024),
    threadPoint(i+1,.084,0), threadPoint(i,.084,0)]);
}
pedestalRing(press, "bindBronze", 2.31, 2.387, .106, .134);
strut(press, "bindEndgrain", [-.44,2.335,-.28], [.44,2.335,.28], .072);
for (const side of [-1,1]) box(press, "bindHeartwood", side*.44, 2.335, side*.28, .105, .095, .11);

function floorQuad(model, material, x0, z0, x1, z1, height) {
  face(model, material, [[x0,height,z0],[x0,height,z1],[x1,height,z1],[x1,height,z0]]);
}

// Tile joints point north from the old courtyard's paper medallion. At the
// existing herb border, three thick pavers cross above the low foliage.
for (let i=0; i<9; i++) {
  const z = 5.75 + i*1.04;
  const height = Math.max(0, .215 - .19*Math.abs(z-10.8));
  for (let j=0; j<3; j++) {
    box(path, j===1 ? "bindLime" : "bindTile", 15.08 + .92*j, (height-.06)/2, z+.48, .905, height+.075, .985);
  }
}
floorQuad(workshop, "bindMortar", 11.2,15.2,20.8,24.8,.022);
for (let course=0; course<10; course++) {
  const z = 15.2 + course*.96;
  const offset = course%2 ? .78 : 0;
  for (let x=11.2-offset; x<20.8-.02; x+=1.6) {
    const l=Math.max(x,11.2)+.018, r=Math.min(x+1.6,20.8)-.018;
    if (r>l) floorQuad(workshop, course%3===0 ? "bindDusk" : "bindTile", l,z+.018,r,z+.942,.028);
  }
}
for (const x of [13.82,18.18]) {
  box(workshop, "bindPitch", x,1.60,14.83,.19,3.20,.21);
  box(workshop, "bindEndgrain", x,1.62,14.707,.075,3.19,.033);
}
for (const z of [17.82,22.18]) {
  box(workshop,"bindOak",10.825,1.6,z,.23,3.20,.17);
  box(workshop,"bindEndgrain",11.212,1.6,z,.035,3.20,.09);
}
box(workshop, "bindHeartwood", 16,3.36,14.82,4.55,.31,.3);
box(workshop, "bindCloth", 10.84,3.36,20,.27,.30,4.54);
box(workshop, "bindOak", 11.18,3.36,20,.19,.30,4.54);

// On the entrance lintel the three folded signatures form a maker's mark.
for (let i=0; i<3; i++) {
  const y=3.35+.072*i;
  strut(workshop,"bindDeckle",[15.42,y+.12,14.643],[16,y,14.643],.044);
  strut(workshop,"bindDeckle",[16,y,14.643],[16.58,y+.12,14.643],.044);
}

// Two shallow sawtooth roof bays bring cool northern light to the drying wall.
// The eaves and interior rafters sit entirely above the 3.2 m clear openings.
for (const z of [15,20]) {
  const lowY=4.27, highY=5.16, outside=4.35;
  face(workshop,"bindSlate", [[10.76,lowY+.10,z-.15],[10.76,highY+.10,z+4.91],
    [21.24,highY+.10,z+4.91],[21.24,lowY+.10,z-.15]]);
  face(workshop,"bindLime", [[21.24,lowY,z-.15],[21.24,highY,z+4.91],
    [10.76,highY,z+4.91],[10.76,lowY,z-.15]]);
  for (const x of [11.05,13.55,16,18.45,20.95]) {
    strut(workshop,"bindOak",[x,lowY-.085,z-.1],[x,highY-.085,z+4.89],.11,.16);
  }
  for (const x of [10.93,21.07]) {
    face(workshop,"bindBrick",[[x,4.18,z],[x,lowY,z],[x,highY,z+4.91],[x,4.18,z+4.91]]);
  }
  for (let bay=0; bay<5; bay++) {
    const x=11+2*bay;
    face(workshop,"bindGlass",[[x,outside,z+4.91],[x+2,outside,z+4.91],
      [x+2,highY,z+4.91],[x,highY,z+4.91]]);
    box(workshop,"bindHeartwood",x,(outside+highY)/2,z+4.91,.085,highY-outside,.14);
  }
  box(workshop,"bindOak",16,outside,z+4.92,10.3,.13,.15);
  box(workshop,"bindPitch",16,highY+.055,z+4.93,10.5,.135,.16);
}

// Narrow battens and suspended book cloth set the drying wall apart from the
// reading room shelves. Their depth stays within 14 cm of the inner wall.
box(workshop,"bindCloth",16,2.25,24.77,8.95,2.40,.05);
box(workshop,"bindOak",16,3.35,24.69,9.10,.12,.09);
for (let panel=0; panel<7; panel++) {
  const x=12.18+1.23*panel, bottom=1.55+.11*(panel%3), top=3.21;
  const dye=["bindStock","bindBrick","bindSlate"][panel%3];
  face(workshop,dye,[[x-.46,bottom,24.68],[x-.45,top,24.68],[x,top,24.63],[x,bottom+.055,24.61]]);
  face(workshop,dye,[[x,bottom+.055,24.61],[x,top,24.63],[x+.43,top,24.69],[x+.46,bottom-.035,24.69]]);
  for (const dx of [-.30,.30]) box(workshop,"bindBronze",x+dx,3.225,24.64,.055,.115,.075);
}

const pressBlock = plan.blocks.find(block => block.id === "bindery-press");
export const binderyArt = {
  materials,
  meshes: [press, workshop, path],
  instances: [instance(press.id,pressBlock.x,0,pressBlock.z,Math.PI/2),
    instance(workshop.id,0,0,0), instance(path.id,0,0,0)]
};
