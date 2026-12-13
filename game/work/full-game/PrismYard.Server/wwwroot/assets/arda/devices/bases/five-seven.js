import { device, slab } from "../../../devices/forms.js";
import { mouldedGrip } from "../../../devices/cast-casing.js";
import { shell } from "../../../devices/weapon-shell.js";

// UX/UI 06 · ARDA. Hand-drawn profiles for a sealed display prop.
// Positive Z follows the long edge of the upper. The grip is centred on handR.
const art = device("five-seven", {
  metal: "#636968", bevel: "#8b9290", polymer: "#3c403e", recess: "#282d2c",
  gripRubber: "#303433", gripEdge: "#505552", skinPanel: "#626867",
  skinTrim: "#777e7b", skinFront: "#4e5553"
});
art.gripCenter = [0, -0.041, -0.041];
art.wrapSkinSurface = "skinTrim";
art.frontSkinSurface = "skinFront";
const model = art.mesh;

// A continuous roof slopes into the short heel. The broad flank is left bare.
shell(model, [
  [-0.150, 0.082, 0.152, 0.036, 0.010],
  [-0.134, 0.076, 0.174, 0.049, 0.013],
  [-0.095, 0.077, 0.184, 0.055, 0.016],
  [-0.052, 0.076, 0.176, 0.055, 0.014],
  [0.019, 0.076, 0.174, 0.054, 0.010],
  [0.195, 0.078, 0.173, 0.054, 0.010],
  [0.220, 0.086, 0.165, 0.048, 0.012]
], "skinPanel", "metal", "skinFront");

shell(model, [
  [-0.155, 0.054, 0.080, 0.038, 0.006],
  [-0.121, 0.041, 0.081, 0.054, 0.009],
  [-0.059, 0.037, 0.080, 0.052, 0.008],
  [0.055, 0.038, 0.081, 0.049, 0.007],
  [0.169, 0.043, 0.082, 0.046, 0.008],
  [0.207, 0.059, 0.083, 0.043, 0.006]
], "polymer", "gripEdge", "polymer");

// Palm swell, waist and flared heel form one continuous matte volume.
mouldedGrip(model, [
  [-0.145, -0.081, 0.045, 0.037],
  [-0.138, -0.083, 0.052, 0.046, "gripEdge"],
  [-0.126, -0.080, 0.052, 0.047, "gripRubber"],
  [-0.090, -0.067, 0.046, 0.045],
  [-0.048, -0.051, 0.044, 0.043],
  [-0.012, -0.043, 0.042, 0.041],
  [0.020, -0.044, 0.048, 0.044],
  [0.055, -0.055, 0.062, 0.048]
]);

// A sculpted open corner breaks up the lower silhouette in the HUD thumbnail.
slab(model, [[0.063, 0.048], [0.084, 0.046], [0.084, 0.002],
  [0.065, -0.022], [0.057, -0.010], [0.064, 0.004]], 0.048, "polymer", "gripEdge");
slab(model, [[-0.020, -0.022], [0.057, -0.022], [0.073, -0.015],
  [0.066, -0.004], [0.053, -0.009], [-0.014, -0.010]], 0.048, "polymer", "gripEdge");

for (const side of [-1, 1]) {
  // A bevelled cheek land and a recessed graphite heel distinguish the casting.
  slab(model, [[-0.043, 0.106], [-0.023, 0.100], [0.173, 0.104],
    [0.196, 0.119], [0.184, 0.140], [-0.011, 0.143]],
    0.0035, "skinPanel", "skinTrim", side * 0.055);
  for (const z of [-0.123, -0.102, -0.081]) {
    slab(model, [[z, 0.107], [z + 0.008, 0.105], [z + 0.022, 0.149],
      [z + 0.014, 0.151]], 0.003, "recess", "metal", side * 0.055);
  }
  // A shaped rubber field follows the diagonal of the palm. Its staggered
  // lozenges are individually drawn relief shared by both views.
  slab(model, [[-0.120, -0.124], [-0.064, -0.124], [-0.025, -0.027],
    [-0.038, -0.009], [-0.074, -0.026]], 0.005, "gripRubber", "gripEdge", side * 0.044);
  for (let row = 0; row < 7; row++) {
    const y = -0.113 + row * 0.012;
    const center = -0.087 + row * 0.0047;
    for (let column = 0; column < 3; column++) {
      const z = center + (column - 1) * 0.011 + (row % 2) * 0.002;
      slab(model, [[z - 0.003, y], [z, y - 0.002], [z + 0.004, y + 0.002],
        [z, y + 0.004]], 0.0015, "gripEdge", "gripRubber", side * 0.047);
    }
  }
}

export default art;
