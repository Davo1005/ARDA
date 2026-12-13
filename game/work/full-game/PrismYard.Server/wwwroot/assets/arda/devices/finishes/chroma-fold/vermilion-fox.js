import { cut, line, oval } from "../five-seven/paper.js";

// A fox sits low in the curve with its white-tipped tail folded around its feet.
const palette = {
  "ground": "#d7d7ad",
  "russet": "#c95d42",
  "cream": "#fff0cb",
  "fur": "#de9261",
  "pine": "#527c66"
};

const patches = [
  cut("pine", [[-2, 11], [6, 17], [16, 17], [26, 23], [33, 22], [34, 17], [20, 14], [11, 12], [2, 8]]),
  cut("russet", [[7, 16], [6, 25], [8, 33], [12, 38], [15, 36], [16, 31], [14, 24], [14, 17]]),
  cut("fur", [[10, 38], [6, 41], [5, 53], [11, 48], [15, 49], [20, 55], [19, 43], [15, 38]]),
  cut("russet", [[7, 48], [7, 51], [10, 48]]),
  cut("russet", [[16, 48], [18, 52], [18, 47]]),
  cut("cream", [[6, 44], [10, 43], [13, 40], [18, 44], [16, 39], [13, 36], [9, 39]]),
  oval("pine", 10, 45, 1, 0.7),
  oval("pine", 16.5, 45, 1, 0.7),
  cut("pine", [[12, 40], [14, 40], [13, 38.5]]),
  cut("fur", [[9, 16], [15, 13], [21, 16], [25, 23], [23, 32], [21, 26], [17, 22], [11, 22]]),
  cut("cream", [[21, 26], [23, 32], [24, 30], [25, 23], [22, 21]]),
  oval("cream", 14, 64, 3.5, 3.5)
];

const front = [
  cut("russet", [[5, 47], [4, 60], [12, 54], [20, 54], [28, 61], [27, 46], [19, 37], [13, 36]]),
  cut("cream", [[5, 48], [12, 47], [16, 42], [25, 48], [23, 41], [16, 35], [9, 40]]),
  oval("pine", 11, 49, 1.2, 1),
  oval("pine", 21, 49, 1.2, 1),
  cut("pine", [[14, 42], [18, 42], [16, 39]]),
  ...line("fur", [[2, 20], [11, 15], [22, 16], [30, 23]], 2)
];

export default {
  id: "chroma-fold-vermilion-fox", name: "Vermilion Fox", palette, patches, front,
  surfaces: { metal: "#9d9b79" }
};
