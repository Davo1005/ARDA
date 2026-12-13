import { cut, line, oval } from "../five-seven/paper.js";

// Looped curtain folds open around a single lit hanging pendant.
const palette = {
  "ground": "#322b4f",
  "velvet": "#a84463",
  "rose": "#e77583",
  "gold": "#f9c976",
  "light": "#fff0bd"
};

const patches = [
  cut("velvet", [[-1, -2], [-1, 82], [13, 82], [15, 65], [9, 43], [5, 33], [9, 2]]),
  cut("velvet", [[20, 81], [33, 81], [33, 4], [29, 5], [29, 29], [23, 42], [19, 58]]),
  ...line("rose", [[1, 77], [5, 57], [7, 49], [4, 39]], 1.8),
  ...line("rose", [[31, 71], [28, 58], [25, 48], [28, 36]], 1.2),
  ...line("gold", [[-1, 35], [5, 32], [9, 36]], 1.2),
  ...line("gold", [[25, 38], [29, 35], [34, 38]], 1.2),
  ...line("gold", [[19, 80], [19, 60], [22, 57], [22, 50]], 1),
  cut("gold", [[17, 48], [22, 53], [27, 48], [25, 36], [22, 31], [19, 36]]),
  cut("light", [[19, 46], [22, 49], [25, 46], [24, 39], [22, 36], [20, 39]]),
  ...line("rose", [[4, 7], [13, 12], [22, 10], [32, 16]], 1.6)
];

const front = [
  cut("velvet", [[-1, 80], [16, 80], [9, 46], [2, 38]]),
  cut("rose", [[18, 80], [33, 80], [31, 37], [26, 45]]),
  ...line("gold", [[16, 79], [18, 54]], 1.5),
  cut("light", [[12, 48], [18, 56], [24, 48], [21, 36], [17, 33], [14, 40]])
];

export default {
  id: "chroma-sail-velvet-matinee", name: "Velvet Matinee", palette, patches, front,
  surfaces: { metal: "#67475f" }
};
