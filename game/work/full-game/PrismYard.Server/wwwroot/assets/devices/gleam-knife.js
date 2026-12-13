import { device, slab } from "./forms.js";
import { face } from "../depot/geometry.js";

// Original Prism Yard light token by UX/UI 06. The luminous form has a rounded,
// swept end and a bright inset suspended within its two lavender faces.
const art = device("gleam-knife", {
  polymer: "#393448", metal: "#616476", bevel: "#9699aa",
  skinPanel: "#b79eff", glow: "#e8d9ff", core: "#fff7dd", shadow: "#8274c2"
});
art.pivot = [0.033, -0.055, 0.025];
art.actionPose = { rise: 0.010, pitch: -0.46, roll: 0.12 };

const part = art.mesh;
slab(part, [[-0.084,-0.065],[-0.061,-0.087],[0.065,0.034],
  [0.075,0.056],[0.048,0.072],[-0.067,-0.036]], 0.056, "polymer", "metal");
slab(part, [[-0.090,-0.063],[-0.079,-0.080],[-0.063,-0.092],
  [-0.046,-0.077],[-0.064,-0.049]], 0.061, "metal", "bevel");
slab(part, [[0.025,0.050],[0.065,0.021],[0.097,0.041],
  [0.101,0.058],[0.059,0.095],[0.031,0.087]], 0.069, "metal", "bevel");
// Split the optical faces at the light ribbon so the studio and hand renderers
// agree on the color boundaries even at a grazing angle.
const slices = [
  [[0.094,0.055],[0.061,0.084],0.018], [[0.142,0.088],[0.121,0.149],0.019],
  [[0.205,0.133],[0.175,0.186],0.015], [[0.258,0.185],[0.236,0.214],0.009],
  [[0.275,0.218],[0.270,0.229],0.005]
];
const stripe = [0,0.27,0.46,0.83,1];
const colors = ["shadow","core","skinPanel","glow"];
function point([lower,upper,width], t, side) {
  return [side*width,lower[1]+t*(upper[1]-lower[1]),lower[0]+t*(upper[0]-lower[0])];
}
for (let i = 1; i < slices.length; i++) {
  const a = slices[i-1], b = slices[i];
  for (const side of [-1,1]) {
    for (let band = 0; band < colors.length; band++) {
      const low = stripe[band], high = stripe[band+1];
      const quad = [point(a,high,side),point(b,high,side),point(b,low,side),point(a,low,side)];
      face(part,colors[band],side > 0 ? quad : quad.reverse());
    }
  }
  face(part,"glow",[point(a,1,-1),point(b,1,-1),point(b,1,1),point(a,1,1)]);
  face(part,"glow",[point(a,0,1),point(b,0,1),point(b,0,-1),point(a,0,-1)]);
}
const start = slices[0], end = slices.at(-1);
face(part,"shadow",[point(start,0,-1),point(start,1,-1),point(start,1,1),point(start,0,1)]);
face(part,"core",[point(end,0,1),point(end,1,1),point(end,1,-1),point(end,0,-1)]);

export default art;
