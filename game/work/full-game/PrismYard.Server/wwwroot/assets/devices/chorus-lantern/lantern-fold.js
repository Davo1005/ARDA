import { device } from "../forms.js";
import { mouldedGrip } from "../cast-casing.js";
import { foldedHull } from "./folded-hull.js";

// UX/UI 06. The shallow rear shoulder overhangs the hand. In front it folds
// down into a broad suspended apron with a clipped lower corner and a flat lip.
const art=device("lantern-fold",{
  metal:"#767873",bevel:"#b1b1a7",inset:"#383931",polymer:"#343732",
  grainShade:"#282a26",grainLight:"#474b43",skinPanel:"#76647c",
  skinFront:"#776a7b",skinTrim:"#989499",foldOne:"#99865f",foldTwo:"#99865f"
});
art.frontSkinSurface="skinFront";
art.wrapSkinSurface="skinTrim";
art.gripCenter=[0,-0.051,-0.022];
foldedHull(art,[
  [-0.230,0.099,0.151,0.042],[-0.214,0.088,0.166,0.054],
  [-0.146,0.082,0.185,0.061],[-0.087,0.069,0.194,0.065],
  [-0.040,0.045,0.198,0.070],[0.031,0.039,0.201,0.074],
  [0.065,0.018,0.200,0.078],[0.103,-0.039,0.198,0.083],
  [0.138,-0.062,0.194,0.085],[0.221,-0.062,0.186,0.087],
  [0.269,-0.045,0.177,0.083],[0.300,-0.011,0.169,0.077],
  [0.310,0.009,0.159,0.067]
],{
  start:0.138,inks:["foldOne","foldTwo"],
  rows:[[0,0.11,0.24,0.46,0.59],[1,0.41,0.54,0.77,0.90]]
});
mouldedGrip(art.mesh,[
  [-0.130,-0.039,0.027,0.029],[-0.122,-0.038,0.035,0.035,"grainLight"],
  [-0.101,-0.034,0.036,0.038,"grainShade"],[-0.051,-0.022,0.035,0.039],
  [-0.006,-0.014,0.036,0.038],[0.035,-0.009,0.041,0.041],
  [0.061,-0.008,0.046,0.043,"grainLight"]
]);

// Keep the public moving/still contract used by the previous Lantern model.
const views=new WeakMap();
export function poseLanternFold(prop,state) {
  if(state!=="moving" && state!=="still") return prop;
  if(!views.has(prop)) {
    const first={...prop.materials,foldOne:{color:"#ffdc91"}};
    views.set(prop,{
      moving:{...prop,materials:first},
      still:{...prop,materials:{...first,foldTwo:{color:"#fff2c8"}}}
    });
  }
  return views.get(prop)[state];
}
export default art;
