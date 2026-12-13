import { face } from "../depot/geometry.js";
import { device, slab } from "./forms.js";
import { castMantle, crownPanel, flankPanel, heelPad, mouldedGrip } from "./cast-casing.js";

// UX/UI 06. A low, two-level crown with a clipped front corner stands above
// one swept graphite grip. Two stepped cheeks overlap a dark central seam.
const art = device("compact-emitter", {
  metal:"#667575", bevel:"#9caaa5", seam:"#526465", inset:"#222b2c",
  polymer:"#363c39", grainShade:"#292e2b", grainLight:"#53594e",
  skinPanel:"#536c73", skinTrim:"#819392", skinFront:"#52696f",
  light:"#a6dbed", worn:"#a1a79b"
});
art.wrapSkinSurface = "skinTrim";
art.frontSkinSurface = "skinFront";
const mesh = art.mesh;
const body=[
  [-0.144,0.100,0.160,0.047],[-0.132,0.084,0.187,0.056],
  [-0.107,0.084,0.192,0.059],[-0.034,0.075,0.194,0.063],
  [-0.014,0.072,0.198,0.065],[0.003,0.057,0.205,0.069],
  [0.028,0.050,0.207,0.070],[0.125,0.052,0.207,0.070],
  [0.150,0.058,0.205,0.068],[0.185,0.066,0.178,0.064],
  [0.206,0.096,0.164,0.054]
];
castMantle(mesh,body,false);
heelPad(mesh,body[0],3);
crownPanel(mesh,body,[
  [-0.136,0.53,0.003],[-0.122,0.84,0.013],[-0.091,0.85,0.014],
  [-0.043,0.84,0.014],[-0.025,0.50,0.006]
],"polymer","seam");
crownPanel(mesh,body,[
  [-0.013,0.52,0.004],[0.002,0.83,0.009],[0.028,0.84,0.010],
  [0.127,0.84,0.010],[0.151,0.66,0.010],[0.171,0.38,0.005]
],"metal","bevel");

// A low arch links the rear heel to the cheek. Both feet and the sloping
// intrados are closed surfaces; daylight passes through the side opening.
const bridge=[
  [-0.124,0.181,0.196,0.041],[-0.106,0.179,0.220,0.046],
  [-0.077,0.212,0.254,0.045],[-0.062,0.231,0.261,0.043],
  [-0.044,0.235,0.262,0.043],[0.013,0.236,0.261,0.042],
  [0.034,0.231,0.254,0.042],[0.067,0.202,0.219,0.038],
  [0.074,0.203,0.211,0.034]
];
const bridgeRows=bridge.map(([z,low,high,w])=>[
  [-w+0.004,low,z],[w-0.004,low,z],[w,low+0.004,z],[w,high-0.006,z],
  [w-0.006,high,z],[-w+0.006,high,z],[-w,high-0.006,z],[-w,low+0.004,z]
]);
face(mesh,"seam",[...bridgeRows[0]].reverse());
const bridgeSurfaces=["inset","seam","metal","bevel","metal","bevel","metal","seam"];
for(let s=1;s<bridgeRows.length;s++) {
  for(const [j,surface] of bridgeSurfaces.entries()) {
    const k=(j+1)%bridgeSurfaces.length, back=bridgeRows[s-1], front=bridgeRows[s];
    face(mesh,surface,[back[j],back[k],front[k],front[j]]);
  }
}
face(mesh,"metal",bridgeRows.at(-1));
// The rear graphite cheek and the thick front enamel island have dissimilar
// slopes. The space between them stays visible as a low, angular step.
flankPanel(mesh,body,[
  [-0.135,0.27,0.67],[-0.121,0.16,0.82],[-0.095,0.17,0.85],
  [-0.049,0.18,0.83],[-0.023,0.32,0.70],[-0.009,0.48,0.65]
],"polymer","seam",0.009);
flankPanel(mesh,body,[
  [-0.013,0.19,0.28],[0.005,0.10,0.49],[0.026,0.13,0.80],
  [0.046,0.15,0.84],[0.129,0.16,0.82],[0.152,0.25,0.79],
  [0.181,0.40,0.63],[0.189,0.49,0.57]
],"skinPanel","skinTrim",0.009);

mouldedGrip(mesh,[
  [-0.149,-0.097,0.025,0.035],[-0.141,-0.095,0.037,0.043,"grainShade"],
  [-0.127,-0.092,0.042,0.047,"grainLight"],[-0.110,-0.087,0.043,0.048],
  [-0.070,-0.072,0.040,0.047],[-0.035,-0.055,0.035,0.044],
  [0.002,-0.038,0.033,0.040],[0.030,-0.030,0.040,0.042],
  [0.056,-0.032,0.054,0.048],[0.082,-0.039,0.064,0.050,"grainShade"]
]);

// A dark short chin bridges the top of the hand, leaving a deep notch below
// the forward end. Its outside edge follows the curve of the cast body.
mouldedGrip(mesh,[
  [0.032,0.032,0.037,0.036],[0.043,0.042,0.066,0.047],
  [0.065,0.046,0.087,0.055,"grainShade"],[0.082,0.048,0.097,0.054]
]);

// Flush molded thumb fields have a warm, low-gloss face with a dark perimeter.
for (const side of [-1,1]) {
  slab(mesh,[[-0.111,-0.115],[-0.091,-0.125],[-0.066,-0.101],[-0.043,-0.053],
    [-0.054,-0.044],[-0.083,-0.065]],0.0028,"grainLight","polymer",side*0.045);
  for(const z of [-0.102,-0.083,-0.064]) {
    slab(mesh,[[z,0.138],[z+0.009,0.137],[z+0.021,0.162],
      [z+0.012,0.164]],0.004,"grainLight","grainShade",side*0.067);
  }
  for(const [z,len] of [[0.029,0.011],[0.054,0.014],[0.079,0.033]]) {
    slab(mesh,[[z,0.155],[z+0.003,0.152],[z+len,0.152],[z+len+0.003,0.161],
      [z+len,0.164],[z,0.164]],0.003,"light","seam",side*0.071);
  }
}
export default art;
