import { face } from "../../depot/geometry.js";
import { device } from "../forms.js";
import { mouldedGrip } from "../cast-casing.js";

// UX/UI 06. A square enamel seal sits on a faceted foot. All four sides
// carry a print so either the wearer or an approaching player can read it.
const art = device("mosaic-halo", {
  metal: "#827b70", bevel: "#ada597", inset: "#34312e", seam: "#56534e",
  polymer: "#333435", grainShade: "#27282a", grainLight: "#464849",
  skinPanel: "#468780", skinFront: "#468780", skinTrim: "#80968c", worn: "#beb4a1",
  tileGlass: "#bc873f", tileLip: "#7e5b37"
});
art.frontSkinSurface = "skinFront";
art.wrapSkinSurface = "skinTrim";
art.gripCenter = [0, -0.059, -0.017];
const mesh = art.mesh;
const centerZ = 0.052;
// Nested octagons partition a single plane into its rim and inset. A single
// paint face per window also survives the studio renderer's depth sorting.
function enamelWindow(bounds, layers, project, material) {
  function outline([x0,y0,x1,y1], cut) {
    return [[x0+cut,y0],[x1-cut,y0],[x1,y0+cut],[x1,y1-cut],
      [x1-cut,y1],[x0+cut,y1],[x0,y1-cut],[x0,y0+cut]].map(([x,y])=>project(x,y));
  }
  let outer = outline(bounds,0);
  for (const [inset,cut,band] of layers) {
    const [x0,y0,x1,y1] = bounds;
    const inner = outline([x0+inset,y0+inset,x1-inset,y1-inset],cut);
    for (let i=0; i<8; i++) {
      const j=(i+1)%8;
      const corner=outer[i].every((value,k)=>value===outer[j][k]);
      face(mesh,band,corner ? [outer[i],inner[j],inner[i]] : [outer[i],outer[j],inner[j],inner[i]]);
    }
    outer=inner;
  }
  face(mesh,material,outer);
}

// Horizontal rings give the head its broad crown, narrow flat lip and
// abruptly tapered foot. The forward direction of the prop is +Z.
function octagon(y, halfX, halfZ, cut) {
  return [
    [-halfX + cut, -halfZ], [halfX - cut, -halfZ],
    [halfX, -halfZ + cut], [halfX, halfZ - cut],
    [halfX - cut, halfZ], [-halfX + cut, halfZ],
    [-halfX, halfZ - cut], [-halfX, -halfZ + cut]
  ].map(([x,z]) => [x, y, z + centerZ]);
}
const rings = [
  [0.036, 0.053, 0.064, 0.016, "polymer"],
  [0.046, 0.065, 0.078, 0.022, "inset"],
  [0.084, 0.123, 0.133, 0.032, "metal"],
  [0.101, 0.142, 0.153, 0.025, "bevel"],
  [0.109, 0.144, 0.155, 0.020, "inset"],
  [0.196, 0.144, 0.155, 0.020, "metal"],
  [0.209, 0.138, 0.150, 0.022, "bevel"],
  [0.223, 0.116, 0.127, 0.014, "metal"]
];
// A low observer sees the chamfer of the stamp but not its horizontal glass.
// Two short ends of the tile light continue into the lip on each visible side.
function tileEdge(lowerA, upperA, upperB, lowerB) {
  const along=(a,b,t)=>a.map((n,i)=>n+t*(b[i]-n));
  const at=(u,v)=>along(along(lowerA,lowerB,u),along(upperA,upperB,u),v);
  const cuts=[0,0.32,0.45,0.49,0.62,1];
  const levels=[0,0.13,0.92,1];
  for(let i=1;i<cuts.length;i++) {
    for(let j=1;j<levels.length;j++) {
      const glass=j===2 && (i===2 || i===4);
      face(mesh,glass ? "tileGlass" : "bevel",[at(cuts[i-1],levels[j-1]),
        at(cuts[i-1],levels[j]),at(cuts[i],levels[j]),at(cuts[i],levels[j-1])]);
    }
  }
}
let previous;
for (const [y, x, z, cut, material] of rings) {
  const rim = octagon(y, x, z, cut);
  if (previous) {
    for (let i = 0; i < rim.length; i++) {
      const j = (i + 1) % rim.length;
      if (y === 0.196 && i % 2 === 0) continue; // Four enamel windows below.
      if (y === 0.209 && i % 2 === 0) tileEdge(previous[i],rim[i],rim[j],previous[j]);
      else face(mesh, material, [previous[i], rim[i], rim[j], previous[j]]);
    }
  } else {
    face(mesh, material, rim);
  }
  previous = rim;
}
// Each coat sits inside its dark gasket. The corners expose the bare casting.
for (let side = 0; side < 4; side++) {
  const end = side % 2 === 0;
  const span = end ? 0.124 : 0.135;
  const direction = side < 2 ? 1 : -1;
  const plane = direction * (end ? 0.155 : 0.144);
  enamelWindow([-span,0.109,span,0.196], [[0.003,0.005,"metal"],[0.006,0.004,"inset"]],
    (u,y) => end ? [direction*u,y,centerZ+plane] : [plane,y,centerZ-direction*u],
    end ? "skinFront" : "skinPanel");
}

export const mosaicTileSockets = [];
const crown = octagon(0.223,0.100,0.108,0);
for (let i=0;i<8;i++) {
  const j=(i+1)%8;
  const corner=crown[i].every((value,k)=>value===crown[j][k]);
  const rim=corner ? [previous[i],previous[j],crown[i]] : [previous[i],previous[j],crown[j],crown[i]];
  face(mesh,"metal",rim.reverse());
}
for (const z of [-0.054, 0.054]) {
  for (const x of [-0.050, 0.050]) {
    const middle = centerZ + z;
    enamelWindow([-0.050,-0.054,0.050,0.054], [[0.003,0.004,"inset"],[0.006,0.004,"tileLip"]],
      (u,v)=>[x+u,0.223,middle-v],"tileGlass");
    mosaicTileSockets.push([x,0.223,middle]);
  }
}
mouldedGrip(mesh, [
  [-0.122,-0.025,0.034,0.033], [-0.114,-0.025,0.039,0.038,"bevel"],
  [-0.101,-0.024,0.039,0.037,"grainShade"], [-0.059,-0.017,0.036,0.035],
  [-0.005,-0.010,0.037,0.036], [0.032,0.001,0.041,0.040],
  [0.047,0.007,0.043,0.042,"grainLight"]
]);

// Feed this the presence of this holder's live mosaic-halo deviceEffect.
const litTiles = new WeakMap();
export function poseMosaicHalo(prop, active) {
  if (!active) return prop;
  if (!litTiles.has(prop)) {
    litTiles.set(prop, {...prop, materials: {...prop.materials, tileGlass: {color: "#ffe5a0"}}});
  }
  return litTiles.get(prop);
}
export default art;
