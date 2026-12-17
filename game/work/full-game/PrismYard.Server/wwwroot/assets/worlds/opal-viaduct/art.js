// GAME-LEGAL-03 / EXP-WORLD-UX02. Original Prism Yard artwork by UX/UI 02.
// The project supplies the geometry primitives and Backend 02's physical map.
// The bridgehouse, pearl lens, paired lanterns, deck inlays and landscape are authored here and in landscape.js.
import {box, face, instance, mesh, strut} from "../../depot/geometry.js";
import plan from "../../maps/opal-viaduct.json" with {type:"json"};
import {colors, viaductLandscape} from "./landscape.js";

// The bridgehouse drawing uses its own passage and portals.
const passageWalls = new Set(["south-west","south-east","west","east","north-west","north-east"]);
const layout = {...plan, blocks:plan.blocks.filter(block => passageWalls.has(block.id)),
  doors:plan.doors.filter(door => door.id === "entry" || door.id === "exit")};

const deck = mesh("opal-inlaid-deck");
const house = mesh("opal-bridgehouse-masonry");
const roof = mesh("opal-vault-and-lanterns");
const entrance = layout.doors.find(door => door.id === "entry");
const exit = layout.doors.find(door => door.id === "exit");
const west = layout.blocks.find(wall => wall.id === "west");
const east = layout.blocks.find(wall => wall.id === "east");
const center = layout.rooms[0];
const spring = west.h;

function paving(material, x, z, width, depth, y) {
  face(deck, material, [
    [x-width/2,y,z-depth/2], [x-width/2,y,z+depth/2],
    [x+width/2,y,z+depth/2], [x+width/2,y,z-depth/2]
  ]);
}

const size = layout.halfSize;
paving("stoneBed", 0, 0, 2*size, 2*size, -.075);
// Staggered limestone slabs turn the surrounding deck into a continuous walkable surface.
for (let row = 0; row < 12; row++) {
  const z = -size + (row+.5)*size/6;
  for (let col = -1; col < 10; col++) {
    const left = Math.max(-size, -size + (col + (row%2)*.5)*size/5);
    const right = Math.min(size, -size + (col+1 + (row%2)*.5)*size/5);
    if (right > left) paving((row+col)%4 === 0 ? "limestone" : "walk",
      (right+left)/2, z, right-left-.045, size/6-.045, -.055);
  }
}

for (const route of layout.exteriorRoutes) {
  for (let i = 1; i < route.length; i++) {
    const a = route[i-1], b = route[i];
    const dx = b.x-a.x, dz = b.z-a.z, length = Math.hypot(dx,dz);
    paving("slate", (a.x+b.x)/2, (a.z+b.z)/2, Math.abs(dx)||2.5, Math.abs(dz)||2.5, -.035);
    for (let t = .75; t < length; t += 2.4) {
      const x = a.x+dx*t/length, z = a.z+dz*t/length;
      for (const side of [-1,1]) {
        paving("nacre", x+side*dz/length, z-side*dx/length,
          dz === 0 ? .72 : .12, dz === 0 ? .12 : .72, -.018);
      }
    }
  }
}
const passageDepth = exit.z-entrance.z;
const width = east.x-west.x;
const first = layout.route[0], last = layout.route.at(-1);
paving("chalk", center.x, (first.z+last.z)/2, entrance.width, last.z-first.z+6, -.01);
paving("limestone", center.x, center.z, width, passageDepth, -.004);
paving("walk", center.x, center.z, entrance.width, passageDepth, .002);
for (const side of [-1,1]) {
  paving("bronze", center.x+side*(entrance.width/2-.13), center.z, .09, last.z-first.z+6, .012);
}
for (let z = entrance.z+1; z < exit.z; z += 2) {
  paving("paleJoint", center.x, z, width-.42, .035, .016);
}
for (const door of layout.doors) paving("patina", door.x, door.z, door.width, .25, .022);

// Every opaque wall uses precisely its collider's footprint. Horizontal joints stay on the face.
for (const wall of layout.blocks) {
  const alongX = wall.w > wall.d;
  box(house, "limestone", wall.x, wall.h/2, wall.z, wall.w, wall.h, wall.d);
  for (const [y, h, mat] of [[.22,.44,"pier"], [.46,.08,"copper"], [2.67,.085,"stoneBed"],
    [wall.h-.16,.28,"chalk"]]) {
    box(house, mat, wall.x, y, wall.z, wall.w+(alongX?0:.045), h, wall.d+(alongX?.045:0));
  }
}

// Warm bronze reveals on the south and cool vertical lanterns on the north are visible at eye level.
for (const door of layout.doors) {
  const south = door.id === "entry", normal = south ? -1 : 1;
  const material = south ? "bronze" : "iron";
  const wall = layout.blocks.find(b => b.z === door.z && b.kind === "wall");
  box(house, material, door.x, (door.height+wall.h)/2, door.z,
    door.width, wall.h-door.height, wall.d);
  for (const side of [-1,1]) {
    const jamb = door.x+side*(door.width/2+.16);
    box(house, material, jamb, door.height/2, door.z, .32, door.height, wall.d+.18);
    box(house, south ? "copper" : "nacre", jamb, 1.72, door.z+normal*.31, .09, 2.8, .055);
  }
  box(house, south ? "copper" : "patina", door.x, door.height+.12, door.z,
    door.width+.64, .24, wall.d+.24);
}

// A faceted circular lens sits in a setting above the south opening. Its twin smaller
// rosettes on the cheeks remain visible when the player stands close to the doorway.
function pearlLens(x,y,z,radius) {
  const sides = 12;
  const rim = (i,r,depth) => {
    const a = i*2*Math.PI/sides;
    return [x+r*Math.cos(a), y+r*Math.sin(a), z-depth];
  };
  const glints = ["nacre","opal","rose","blueGlass"];
  for (let i = 0; i < sides; i++) {
    face(house, "bronze", [rim(i+1,radius,0),rim(i,radius,0),
      rim(i,radius*.80,.045),rim(i+1,radius*.80,.045)]);
    face(house, glints[i%4], [rim(i+1,radius*.80,.045),
      rim(i,radius*.80,.045),[x,y,z-radius*.24]]);
  }
}
pearlLens(entrance.x, entrance.height+.79, entrance.z-.33, .68);
for (const side of [-1,1]) {
  pearlLens(entrance.x+side*(entrance.width/2+.83), 1.76, entrance.z-.215, .37);
}

// Above the north jambs, paired fins carry glass opposite the round south portal.
for (const side of [-1,1]) {
  const x = exit.x+side*(exit.width/2+.66);
  box(roof, "iron", x, (spring+.9)/2, exit.z, .55, spring+.9, .58);
  for (const direction of [-1,1]) {
    box(roof, "blueGlass", x, 2.42, exit.z+direction*.31, .29, 3.50, .042);
    box(roof, "opal", x, spring+.80, exit.z+direction*.31, .38, .95, .055);
  }
  box(roof, "bronze", x, spring+1.37, exit.z, .66, .17, .68);
}

// The opaque side walls carry high clerestory panels and the ribs of a shallow five-facet vault.
const ribProfile = [[west.x,spring], [west.x+1.4,spring+1.32],
  [center.x-1.6,spring+2.02], [center.x+1.6,spring+2.02],
  [east.x-1.4,spring+1.32], [east.x,spring]];
const bayCount = 7, bayDepth = passageDepth/bayCount;
for (let bay = 0; bay <= bayCount; bay++) {
  const z = entrance.z+bay*bayDepth;
  for (let strip = 1; strip < ribProfile.length; strip++) {
    const [ax,ay] = ribProfile[strip-1], [bx,by] = ribProfile[strip];
    strut(roof, "bronze", [ax,ay,z], [bx,by,z], .14, .18);
    if (bay < bayCount) {
      const panel = strip === 3 ? "nacre" : strip%2 === 0 ? "archGlass" : "patina";
      face(roof, panel, [[ax,ay+.08,z],[ax,ay+.08,z+bayDepth],
        [bx,by+.08,z+bayDepth],[bx,by+.08,z]]);
    }
  }
  if (bay < bayCount) {
    for (const sideWall of [west,east]) {
      const x = sideWall.x, midZ = z+bayDepth/2;
      box(house, "stoneShade", x, spring-.96, midZ, sideWall.w+.10, 1.24, bayDepth-.35);
      box(house, bay%3 === 0 ? "archGlass" : "blueGlass", x, spring-.94, midZ,
        sideWall.w+.13, .95, bayDepth-.52);
      for (const offset of [-.82, .82]) {
        box(house, "iron", x, spring-.94, midZ+offset, sideWall.w+.15, 1.06, .066);
      }
    }
  }
}
for (const [x,y] of ribProfile) {
  box(roof, "bronze", x, y+.11, center.z, .10, .10, passageDepth+.19);
}
for (const door of layout.doors) {
  // Gable ends close the roof above the physical wall, leaving the opening below fully clear.
  for (let i = 1; i < ribProfile.length; i++) {
    const [ax,ay] = ribProfile[i-1], [bx,by] = ribProfile[i];
    const polygon = [[ax,spring,door.z], [bx,spring,door.z]];
    if (by > spring) polygon.push([bx,by,door.z]);
    if (ay > spring) polygon.push([ax,ay,door.z]);
    face(roof, i === 3 ? "archGlass" : "stoneBed", door.id === "entry" ? polygon.reverse() : polygon);
  }
}

const terrain = viaductLandscape(layout.halfSize);
const architecture = [deck,house,roof];
export const worldScene = {
  materials: Object.fromEntries(Object.entries(colors).map(([name,color]) => [name,{color}])),
  meshes: [...architecture,...terrain.meshes],
  instances: [...architecture.map(model => instance(model.id,0,0,0)),...terrain.instances],
  lighting: {direction:[-.37,.82,-.43], color:"#ffebcf", ambient:"#e3edf1"}
};
