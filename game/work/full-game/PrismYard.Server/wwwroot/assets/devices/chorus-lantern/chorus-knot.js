import { device } from "../forms.js";
import { mouldedGrip } from "../cast-casing.js";
import { foldedHull } from "./folded-hull.js";

// UX/UI 06. A tall backward-raked shoulder descends into two short, blunt
// shelves. A woven metal inlay sits above the continuous enamel cheek.
const art=device("chorus-knot",{
  metal:"#777b79",bevel:"#b2afa3",inset:"#292f31",polymer:"#36393a",
  grainShade:"#282a2c",grainLight:"#484b49",skinPanel:"#51847e",
  skinFront:"#557e78",skinTrim:"#91a096",knotLead:"#aba78d",knotReply:"#83868a"
});
art.frontSkinSurface="skinFront";
art.wrapSkinSurface="skinTrim";
art.gripCenter=[0,-0.044,-0.028];
foldedHull(art,[
  [-0.194,0.072,0.142,0.048],[-0.176,0.055,0.170,0.062],
  [-0.137,0.045,0.248,0.077],[-0.103,0.041,0.283,0.083],
  [-0.054,0.042,0.289,0.086],[0.020,0.045,0.253,0.086],
  [0.102,0.049,0.212,0.079],[0.143,0.050,0.198,0.077],
  [0.155,0.051,0.184,0.075],[0.160,0.052,0.141,0.073],
  [0.184,0.052,0.138,0.067],[0.229,0.057,0.135,0.062],
  [0.240,0.069,0.124,0.052]
],{
  start:-0.054,inks:["knotLead","knotReply"],
  rows:[[0,0.15,0.24,0.76,0.85],[0.40,0.39,0.48,0.52,0.61],
    [0.50,0.43,0.50,0.51,0.58],[0.60,0.39,0.48,0.52,0.61],[1,0.15,0.24,0.76,0.85]]
});
mouldedGrip(art.mesh,[
  [-0.118,-0.049,0.030,0.032],[-0.110,-0.048,0.037,0.038,"grainLight"],
  [-0.095,-0.044,0.038,0.039,"grainShade"],[-0.044,-0.028,0.036,0.040],
  [0.005,-0.012,0.036,0.040],[0.040,-0.001,0.043,0.043],
  [0.058,0.004,0.046,0.045,"grainLight"]
]);

// The front end supplies the resolved visual phase. An equipped finish keeps
// its original geometry and colors outside the two strands.
const views=new WeakMap();
export function poseChorusKnot(prop,phase) {
  if(phase!==1 && phase!==2) return prop;
  if(!views.has(prop)) {
    const lead={color:"#ffe6ab"}, reply={color:"#c7eeea"};
    views.set(prop,[
      {...prop,materials:{...prop.materials,knotLead:lead}},
      {...prop,materials:{...prop.materials,knotLead:lead,knotReply:reply}}
    ]);
  }
  return views.get(prop)[phase-1];
}
export default art;
