import { face } from "../depot/geometry.js";
import { device } from "./forms.js";
import { orbBands } from "./orb-forms.js";

// UX/UI 06. A jade seed in a silver mantle. Six external shield petals make
// a high crenellated crown and a tapered lower body from any horizontal view.
const art = device("aegis-orb", {
  skinPanel: "#9dcab7", mint: "#b9e8d5", pearl: "#ecf2d4", inset: "#316e67",
  shell: "#778f93", bevel: "#ccdbd5", rim: "#495d65", dark: "#374951"
});
const center = [0, 0.081, 0.051];
art.flightOrigin = center;
art.pivot = [0.031, -0.046, 0.017];
art.actionPose = { rise: 0.034, pitch: -0.21, roll: -0.15 };
orbBands(art.mesh, center, 12, [
  [-0.124,0.025,0.025],[-0.095,0.061,0.061],[-0.048,0.092,0.092],
  [0.028,0.095,0.095],[0.067,0.084,0.084],[0.095,0.054,0.054],[0.107,0.021,0.021]
], band => ["dark","inset","skinPanel","mint","mint","pearl"][band], ["dark","pearl"]);

for (let i = 0; i < 6; i++) {
  const angle = Math.PI / 6 + i * Math.PI / 3;
  const vertex = (offset, radius, height) => [
    center[0] + Math.cos(angle+offset)*radius, center[1]+height,
    center[2] + Math.sin(angle+offset)*radius
  ];
  const tip=vertex(0,0.061,-0.097), left=vertex(-0.36,0.119,0.043);
  const right=vertex(0.36,0.119,0.043), top=vertex(0,0.117,0.101);
  const spine=vertex(0,0.124,0.022);
  face(art.mesh,"shell",[left,spine,tip]);
  face(art.mesh,"skinPanel",[spine,right,tip]);
  face(art.mesh,"bevel",[top,spine,left]);
  face(art.mesh,"shell",[top,right,spine]);
  const inside=vertex(0,0.095,0.060);
  face(art.mesh,"rim",[left,inside,top]);
  face(art.mesh,"rim",[top,inside,right]);
  face(art.mesh,"dark",[inside,left,tip]);
  face(art.mesh,"dark",[inside,tip,right]);
}
export default art;
