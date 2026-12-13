import { cut, line, oval } from "../five-seven/paper.js";

// A leaping figure launches a vermilion ribbon. Its broad loops flatten as the available paint field narrows.
const palette = {
  ground: "#e5bbaf",
  figure: "#573e57",
  dress: "#ba5669",
  ribbon: "#ce6247",
  light: "#fae4bf",
};

const patches = [
oval("figure",16,19,1.65,1.95,10),
  ...line("figure",[[15.5,17],[14.5,14],[12,11.7],[8,9],[4,8.4]],1.45),
  ...line("figure",[[14,12],[19,11.4],[23,13],[26,15]],1.2),
  ...line("figure",[[16,16.5],[20,17.2],[23.5,20.5]],.95),
  ...line("figure",[[15.5,16.2],[11.5,17.2],[9,19]],.9),
  cut("dress",[[15.5,17],[17.2,16.4],[15.8,13.6],[19,12.2],[14,10.8],[10.5,12.1],[13.9,14.5]]),
  ...line("ribbon",[[23.5,20.5],[29,22],[33,20],[32,17],[28,15.5],[28,13.5],[33,13],[41,16.5],[47,21],[54,22.3],[58,20.5],[57,18],[52,16.8],[53,15.5],[60,16.1],[73,21.7],[82,22.5],[94,20.5],[101,21]],1.65),
  ...line("light",[[34,13.6],[41,17],[47,21.5],[52,22.4]],.5),
  ...line("light",[[62,17.7],[73,22.3],[80,22.9]],.55),
];

const front = [
...line("ribbon",[[7,9],[23,12],[40,21],[53,22],[61,19],[59,14],[47,12],[44,9],[51,7],[66,9],[91,18]],3),
  ...line("light",[[13,11],[24,13],[40,22],[50,23]],.85),
];

export default {
  id: "awp-ribbon-dancer", name: "Ribbon Dancer", palette, patches, front,
  surfaces: {metal: "#756271", bevel: "#b5a29f", seam: "#4a3a4c"}
};
