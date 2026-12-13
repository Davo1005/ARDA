import { cut, line, oval } from "../five-seven/paper.js";

// A cream folded bird reaches across a dusk field, with one raised wing and a red folded tip.
const palette = {
  "ground": "#5b587b",
  "pearl": "#f1e8ce",
  "shadow": "#a5b7c4",
  "red": "#dc796a",
  "dusk": "#797a9a"
};

const patches = [
  cut("dusk", [[-1, 14], [8, 20], [14, 21], [24, 15], [34, 20], [34, 15], [24, 11], [15, 17], [8, 16], [-1, 10]]),
  cut("pearl", [[1, 35], [11, 38], [7, 54], [18, 43], [28, 52], [23, 41], [17, 35], [10, 32]]),
  cut("shadow", [[7, 54], [14, 44], [17, 38], [11, 38]]),
  cut("red", [[18, 43], [28, 52], [23, 45]]),
  cut("pearl", [[10, 33], [7, 38], [4, 48], [1, 47], [4, 51], [7, 50], [12, 40], [16, 36]]),
  cut("shadow", [[13, 39], [22, 42], [17, 35], [10, 32]]),
  ...line("pearl", [[15, 25], [20, 24], [24, 25]], 0.9),
  cut("red", [[10, 64], [12, 67], [15, 66], [13, 64], [12, 61]]),
  oval("pearl", 20, 70, 1.2, 1.2)
];

const front = [
  cut("pearl", [[1, 36], [12, 39], [8, 58], [18, 47], [31, 55], [25, 42], [18, 35], [9, 31]]),
  cut("shadow", [[8, 57], [15, 46], [18, 39], [12, 39]]),
  cut("red", [[20, 47], [31, 55], [27, 48]]),
  cut("pearl", [[10, 35], [5, 46], [2, 46], [5, 51], [8, 50], [14, 39]]),
  ...line("dusk", [[-1, 18], [9, 24], [20, 21], [33, 27]], 1.7)
];

export default {
  id: "chroma-fold-paper-crane", name: "Paper Crane", palette, patches, front,
  surfaces: { metal: "#7d8296" }
};
