import { face } from "../depot/geometry.js";
import { device, slab } from "./forms.js";
import { castMantle, crownPanel, flankPanel, heelPad, mouldedGrip } from "./cast-casing.js";

// Original UX/UI 06 exterior. The closed, sloping back and tapered prow read as
// one continuous body. A small inset on each cheek carries the Echo mark.
const prop = device("echo-prism", {
  skinPanel: "#6f5b73", skinFront: "#5f5868", metal: "#555d60", bevel: "#9da5a2",
  inset:"#252a2e", seam:"#687276", polymer:"#353b3c", tick: "#8ab3a4", worn: "#abaea3",
  glass: "#89b59f", glassLight: "#b3d6b4", glassShade: "#427e76",
  skinTrim: "#75868c", grainShade: "#36393b", grainLight: "#4a4d4b"
});
prop.frontSkinSurface = "skinFront";
prop.gripCenter = [0, -0.040, -0.023];
prop.wrapSkinSurface = "skinTrim";
const { mesh } = prop;

// The tall swept heel and single long narrowing prow distinguish Echo from
// Chime's transverse bands. A floating-looking silver lip outlines the enamel.
const body=[
  [-0.241,0.073,0.305,0.035],[-0.217,0.045,0.298,0.056],
  [-0.165,0.030,0.267,0.072],[-0.112,0.035,0.243,0.080],
  [-0.073,0.047,0.235,0.077],[-0.028,0.058,0.232,0.073],
  [0.062,0.067,0.226,0.070],[0.162,0.079,0.201,0.063],
  [0.286,0.095,0.177,0.054],[0.396,0.111,0.163,0.043],
  [0.433,0.119,0.155,0.036],[0.451,0.127,0.146,0.029]
];
castMantle(mesh,body,false);
heelPad(mesh,body[0],5);
crownPanel(mesh,body,[
  [-0.134,0.44,0.004],[-0.103,0.76,0.010],[-0.068,0.84,0.016],
  [-0.015,0.82,0.015],[0.044,0.72,0.011],[0.091,0.41,0.005]
],"polymer","bevel");
crownPanel(mesh,body,[
  [0.101,0.30,0.004],[0.122,0.52,0.009],[0.162,0.50,0.008],
  [0.251,0.38,0.006],[0.313,0.16,0.003]
],"inset","seam");
flankPanel(mesh,body,[
  [-0.221,0.35,0.63],[-0.204,0.18,0.83],[-0.165,0.13,0.81],
  [-0.134,0.17,0.68],[-0.113,0.28,0.47],[-0.104,0.37,0.43]
],"polymer","seam",0.010);
flankPanel(mesh,body,[
  [-0.092,0.31,0.43],[-0.070,0.18,0.57],[-0.025,0.17,0.66],
  [0.069,0.19,0.73],[0.162,0.22,0.77],[0.286,0.29,0.77],
  [0.368,0.41,0.69],[0.405,0.51,0.61]
],"skinPanel","skinTrim",0.009);
mouldedGrip(mesh,[
  [-0.132,-0.044,0.018,0.029],[-0.122,-0.043,0.032,0.038,"grainShade"],
  [-0.093,-0.040,0.036,0.040],[-0.040,-0.023,0.037,0.041],
  [0.002,-0.008,0.033,0.038],[0.040,0.006,0.042,0.042],
  [0.072,0.019,0.048,0.046,"grainLight"]
]);
// The small indicator sits in a dark inset at the high point of the cheek.
const axisY=0.174, axisZ=-0.087;
export const echoGemSocket={center:[0.088,axisY,axisZ],radius:0.021,axis:[1,0,0]};
for(const side of [-1,1]) {
  slab(mesh,[[-0.119,0.174],[-0.106,0.149],[-0.074,0.147],[-0.056,0.168],
    [-0.068,0.196],[-0.100,0.203]],0.007,"inset","bevel",side*0.081);
}
const rotorStart = mesh.vertices.length;
function crossSection(x, radius) {
  return Array.from({ length: 3 }, (_, index) => {
    const angle = index * Math.PI * 2 / 3 + 0.31;
    return [x, axisY + radius * Math.cos(angle), axisZ + radius * Math.sin(angle)];
  });
}

const ends = [crossSection(-0.088, 0.017), crossSection(-0.085, 0.021),
  crossSection(0.085, 0.021), crossSection(0.088, 0.017)];
const facets = ["glass", "glassLight", "glassShade"];
for (let ring = 0; ring < ends.length - 1; ring++) {
  for (let corner = 0; corner < 3; corner++) {
    const next = (corner + 1) % 3;
    face(mesh, facets[(corner + ring) % 3],
      [ends[ring][corner], ends[ring][next], ends[ring + 1][next], ends[ring + 1][corner]]);
  }
}
face(mesh, "glassShade", [...ends[0]].reverse());
face(mesh, "glassLight", ends.at(-1));
const rotorEnd = mesh.vertices.length;

// Use the same phase for the held and observer artwork. Painted panel vertices
// are appended after the base mesh, so the sealed body stays stationary.
export function poseEchoPrism(art, radians, marked = false) {
  const phase = marked ? radians + Math.PI / 3 : radians;
  const cosine = Math.cos(phase);
  const sine = Math.sin(phase);
  const vertices = art.mesh.vertices.slice();
  for (let index = rotorStart; index < rotorEnd; index++) {
    const [x, y, z] = vertices[index];
    vertices[index] = [x, axisY + (y - axisY) * cosine - (z - axisZ) * sine,
      axisZ + (y - axisY) * sine + (z - axisZ) * cosine];
  }
  const materials = marked ? { ...art.materials, glassLight: { color: "#fff3cb" },
    glassShade: { color: "#ff889c" }, tick: { color: "#fff8e7" } } : art.materials;
  return { ...art, mesh: { ...art.mesh, vertices }, materials };
}

export default prop;
