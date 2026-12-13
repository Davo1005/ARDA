import { cut, line, oval } from "../five-seven/paper.js";

// Two overlapping celestial discs leave a broken crescent above a staggered orbital chart.
const palette = {
  "ground": "#30334f",
  "dusk": "#67528c",
  "ember": "#ed825b",
  "moon": "#f9ca8d",
  "star": "#c1dce6"
};

const patches = [
  cut("dusk", [[-1, 55], [8, 53], [15, 48], [31, 47], [34, 42], [34, 49], [20, 52], [7, 57], [-1, 61]]),
  oval("moon", 20, 57, 9, 9, 24),
  oval("dusk", 16, 60, 8.6, 8.6, 20),
  oval("ember", 26, 27, 4.4, 4.4, 16),
  ...line("star", [[-2, 14], [7, 19], [14, 18], [22, 24], [32, 24]], 0.9),
  ...line("moon", [[2, 10], [10, 14], [16, 13]], 0.9),
  oval("star", 7, 19, 1.3, 1.3),
  oval("star", 15, 32, 1.25, 1.25),
  oval("moon", 28, 45, 0.8, 0.8),
  cut("star", [[24, 68], [25, 71], [26, 68], [29, 67], [26, 66], [25, 63], [24, 66], [21, 67]])
];

const front = [
  oval("moon", 17, 56, 9, 10, 20),
  oval("dusk", 12, 60, 8.5, 9.5, 20),
  ...line("star", [[0, 22], [12, 28], [20, 26], [32, 34]], 1),
  oval("ember", 22, 28, 2.5, 3)
];

export default {
  id: "chroma-sail-transit-eclipse", name: "Transit Eclipse", palette, patches, front,
  surfaces: { metal: "#494a65" }
};
