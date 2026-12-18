// UX/UI 04 · Tokyo. The square, crosswalk and east shop share the existing
// aggregate atlas. All dimensions below are metres on the original paving.
import {face} from "../../depot/geometry.js";

const aggregate = (cell, metres, strength, roughness, specular) =>
  ({kind: "limestone", cell, metres, strength, roughness, specular});

const finishes = {
  // Cell 0 includes a low-frequency wash as well as mineral grains. On a
  // long, foreshortened street the wash must average out before the crosswalk.
  asphalt: aggregate(0, .32, .24, .96, .045),
  patch: aggregate(0, .42, .42, .88, .075),
  stripe: aggregate(0, .36, .24, .85, .08),
  stone: aggregate(1, 1.32, .76, .89, .09),
  curb: aggregate(1, .82, .69, .85, .11),
  alleyFloor: aggregate(0, .47, .40, .94, .06)
};

function rectangle(left, near, right, far) {
  return [[left, near], [right, near], [right, far], [left, far]];
}

const approach = rectangle(-5.55, -21.8, 5.25, 8.5);
const eastTurn = rectangle(5.25, -6.5, 18.4, 8.5);

// A utility crew's feathered hot-mix repair, chipped paint at the crosswalk
// and old cuts across the service lane. These are inlays
// into the original faces, retaining the bridge's authored shadow boundaries.
const wear = [];
function ribbon(material, finish, points) {
  for (let i = 1; i < points.length; i++) {
    const [ax, az, aWidth] = points[i-1], [bx, bz, bWidth] = points[i];
    const length = Math.hypot(bx-ax, bz-az);
    const nx = (az-bz)/length, nz = (bx-ax)/length;
    wear.push({material, finish, outline: [
      [ax-nx*aWidth, az-nz*aWidth], [bx-nx*bWidth, bz-nz*bWidth],
      [bx+nx*bWidth, bz+nz*bWidth], [ax+nx*aWidth, az+nz*aWidth]
    ]});
  }
}

ribbon("asphalt", "seal", [[-2.2,-15.2,.012],[-1.62,-14.91,.036],[-.94,-14.89,.027],
  [.13,-14.66,.041],[.69,-14.73,.019],[1.21,-14.49,.006]]);
// The worn corners belong to individual painted bars. Each bite begins
// beyond its own edge, tapers into the paint and leaves the centre intact.
function chippedEdge(bar, side, z, reach, length) {
  const x = -5 + bar*1.04 + (side < 0 ? 0 : .55);
  const outline = [[x+side*.025,z], [x-side*reach*.68,z+length*.13],
    [x-side*reach,z+length*.42], [x-side*reach*.45,z+length*.75],
    [x+side*.025,z+length]];
  if (side < 0) wear.push({material:"stripe",finish:"bare",outline});
  else wear.push({material:"stripe",finish:"bare",outline:outline.reverse()});
}
chippedEdge(0, 1,-7.44,.045,.23);
chippedEdge(2,-1,-8.37,.115,.33);
chippedEdge(3, 1,-6.23,.074,.29);
chippedEdge(5,-1,-7.19,.054,.19);
chippedEdge(6, 1,-8.31,.10,.22);
chippedEdge(6, 1,-8.01,.038,.13);
chippedEdge(8,-1,-6.04,.093,.20);
chippedEdge(9, 1,-7.69,.053,.17);
ribbon("asphalt", "seal", [[1.25,-1.42,.007],[1.48,-.56,.028],[1.41,.16,.022],
  [1.54,.44,.032],[1.56,.91,.009]]);
ribbon("alleyFloor", "joint", [[10.02,1.35,.019],[10.08,2.28,.011],[10.01,3.52,.025],
  [10.05,4.65,.017]]);
ribbon("alleyFloor", "joint", [[15.75,1.35,.014],[15.68,2.29,.021],[15.82,3.14,.026],
  [15.79,3.73,.012],[15.85,4.65,.020]]);
ribbon("asphalt", "seal", [[12.13,5.69,.012],[12.62,5.62,.022],[13.14,5.48,.024],
  [13.56,5.51,.009]]);

// A porous apron at the existing water line. These are the dry and damp
// binder colours in the actual stone. UX03 supplies the angle-dependent sheen.
const dampCourse = [
  [13.48,6.39,6.48], [13.71,6.22,6.60], [14.00,6.08,6.65],
  [14.25,5.88,6.70], [14.61,5.72,6.71], [14.93,5.76,6.71],
  [15.22,5.69,6.73], [15.55,5.95,6.72], [15.84,6.12,6.66],
  [16.10,6.31,6.59], [16.28,6.40,6.48]
];
for (let i = 1; i < dampCourse.length; i++) {
  const [ax, an, af] = dampCourse[i-1], [bx, bn, bf] = dampCourse[i];
  const edge = (x, near, far, t) => [x, near + (far-near)*t];
  for (const [low, high, finish] of [[0,.12,"drying"],[.12,.86,"damp"],[.86,1,"drying"]]) {
    wear.push({material: "asphalt", finish, outline: [
      edge(ax,an,af,low), edge(bx,bn,bf,low), edge(bx,bn,bf,high), edge(ax,an,af,high)
    ]});
  }
}

const infill = {
  bare:   {tint: 1.04, surface: finishes.patch},
  seal:   {tint: .88, surface: finishes.patch},
  joint:  {tint: .81, surface: finishes.patch},
  damp:   {tint: .80, surface: aggregate(0,.32,.20,.86,.08)},
  drying: {tint: .92, surface: aggregate(0,.32,.23,.92,.07)}
};

// Divide a horizontal polygon by a convex inlay. Keeping both halves on the
// same plane avoids floating layers and depth flicker at a grazing angle.
function partition(polygon, outline) {
  let inside = polygon;
  const offcuts = [];
  for (let i = 0; i < outline.length; i++) {
    const [ax, az] = outline[i], [bx, bz] = outline[(i+1)%outline.length];
    const distance = ([x,,z]) => (bx-ax)*(z-az) - (bz-az)*(x-ax);
    const distances = inside.map(distance);
    if (distances.every(value => value >= -1e-8)) continue;
    if (distances.every(value => value <= 1e-8)) return {inside: [], outside: [polygon]};
    const kept = [], cut = [];
    for (let j = 0; j < inside.length; j++) {
      const k = (j+1)%inside.length, a = inside[j], b = inside[k];
      const da = distances[j], db = distances[k];
      if (da >= 0) kept.push(a);
      if (da <= 0) cut.push(a);
      if (da*db < 0) {
        const t = da/(da-db);
        const point = [a[0]+(b[0]-a[0])*t, a[1], a[2]+(b[2]-a[2])*t];
        kept.push(point);
        cut.push(point);
      }
    }
    if (cut.length >= 3) offcuts.push(cut);
    inside = kept;
  }
  return {inside, outside: offcuts};
}

function multiplyColor(hex, ratio) {
  const scaled = hex.match(/[0-9a-f]{2}/gi).map(value =>
    Math.min(255, Math.round(parseInt(value, 16)*ratio)).toString(16).padStart(2, "0"));
  return "#" + scaled.join("");
}

function pavement(street, materials, inlays) {
  const result = {...street, vertices: [...street.vertices], faces: []};
  for (const original of street.faces) {
    const id = original.material, kind = id.replace(/^market-/, "").replace(/-\d+$/, "");
    const points = original.indices.map(index => street.vertices[index]);
    if (!finishes[kind] || points.some(point => point[1] > .06 || point[1] !== points[0][1])) {
      result.faces.push(original);
      continue;
    }
    const base = "east-" + id;
    let pending = [points];
    for (const zone of [approach, eastTurn]) {
      const beyond = [];
      for (const polygon of pending) {
        const {inside, outside} = partition(polygon, zone);
        beyond.push(...outside);
        if (!inside.length) continue;
        inlays[base] ??= {...materials[id], surface: finishes[kind]};
        let ground = [inside];
        for (const mark of wear) {
          if (mark.material !== kind) continue;
          const unmarked = [];
          for (const piece of ground) {
            const strip = partition(piece, mark.outline);
            unmarked.push(...strip.outside);
            if (!strip.inside.length) continue;
            const worn = base + "-" + mark.finish;
            const substrate = mark.finish === "bare" ? materials[id.replace("stripe", "asphalt")] : materials[id];
            const {tint, surface} = infill[mark.finish];
            inlays[worn] ??= {color: multiplyColor(substrate.color, tint), surface};
            face(result, worn, strip.inside);
          }
          ground = unmarked;
        }
        for (const piece of ground) face(result, base, piece);
      }
      pending = beyond;
    }
    for (const polygon of pending) {
      if (polygon === points) result.faces.push(original);
      else face(result, id, polygon);
    }
  }
  return result;
}

export function applyEastPaving(scene) {
  const inlayMaterials = {};
  const meshes = scene.meshes.map(mesh =>
    mesh.id === "tokyo-station-street" ? pavement(mesh, scene.materials, inlayMaterials) : mesh);
  // Inlays share the street plane. Keep the cut polygons intact and register
  // each finish's sun and shade tints together when constructing the palette.
  const finishes = new Map();
  for (const [id, material] of Object.entries(inlayMaterials)) {
    const finish = id.replace(/-\d+(?=-|$)/, "");
    if (!finishes.has(finish)) finishes.set(finish, {});
    finishes.get(finish)[id] = material;
  }
  return {...scene, meshes, materials: Object.assign({...scene.materials}, ...finishes.values())};
}
