import { face } from "../depot/geometry.js";
import { device } from "./forms.js";
import { orbBands } from "./orb-forms.js";

// UX/UI 06. A flattened pigment pearl with a tilted ribbon and two raised
// droplets. The ribbon projects beyond the body on both sides in silhouette.
const art = device("tint-orb", {
  skinPanel: "#ce6099", pearl: "#ee91bc", inset: "#8d426e", underside: "#763f70",
  band: "#f6bb7d", bandEdge: "#ffe2a8", bandShade: "#cd7457", glint: "#ffdfd4"
});
const center = [0, 0.066, 0.060];
art.flightOrigin = center;
art.pivot = [0.032, -0.046, 0.014];
art.actionPose = { rise: 0.032, pitch: -0.26, roll: 0.18 };
orbBands(art.mesh, center, 16, [
  [-0.083,0.043,0.040],[-0.068,0.092,0.083],[-0.033,0.125,0.115],
  [0.018,0.135,0.126],[0.051,0.119,0.104],[0.077,0.088,0.073],[0.088,0.040,0.036]
], (band, segment) => {
  if (band < 2) return band === 0 ? "underside" : "inset";
  if (band > 3) return "pearl";
  return band === 3 && segment % 8 === 2 ? "pearl" : "skinPanel";
}, ["underside","glint"]);

const ribbonPoint = (index, radius, lift) => {
  const angle = index * Math.PI / 9;
  const x = Math.cos(angle) * radius, z = Math.sin(angle) * radius * 0.96;
  return [x, center[1] + 0.29*x - 0.17*z + lift, center[2] + z];
};
for (let i = 0; i < 18; i++) {
  const j = i + 1, outer = 0.169, inner = 0.107;
  face(art.mesh, i % 6 === 0 ? "bandEdge" : "band", [ribbonPoint(i, inner, 0.008),
    ribbonPoint(j, inner, 0.008),ribbonPoint(j, outer, 0.008),ribbonPoint(i, outer, 0.008)]);
  face(art.mesh, "bandShade", [ribbonPoint(i,outer,-0.004), ribbonPoint(i,outer,0.008),
    ribbonPoint(j,outer,0.008),ribbonPoint(j,outer,-0.004)]);
  face(art.mesh, "bandShade", [ribbonPoint(i,outer,-0.004),ribbonPoint(j,outer,-0.004),
    ribbonPoint(j,inner,-0.004),ribbonPoint(i,inner,-0.004)]);
}
orbBands(art.mesh, [0.043,0.135,0.095], 8,
  [[-0.005,0.016,0.013],[0.005,0.020,0.015],[0.020,0.009,0.007]],
  () => "pearl", ["pearl","glint"]);
orbBands(art.mesh, [0.014,0.151,0.073], 8,
  [[-0.004,0.010,0.009],[0.002,0.013,0.012],[0.009,0.007,0.006]],
  () => "glint", ["pearl","glint"]);
export default art;
