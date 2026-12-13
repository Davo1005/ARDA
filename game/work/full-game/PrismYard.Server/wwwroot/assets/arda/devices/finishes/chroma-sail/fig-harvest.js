import { cut, line, oval } from "../five-seven/paper.js";

// A warm split fig shows pale pips against a cool botanical branch.
const palette = {
  "ground": "#344e48",
  "leaf": "#8cb98a",
  "rind": "#f0bf82",
  "flesh": "#bf4e60",
  "pip": "#ffdcad"
};

const patches = [
  ...line("leaf", [[3, 0], [12, 17], [14, 35], [21, 50], [23, 75]], 2),
  cut("leaf", [[13, 32], [6, 39], [3, 52], [10, 49], [15, 40]]),
  cut("leaf", [[19, 48], [22, 55], [30, 62], [31, 55], [24, 47]]),
  cut("rind", [[19, 50], [22, 49], [23, 44], [28, 39], [31, 31], [29, 23], [24, 19], [19, 20], [15, 26], [15, 33], [18, 41]]),
  cut("flesh", [[20, 44], [22, 42], [26, 37], [29, 31], [27, 25], [23, 22], [19, 24], [17, 29], [18, 36]]),
  oval("pip", 21, 34, 0.9, 1.5),
  oval("pip", 24, 36, 1, 1.3),
  oval("pip", 25, 29, 1.1, 1.6),
  oval("pip", 21, 27, 0.8, 1.4),
  oval("pip", 23, 32, 0.65, 1.1),
  cut("leaf", [[7, 12], [2, 15], [0, 23], [6, 22], [11, 16]]),
  ...line("rind", [[17, 50], [21, 57], [23, 68]], 0.9)
];

const front = [
  ...line("leaf", [[8, 0], [14, 26], [18, 43], [20, 78]], 2),
  cut("rind", [[15, 57], [21, 59], [27, 47], [26, 36], [20, 30], [14, 35], [12, 44]]),
  cut("flesh", [[17, 54], [21, 55], [25, 46], [24, 38], [19, 34], [15, 40]]),
  oval("pip", 18, 43, 1.1, 2),
  oval("pip", 21, 48, 1.1, 2)
];

export default {
  id: "chroma-sail-fig-harvest", name: "Fig Harvest", palette, patches, front,
  surfaces: { metal: "#566e58" }
};
