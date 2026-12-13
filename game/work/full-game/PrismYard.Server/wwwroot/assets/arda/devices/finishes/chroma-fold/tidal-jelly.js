import { cut, line, oval } from "../five-seven/paper.js";

// A translucent apricot bell trails three long asymmetrical tentacles into a dark current.
const palette = {
  "ground": "#30445f",
  "flow": "#56829b",
  "bell": "#ed9b74",
  "silk": "#f5ce9e",
  "violet": "#b7a9d2"
};

const patches = [
  cut("flow", [[-1, 7], [4, 12], [11, 14], [18, 12], [26, 14], [34, 22], [33, 18], [25, 11], [19, 9], [9, 10], [-2, 4]]),
  cut("bell", [[5, 46], [5, 51], [8, 56], [13, 58], [17, 57], [21, 52], [23, 47], [20, 47], [18, 45], [15, 47], [12, 45], [9, 47]]),
  ...line("silk", [[7, 51], [9, 55], [13, 56], [16, 55]], 1.2),
  ...line("violet", [[8, 46], [6, 40], [8, 35], [7, 30], [3, 26]], 1.4),
  ...line("silk", [[12, 45], [10, 38], [13, 32], [12, 26], [8, 20], [9, 16]], 1.6),
  ...line("bell", [[17, 45], [15, 39], [18, 34], [17, 28], [13, 24]], 1.2),
  oval("flow", 6, 64, 1.5, 1.5),
  oval("silk", 16, 70, 0.9, 0.9),
  oval("violet", 23, 61, 1.3, 1.3)
];

const front = [
  cut("bell", [[2, 47], [3, 54], [9, 60], [17, 61], [24, 58], [29, 53], [31, 48], [25, 46], [21, 48], [16, 45], [11, 48], [6, 46]]),
  ...line("silk", [[7, 54], [12, 58], [18, 58]], 1.5),
  ...line("violet", [[7, 47], [4, 39], [8, 31], [5, 21]], 2),
  ...line("silk", [[15, 46], [12, 36], [17, 28], [14, 16]], 1.6),
  ...line("bell", [[24, 47], [21, 38], [25, 30], [23, 23]], 2)
];

export default {
  id: "chroma-fold-tidal-jelly", name: "Tidal Jelly", palette, patches, front,
  surfaces: { metal: "#536b86" }
};
