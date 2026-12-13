import { face } from "../depot/geometry.js";
import { device } from "./forms.js";
import { castMantle, crownPanel, flankPanel, heelPad, mouldedGrip } from "./cast-casing.js";
import { frontBadge } from "./weapon-body.js";

// A wide, low resonator wrapped in three descending pewter bindings.
const art=device("chime-loom",{
  metal:"#747773", bevel:"#a7a99e", seam:"#5b625e", inset:"#252b28",
  polymer:"#393d37", grainShade:"#292f2a", grainLight:"#55584e",
  skinPanel:"#377d7c", skinTrim:"#7b9990", skinFront:"#517a77",
  light:"#e7bd7b", worn:"#b6b4a4",
  binding:"#95836a",bindingLip:"#bcaf91",
  beatOne:"#b59961",beatTwo:"#b59961",beatThree:"#b59961"
});
art.frontSkinSurface="skinFront";
art.gripCenter = [0, -0.035, -0.026];
art.wrapSkinSurface="skinTrim";
const mesh=art.mesh;
const body=[
  [-0.202,0.065,0.176,0.063],[-0.181,0.049,0.196,0.078],
  [-0.126,0.044,0.212,0.090],[-0.057,0.039,0.225,0.098],
  [-0.010,0.040,0.234,0.102],[0.046,0.042,0.248,0.108],
  [0.103,0.046,0.260,0.112],[0.165,0.053,0.274,0.117],
  [0.220,0.065,0.280,0.118],[0.250,0.073,0.273,0.114],
  [0.264,0.085,0.261,0.104]
];
castMantle(mesh,body,false);
heelPad(mesh,body[0],4);
flankPanel(mesh,body,[
  [-0.176,0.35,0.64],[-0.160,0.21,0.79],[-0.132,0.17,0.83],
  [-0.058,0.15,0.83],[0.047,0.18,0.82],[0.139,0.20,0.80],
  [0.201,0.28,0.72],[0.227,0.45,0.60]
],"skinPanel","skinTrim",0.009);
mouldedGrip(mesh,[
  [-0.119,-0.047,0.020,0.032],[-0.109,-0.047,0.034,0.039,"grainShade"],
  [-0.087,-0.044,0.038,0.041],[-0.035,-0.026,0.037,0.042],
  [0.010,-0.009,0.034,0.040],[0.043,-0.002,0.041,0.045],
  [0.061,0.008,0.047,0.046,"grainLight"]
]);

export const chimeBeatSockets=[
  {material:"beatOne",center:[0,0.226,-0.126]},
  {material:"beatTwo",center:[0,0.248,-0.010]},
  {material:"beatThree",center:[0,0.274,0.103]}
];
for(const {material,center:[,top,z]} of chimeBeatSockets) {
  // Each cast binding turns down at both sides. The dark felt lip below it
  // makes each step readable even when a lamp and the paint are both dim.
  crownPanel(mesh,body,[[z-0.037,0.88,0.005],[z-0.030,0.96,0.010],
    [z-0.021,0.96,0.014],[z+0.019,0.96,0.014],
    [z+0.027,0.95,0.010],[z+0.034,0.87,0.005]],"binding","bindingLip");
  flankPanel(mesh,body,[[z-0.034,0.76,0.88],[z-0.025,0.68,0.91],
    [z+0.015,0.68,0.91],[z+0.028,0.76,0.89]],"binding","bindingLip",0.009);
  face(mesh,"inset",[[-0.027,top,z-0.013],[-0.027,top+0.004,z+0.013],
    [0.027,top+0.004,z+0.013],[0.027,top,z-0.013]]);
  face(mesh,material,[[-0.021,top+0.0017,z-0.007],[-0.019,top+0.0037,z+0.007],
    [0.021,top+0.0037,z+0.007],[0.019,top+0.0017,z-0.007]]);
}
for(const [index,{material}] of chimeBeatSockets.entries()){
  const x=(index-1)*0.029;
  frontBadge(art,0.267,material,[[x-0.007,0.103],[x+0.006,0.103],
    [x+0.008,0.117],[x-0.005,0.117]]);
}

const poses=new WeakMap();
export function poseChimeLoom(prop,beat){
  if(!Number.isInteger(beat) || beat<1 || beat>3) return prop;
  if(!poses.has(prop)) poses.set(prop,new Map());
  const cache=poses.get(prop);
  if(!cache.has(beat)){
    const materials={...prop.materials};
    for(const [index,{material}] of chimeBeatSockets.entries()){
      materials[material]={color:index===beat-1 ? "#fff0b5" : "#706957"};
    }
    cache.set(beat,{...prop,materials});
  }
  return cache.get(beat);
}
export default art;
