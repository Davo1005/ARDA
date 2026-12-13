import { device, slab } from "./forms.js";
import { castMantle, crownPanel, flankPanel, heelPad, mouldedGrip } from "./cast-casing.js";

// UX/UI 06. The long exterior is a single swept casting: the crown rises above
// the hand and flows into a gently descending, closed end.
const art = device("long-emitter", {
  metal: "#777971", bevel: "#a3a197", seam: "#60645e", inset: "#232927",
  polymer: "#373a37", grainShade: "#292e2a", grainLight: "#51544b",
  skinPanel: "#746957", skinTrim: "#96836a", skinFront: "#605e51",
  light: "#efb468", worn: "#a7a394"
});
art.wrapSkinSurface = "skinTrim";
art.frontSkinSurface = "skinFront";
// Centres of the two moulded sections in the unposed mesh, before the handR attachment.
art.handAnchors = { handR: [0, -0.024, -0.028], handL: [0, 0.018, 0.159] };
art.gripCenter = art.handAnchors.handR;
// Corresponding contact marks in the original long-held.webp, measured from its top left.
art.heldHandAnchorsPx = { handR: [423, 445], handL: [199, 185] };
const mesh = art.mesh;

const mantle = [
  [-0.358,0.035,0.162,0.054],[-0.337,0.015,0.174,0.068],
  [-0.304,0.019,0.182,0.069],[-0.252,0.042,0.185,0.060],
  [-0.196,0.076,0.181,0.048],[-0.136,0.079,0.194,0.052],
  [-0.076,0.061,0.209,0.062],[0.016,0.055,0.218,0.067],
  [0.137,0.061,0.218,0.066],[0.231,0.074,0.208,0.061],
  [0.319,0.086,0.195,0.054],[0.424,0.099,0.183,0.047],
  [0.497,0.100,0.176,0.046],[0.542,0.104,0.166,0.043],
  [0.562,0.114,0.152,0.034]
];
castMantle(mesh,mantle,false);
heelPad(mesh,mantle[0],8);

// The raised rear cushion stops at a silver return. Beyond it the crown steps
// down onto a separate dark bed, then picks up a pair of cast forward cheeks.
crownPanel(mesh,mantle,[
  [-0.352,0.67,0.006],[-0.336,0.86,0.013],[-0.304,0.91,0.016],
  [-0.25,0.86,0.015],[-0.187,0.72,0.012],[-0.154,0.54,0.005]
],"polymer","bevel");
crownPanel(mesh,mantle,[
  [-0.146,0.53,0.005],[-0.126,0.84,0.012],[-0.105,0.89,0.013],[-0.085,0.71,0.006]
],"metal","bevel");
crownPanel(mesh,mantle,[
  [-0.076,0.75,0.006],[-0.053,0.86,0.015],[0.023,0.88,0.019],
  [0.098,0.84,0.016],[0.149,0.68,0.011],[0.164,0.35,0.005]
],"inset","seam");
crownPanel(mesh,mantle,[
  [0.179,0.48,0.007],[0.192,0.86,0.014],[0.239,0.89,0.016],
  [0.290,0.84,0.012],[0.308,0.51,0.007]
],"metal","bevel");
crownPanel(mesh,mantle,[
  [0.319,0.48,0.006],[0.34,0.70,0.011],[0.421,0.72,0.011],
  [0.481,0.65,0.009],[0.503,0.31,0.004]
],"polymer","seam");

flankPanel(mesh,mantle,[
  [-0.355,0.28,0.72],[-0.34,0.12,0.86],[-0.300,0.13,0.89],
  [-0.244,0.19,0.87],[-0.182,0.33,0.77],[-0.160,0.50,0.68]
],"polymer","seam",0.010);
flankPanel(mesh,mantle,[
  [-0.148,0.34,0.67],[-0.133,0.23,0.81],[-0.092,0.15,0.84],
  [-0.034,0.16,0.77],[0.022,0.24,0.68],[0.103,0.25,0.64],
  [0.154,0.31,0.56],[0.166,0.38,0.51]
],"skinPanel","skinTrim",0.010);
flankPanel(mesh,mantle,[
  [-0.049,0.82,0.88],[-0.031,0.70,0.95],[0.028,0.66,0.96],
  [0.099,0.65,0.91],[0.142,0.62,0.84],[0.158,0.68,0.78]
],"inset","seam",0.010);
flankPanel(mesh,mantle,[
  [0.179,0.43,0.70],[0.194,0.26,0.83],[0.228,0.18,0.87],
  [0.290,0.17,0.83],[0.302,0.28,0.70]
],"metal","bevel",0.011);
flankPanel(mesh,mantle,[
  [0.314,0.39,0.65],[0.332,0.22,0.76],[0.376,0.20,0.83],
  [0.455,0.20,0.80],[0.500,0.30,0.69],[0.513,0.42,0.59]
],"polymer","seam",0.009);
flankPanel(mesh,mantle,[
  [0.315,0.13,0.23],[0.336,0.06,0.27],[0.39,0.065,0.27],
  [0.469,0.10,0.27],[0.503,0.16,0.24]
],"skinPanel","skinTrim",0.008);

// An open heel keeps daylight between the upper casting and the lower polymer bridge.
slab(mesh,[[-0.349,0.028],[-0.342,0.012],[-0.317,0.014],[-0.301,0.037],
  [-0.289,0.138],[-0.300,0.166],[-0.328,0.177],[-0.349,0.158]],0.086,"polymer","grainShade");
slab(mesh,[[-0.328,0.026],[-0.304,0.023],[-0.151,0.078],[-0.099,0.108],
  [-0.151,0.102],[-0.306,0.045]],0.044,"grainLight","polymer");
mouldedGrip(mesh,[
  [-0.115,-0.061,0.024,0.032],[-0.105,-0.060,0.036,0.040,"grainShade"],
  [-0.089,-0.055,0.039,0.041,"polymer"],[-0.066,-0.047,0.036,0.039],
  [-0.024,-0.028,0.033,0.037],[0.021,-0.008,0.031,0.035],
  [0.056,0.006,0.041,0.041],[0.083,0.013,0.045,0.043,"grainShade"]
]);

// The hanging front pad curves back into the underside of the metal spine.
mouldedGrip(mesh,[
  [-0.055,0.185,0.025,0.030],[-0.045,0.182,0.038,0.038,"grainShade"],
  [-0.022,0.174,0.046,0.042],[0.018,0.159,0.049,0.044],
  [0.047,0.150,0.060,0.048],[0.066,0.156,0.087,0.054,"grainLight"],
  [0.089,0.163,0.099,0.055,"grainShade"]
]);

// Warm lozenge inside a dark field. Shallow oblique ribs on the rear cheek
// and the grip catch the rim light without changing the silhouette.
for (const side of [-1,1]) {
  slab(mesh,[[0.018,0.174],[0.023,0.169],[0.055,0.171],[0.061,0.177],
    [0.030,0.177]],0.003,"light","seam",side*0.070);
  for(const [z,y] of [[-0.060,-0.087],[-0.052,-0.065],[-0.043,-0.043]]) {
    slab(mesh,[[z-0.019,y],[z+0.015,y+0.008],[z+0.018,y+0.013],
      [z-0.016,y+0.005]],0.003,"grainLight","grainShade",side*0.038);
  }
}
export default art;
