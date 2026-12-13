import { face } from "../../depot/geometry.js";
import { device } from "../forms.js";
import { mouldedGrip } from "../cast-casing.js";

// UX/UI 06. A low skiff with a raised, round prow. The colored flank follows
// the sweep. Two separately lit moon inlays sit aft, outside the enamel.
const art = device("lunar-shuttle", {
  metal: "#767982", bevel: "#b4b3ae", seam: "#555760", inset: "#292a31",
  polymer: "#34343b", grainShade: "#27272d", grainLight: "#4b4b53",
  skinPanel: "#65506d", skinFront: "#66546c", skinTrim: "#96909a", worn: "#b9b5af",
  firstMoon: "#738d9e", secondMoon: "#738d9e"
});
art.frontSkinSurface = "skinFront";
art.wrapSkinSurface = "skinTrim";
art.gripCenter = [0, -0.045, -0.026];
const mesh = art.mesh;
const hull = [
  [-0.225,0.074,0.137,0.048], [-0.204,0.054,0.159,0.065],
  [-0.161,0.044,0.184,0.078], [-0.137,0.041,0.188,0.081],
  [-0.091,0.039,0.190,0.084],
  [-0.045,0.038,0.182,0.085], [0.020,0.040,0.162,0.082],
  [0.081,0.046,0.151,0.078], [0.142,0.055,0.153,0.075],
  [0.210,0.068,0.162,0.070], [0.277,0.085,0.179,0.063],
  [0.329,0.105,0.195,0.055], [0.372,0.131,0.213,0.045],
  [0.403,0.160,0.234,0.033], [0.423,0.194,0.252,0.022],
  [0.428,0.215,0.254,0.015]
];
// Each band is part of the common hull. Metal, enamel, rubber and the
// moon windows share edges instead of relying on overlaid depth offsets.
const profile = [
  [0,0.00,"polymer"], [0.65,0.04,"metal"], [0.91,0.17,"bevel"],
  [0.98,0.22,"skinTrim"], [1.00,0.25,"skinPanel"], [1.01,0.61,"skinPanel"],
  [1.00,0.82,"skinTrim"], [0.97,0.84,"bevel"], [0.83,0.94,"metal"],
  [0.62,0.985,"seam"], [0.55,0.993,"polymer"], [0,1]
];
export const lunarMoonSockets = [];
function point(section,side,index) {
  const [z,low,high,width]=section, [x,t]=profile[index];
  return [x*width*side, low+(high-low)*t, z];
}
function blend(a,b,t) { return a.map((n,i)=>n+(b[i]-n)*t); }
function moonWindow(leftLow,leftHigh,rightLow,rightHigh,side,material) {
  const at=(u,v)=>blend(blend(leftLow,leftHigh,v),blend(rightLow,rightHigh,v),u);
  if(side===1) lunarMoonSockets.push({material,center:at(0.54,0.50)});
  let previous;
  for(let row=0;row<=12;row++) {
    const v=row/12, curve=Math.sqrt(Math.max(0,1-(2*v-1)**2));
    const knots=[0,0.38+0.12*curve,0.38+0.38*curve,1].map(u=>at(u,v));
    if(previous) for(let i=0;i<3;i++) {
      const facePoints=[previous[i],knots[i],knots[i+1],previous[i+1]];
      if(i===1 && row===1) facePoints.pop();
      if(i===1 && row===12) facePoints.splice(2,1);
      face(mesh,i===1 ? material : "inset",side>0 ? facePoints : facePoints.reverse());
    }
    previous=knots;
  }
}
for(const side of [-1,1]) {
  for(let s=1;s<hull.length;s++) {
    const left=hull[s-1], right=hull[s];
    for(let i=0;i<profile.length-1;i++) {
      const a=point(left,side,i), b=point(left,side,i+1);
      const c=point(right,side,i+1), d=point(right,side,i);
      if(i===5 && (s===4 || s===5)) {
        moonWindow(a,b,d,c,side,s===4 ? "firstMoon" : "secondMoon");
      } else {
        const material=profile[i][2];
        const atTip = s<=2 || s===hull.length-1;
        face(mesh,atTip && material.startsWith("skin") ? "metal" : material,
          side>0 ? [a,b,c,d] : [d,c,b,a]);
      }
    }
  }
}
for(const [section,front] of [[hull[0],false],[hull.at(-1),true]]) {
  const rim=[...profile.map((_,i)=>point(section,1,i)),
    ...profile.slice(1,-1).map((_,i)=>point(section,-1,i+1)).reverse()];
  face(mesh,front ? "skinFront" : "metal",front ? rim : rim.reverse());
}
mouldedGrip(mesh, [
  [-0.123,-0.045,0.020,0.028], [-0.115,-0.044,0.032,0.035,"grainShade"],
  [-0.089,-0.040,0.037,0.038], [-0.045,-0.026,0.036,0.039],
  [-0.004,-0.014,0.036,0.038], [0.030,-0.008,0.042,0.042],
  [0.056,-0.005,0.049,0.045,"grainLight"]
]);

const poses = new WeakMap();
// 1 lights the first crescent when the timed effect arrives. 2 lights the
// other on its confirmed follow-up. A missing or cleared phase is the idle paint.
export function poseLunarShuttle(prop, phase) {
  if (phase !== 1 && phase !== 2) return prop;
  if (!poses.has(prop)) {
    poses.set(prop, lunarMoonSockets.map(({material}) => ({
      ...prop, materials: {...prop.materials, [material]: {color: "#d8f5ff"}}
    })));
  }
  return poses.get(prop)[phase-1];
}
export default art;
