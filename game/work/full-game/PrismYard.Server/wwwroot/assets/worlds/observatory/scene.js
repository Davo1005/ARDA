import {receiverBaffle} from "./baffle.js";
import {withAperture} from "./aperture.js";
import {withSunletter} from "./sunletter.js";
import {mirrorSignal} from "./mirror-signal.js";
import plan from "../../maps/observatory.json" with {type:"json"};
import {buildPlateCabinet, cabinetMaterials} from "./plate-cabinet.js";
import {buildPhotographicPlates, photographicPlateMaterials} from "./photographic-plates.js";
import {withLandmark} from "./scenic-detail.js";
import {box, face, instance, mesh, strut} from "../../depot/geometry.js";

// Coordinates are metres (X, Y up, Z). The world loader pairs this module with ./skyline.webp.
// The dome and service house share the map with the photographic cabinet.
// Paths at X=0, -12 and +12 connect the north and south ends.
const palette = {
  snow: "#eaf3fc", snowBlue: "#cfdeeb", snowBright: "#f6f8fa", driftShade: "#b8ccd9",
  ploughed: "#a0b1bb", crushedIce: "#bbcbd3", ruts: "#91a2b0",
  granite: "#515f70", graniteLight: "#788695", paleRock: "#99a4af",
  masonry: "#a5b0b8", masonryDark: "#677784", zinc: "#bac8d1", zincBright: "#e1e8ea",
  zincShade: "#95a6b2", domePanel: "#c6cfd2", domeEdge: "#aebbc5",
  shutter: "#6b8292", gasket: "#273845", frame: "#415567",
  siding: "#567182", sidingLight: "#7992a1", glass: "#426278", reflection: "#a7cbd6",
  warmWindow: "#eac78e", ochre: "#cb823b", door: "#395567", scope: "#d6dee3", lens: "#567d91"
};
const materials = Object.fromEntries(Object.entries(palette).map(([name, color]) => [name, {color}]));
const meshes = [];
const instances = [];

function put(model, x, y, z, yaw = 0) {
  if (!meshes.includes(model)) meshes.push(model);
  instances.push(instance(model.id, x, y, z, yaw));
}

function floorPatch(model, material, x, z, width, depth, elevation) {
  face(model, material, [
    [x, elevation, z], [x, elevation, z + depth],
    [x + width, elevation, z + depth], [x + width, elevation, z]
  ]);
}

function snowfield() {
  const model = mesh("snow-covered-summit");
  floorPatch(model, "snow", -28, -28, 56, 56, -.07);
  // The ploughed carriageway and two packed-snow side walks stay on the walk plane.
  floorPatch(model, "ploughed", -1.55, -14.9, 3.1, 29.8, -.028);
  for (const z of [-10.8, 9]) floorPatch(model, "crushedIce", -13, z, 26, 1.8, -.024);
  for (const x of [-12, 12]) floorPatch(model, "snowBlue", x - .85, -11, 1.7, 22, -.025);
  for (const x of [-.83, .83]) floorPatch(model, "ruts", x - .09, -14.8, .18, 29.6, -.018);
  // Cleared maintenance pads and the directional shade cast across the snow.
  for (const end of [-1, 1]) {
    floorPatch(model, "crushedIce", 1.54, end < 0 ? -5.2 : 3.47, 7.7, 1.8, -.026);
    floorPatch(model, "snowBlue", -8.8, end < 0 ? -6.15 : 2.46, 5.2, 1.75, -.026);
  }
  for (const [x, z, w, d, offset] of [[2, -3.5, 7, 7, 1.54], [-8.5, -4.5, 4.5, 7, 1.0]]) {
    face(model, "driftShade", [[x, -.020, z], [x + offset, -.020, z + d + .95],
      [x + w + offset, -.020, z + d + .95], [x + w, -.020, z]]);
  }
  for (let row = 0; row < 36; row++) {
    const z = -14.6 + row * .81;
    const x = Math.sin(row * 1.2) * .14;
    for (const track of [-.83, .83]) {
      face(model, "crushedIce", [[track + x - .10, -.011, z], [track + x - .08, -.011, z + .10],
        [track + x + .10, -.011, z + .02], [track + x + .08, -.011, z - .06]]);
    }
  }
  // Low wind streaks on the apron break up the snow without introducing invisible obstructions.
  for (let i = 0; i < 110; i++) {
    const x = -15 + ((i * 179) % 303) / 10;
    const z = -15 + ((i * 137) % 301) / 10;
    if (Math.abs(x) < 1.8 || Math.abs(z - 10) < 1.2 || Math.abs(z + 10) < 1.2) continue;
    const length = .4 + (i % 9) * .17;
    face(model, i % 3 ? "snowBright" : "snowBlue",
      [[x, -.04, z], [x + length * .37, -.039, z + .17], [x + length, -.04, z + .32]]);
  }
  return model;
}

function alpineRim() {
  const model = mesh("alpine-schist-and-snow");
  // Low terrain at the plateau's edge meets the photographic peaks in the distance.
  const count = 40;
  const profiles = [[16.8, -.14], [21, .26], [27, .9], [39, .1], [53, -2.4]];
  const rings = profiles.map(([radius, height], band) =>
    Array.from({length: count}, (_, i) => {
      const a = i * 2 * Math.PI / count;
      const edge = radius / Math.max(Math.abs(Math.cos(a)), Math.abs(Math.sin(a)));
      const rough = Math.sin(i * 2.23 + band) + .58 * Math.cos(i * 1.32 - band);
      const rise = band === 0 ? 0 : (band === 2 ? 1.65 : .72) * rough;
      return [Math.cos(a) * edge, height + rise, Math.sin(a) * edge];
    }));
  for (let j = 1; j < rings.length; j++) {
    for (let i = 0; i < count; i++) {
      const next = (i + 1) % count;
      const a = rings[j - 1][i], b = rings[j - 1][next], c = rings[j][next], d = rings[j][i];
      face(model, (i + j) % 5 === 0 ? "graniteLight" : "snowBlue", [a, b, c]);
      face(model, d[1] - b[1] > 1.7 ? "granite" : (i % 3 ? "snow" : "driftShade"), [a, c, d]);
    }
  }
  return model;
}

// A horizontal ring of panels. The changing radii allow a tapered drum or dome band.
function panelBand(model, radius0, y0, radius1, y1, segments, materialAt, omit = () => false) {
  const point = (index, radius, y) => [Math.sin(index * 2 * Math.PI / segments) * radius,
    y, Math.cos(index * 2 * Math.PI / segments) * radius];
  for (let i = 0; i < segments; i++) {
    if (omit(i)) continue;
    const a = point(i, radius0, y0), b = point(i + 1, radius0, y0);
    if (radius1 < .001) face(model, materialAt(i), [a, b, [0, y1, 0]]);
    else face(model, materialAt(i), [a, b, point(i + 1, radius1, y1), point(i, radius1, y1)]);
  }
}

function telescopeDome() {
  const model = mesh("segmented-observatory-dome");
  const radius = 3.35, base = 2.67, segments = 40, belts = 10;
  for (const [r, y, upper, next, material] of [
    [3.25, 2.32, 3.25, 2.49, "zincShade"], [3.36, 2.49, 3.36, 2.57, "gasket"],
    [3.35, 2.57, 3.35, base, "zincBright"]
  ]) panelBand(model, r, y, upper, next, segments, () => material);
  // A dark, recessed aperture and two raised shutter tracks distinguish a telescope
  // enclosure from a hemispherical roof. It extends over the crown to either side.
  const aperture = i => i === 38 || i === 39 || i === 0 || i === 1 ||
    i === 18 || i === 19 || i === 20 || i === 21;
  for (let j = 0; j < belts; j++) {
    const b0 = j * Math.PI / (2 * belts), b1 = (j + 1) * Math.PI / (2 * belts);
    const radius0 = radius * Math.cos(b0), radius1 = radius * Math.cos(b1);
    const lower = base + radius * Math.sin(b0), upper = base + radius * Math.sin(b1);
    panelBand(model, radius0, lower, radius1, upper, segments,
      i => i % 7 === 0 ? "domeEdge" : i % 4 === 1 ? "domePanel" : "zinc", aperture);
    panelBand(model, radius0 * .96, lower - .04, radius1 * .96, upper - .04, segments,
      () => "gasket", i => !aperture(i));
    for (const i of [2, 18, 22, 38]) {
      const a = i * 2 * Math.PI / segments;
      const p = (r, y) => [r * Math.sin(a), y, r * Math.cos(a)];
      strut(model, "shutter", p(radius0, lower), p(radius1, upper), .085);
    }
    if (j && j % 2 === 0) panelBand(model, radius0 + .012, lower, radius0 + .008, lower + .024,
      segments, () => "domeEdge", aperture);
  }
  // The concentric rings sit perpendicular to the optical axis, facing the shutter slit.
  const tilt = .54, slices = 18;
  const rim = (radius, along, i) => {
    const a = i * 2 * Math.PI / slices;
    return [radius * Math.cos(a),
      3.85 + along * Math.sin(tilt) + radius * Math.sin(a) * Math.cos(tilt),
      2.0 + along * Math.cos(tilt) - radius * Math.sin(a) * Math.sin(tilt)];
  };
  for (const [from, to, a, b, material] of [
    [0, 1.40, .30, .33, "scope"], [1.36, 1.55, .39, .39, "frame"],
    [1.55, 1.55, .39, .28, "gasket"], [1.55, 1.49, .28, .27, "shutter"]
  ]) {
    for (let i = 0; i < slices; i++) face(model, material,
      [rim(a, from, i), rim(a, from, i + 1), rim(b, to, i + 1), rim(b, to, i)]);
  }
  face(model, "lens", Array.from({length: slices}, (_, i) => rim(.27, 1.49, i)));
  return model;
}

function observatoryBase() {
  const model = mesh("telescope-control-floor");
  box(model, "masonryDark", 0, .20, 0, 7, .40, 7);
  box(model, "masonry", 0, 1.34, 0, 6.86, 1.93, 6.86);
  box(model, "zincShade", 0, 2.29, 0, 6.98, .10, 6.98);
  box(model, "snowBright", 0, 2.37, 0, 7, .095, 7);
  for (const side of [-1, 1]) {
    const front = side * 3.44;
    for (const height of [.44, .85, 1.18, 2.12]) {
      box(model, "zincShade", 0, height, front, 6.84, .014, .018);
      box(model, "zincShade", front, height, 0, .018, .014, 6.84);
    }
    for (const x of [-2.60, -1.63, -.66, .31]) {
      box(model, "frame", x, 1.52, front, .90, .73, .06);
      box(model, "glass", x, 1.54, front + side * .035, .77, .57, .035);
      box(model, "reflection", x, 1.75, front + side * .060, .72, .045, .012);
    }
    box(model, "frame", 2.06, 1.06, front, 1.25, 1.82, .07);
    box(model, "door", 2.06, 1.06, front + side * .04, 1.07, 1.68, .035);
    box(model, "warmWindow", 2.06, 1.58, front + side * .065, .65, .35, .016);
    box(model, "zincShade", 2.06, .42, front + side * .066, .90, .32, .016);
    box(model, "ochre", 2.44, .99, front + side * .083, .045, .27, .04);
    box(model, "frame", 2.06, 2.02, front + side * .04, 1.40, .075, .12);
    for (const z of [-2.18, -.74, .7, 2.14]) {
      box(model, "masonryDark", side * 3.44, 1.55, z, .052, .76, 1.16);
      box(model, "glass", side * 3.47, 1.55, z, .018, .60, 1.00);
      box(model, "reflection", side * 3.485, 1.73, z, .012, .04, 1.00);
      box(model, "frame", side * 3.49, 1.55, z, .012, .60, .032);
    }
    box(model, "frame", side * 3.45, .76, 0, .05, .045, 6.83);
    for (const z of [-2.95, 2.95]) box(model, "shutter", side * 3.46, 1.29, z, .06, 1.9, .07);
  }
  return model;
}

function serviceBuilding() {
  const model = mesh("alpine-instrument-service-house");
  box(model, "masonryDark", 0, .14, 0, 4.5, .28, 7);
  box(model, "siding", 0, 1.25, 0, 4.38, 2.08, 6.86);
  for (const z of [-3.43, 3.43]) face(model, "sidingLight", z < 0
    ? [[-2.19, 2.27, z], [0, 3.28, z], [2.19, 2.27, z]]
    : [[2.19, 2.27, z], [0, 3.28, z], [-2.19, 2.27, z]]);
  face(model, "snowBlue", [[-2.25, 2.28, -3.50], [-2.25, 2.28, 3.50], [0, 3.36, 3.50], [0, 3.36, -3.50]]);
  face(model, "snowBright", [[0, 3.36, -3.50], [0, 3.36, 3.50], [2.25, 2.28, 3.50], [2.25, 2.28, -3.50]]);
  for (const side of [-1, 1]) {
    for (let z = -2.85; z <= 2.86; z += .41) box(model, "sidingLight", side * 2.20, 1.24, z, .04, 1.90, .045);
    for (const z of [-1.9, -.78, 1.83]) {
      box(model, "frame", side * 2.22, 1.50, z, .046, .73, .88);
      box(model, "warmWindow", side * 2.25, 1.50, z, .025, .58, .71);
    }
    box(model, "frame", 0, 1.07, side * 3.45, 1.2, 1.9, .06);
    box(model, "ochre", 0, 1.04, side * 3.48, 1.0, 1.76, .04);
    box(model, "glass", 0, 1.51, side * 3.50, .64, .40, .015);
    for (const x of [-1.90, -1.55, -1.2, .98, 1.33, 1.68, 2.02]) {
      box(model, "sidingLight", x, 1.28, side * 3.44, .035, 1.92, .02);
    }
    box(model, "frame", 0, 1.99, side * 3.47, 1.42, .09, .08);
    box(model, "frame", .38, .98, side * 3.50, .05, .23, .025);
  }
  box(model, "zincShade", -.74, 3.36, -1.89, .32, 1.22, .36);
  box(model, "frame", -.74, 4.00, -1.89, .45, .11, .48);
  return model;
}

function boundary() {
  const model = mesh("windward-safety-rail");
  for (let i = 0; i < 10; i++) {
    const x = -13.5 + 3 * i;
    box(model, "zincShade", x, .53, 0, .09, 1.04, .09);
    box(model, "ochre", x, .91, 0, .12, .20, .12);
  }
  for (const y of [.36, .77]) box(model, "frame", 0, y, 0, 30, .046, .046);
  return model;
}

put(snowfield(), 0, 0, 0);
put(alpineRim(), 0, 0, 0);
const controlFloor = observatoryBase(), instrument = telescopeDome();
put(controlFloor, 5.5, 0, 0);
put(instrument, 5.5, 0, 0);
put(serviceBuilding(), -6.25, 0, -1);
// Smaller telescope stations beyond the rail establish depth in both spawning views.
// Their insulated piers extend below the wind-cut terrain, even on its downslope.
const pier = mesh("remote-instrument-pier");
box(pier, "graniteLight", 0, -1.29, 0, 7.06, 2.58, 7.06);
meshes.push(pier);
for (const [x, z, scale, yaw] of [[-3.3, 23, .68, -.64], [2.5, -26, .83, 2.33]]) {
  for (const model of [pier, controlFloor, instrument]) {
    instances.push(instance(model.id, x, .72, z, yaw, [scale, scale, scale]));
  }
}
const rail = boundary();
for (const sign of [-1, 1]) {
  put(rail, 0, 0, sign * 15.04);
  put(rail, sign * 15.04, 0, 0, Math.PI / 2);
}

const originalScene = {
  materials, meshes, instances,
  lighting: {direction: [-.55, .76, -.35], color: "#e4edff", ambient: "#c5dbed"}
};

const summit=withSunletter(withAperture(withLandmark(originalScene)));
const cabinet=buildPlateCabinet(plan.blocks.find(b=>b.id==="plate-cabinet"));
const hood=receiverBaffle();
const fixedScene={...summit,
  viewFaces:mirrorSignal,
  materials:{...summit.materials,...cabinetMaterials,...photographicPlateMaterials},
  meshes:[...summit.meshes,cabinet,hood],
  instances:[...summit.instances,instance(cabinet.id,0,0,0),instance(hood.id,.5,0,7)],
  explorePlace:{name:"Photographic Plate Cabinet",x:-7.27,z:3.9,yaw:0,
    arrivalClue:"Compare the two exposures. A single point of light shifts against the fixed stars."}
};
const exposures=[1,2].map(exposure=>{
  const plates=buildPhotographicPlates(exposure);
  return {...fixedScene,plateComparisonScene,meshes:[...fixedScene.meshes,plates],
    instances:[...fixedScene.instances,instance(plates.id,0,0,0)]};
});

export function plateComparisonScene(exposure) {
  if(exposure!==1 && exposure!==2) throw new RangeError("Choose photographic exposure 1 or 2.");
  return exposures[exposure-1];
}
export const worldScene=plateComparisonScene(1);
