import { cut, line, oval } from "../five-seven/paper.js";

// The pale fish bends around the metal ridge; five red scales lead into its sweeping tail.
const palette = {
  "ground": "#32636b",
  "ivory": "#fff2ce",
  "red": "#e9684b",
  "fin": "#eea15c",
  "blue": "#96d4d4"
};

const patches = [
  cut("blue", [[-1, 7], [6, 14], [17, 16], [27, 13], [33, 17], [33, 20], [25, 17], [15, 20], [4, 17], [-1, 11]]),
  cut("fin", [[18, 35], [11, 32], [9, 38], [15, 43]]),
  cut("ivory", [[19, 27], [16, 31], [16, 38], [18, 45], [23, 50], [27, 52], [29, 50], [28, 45], [24, 40], [21, 34], [22, 29]]),
  cut("red", [[18, 29], [16, 24], [10, 19], [13, 27], [9, 30], [16, 32]]),
  cut("red", [[18, 39], [20, 43], [24, 46], [24, 42], [21, 38]]),
  cut("fin", [[20, 36], [25, 34], [27, 37], [22, 40]]),
  oval("red", 26, 48, 2.2, 2),
  oval("ivory", 27.4, 50, 0.9, 0.9),
  oval("ground", 27.6, 50, 0.45, 0.45),
  ...line("blue", [[5, 56], [9, 60], [15, 62], [21, 61]], 1.1),
  ...line("blue", [[24, 56], [29, 57], [34, 60]], 1),
  oval("ivory", 29, 62, 1.3, 1.3),
  oval("blue", 26, 67, 1, 1)
];

const front = [
  cut("ivory", [[12, 24], [10, 33], [13, 45], [22, 55], [25, 54], [23, 43], [17, 35], [17, 26]]),
  cut("red", [[12, 25], [5, 17], [8, 26], [5, 32], [14, 29]]),
  cut("fin", [[15, 43], [10, 44], [9, 39], [13, 35]]),
  oval("red", 20, 48, 3, 3),
  ...line("blue", [[0, 16], [9, 19], [21, 17], [32, 23]], 1.3)
];

export default {
  id: "chroma-sail-ribbon-carp", name: "Ribbon Carp", palette, patches, front,
  surfaces: { metal: "#45787b" }
};
