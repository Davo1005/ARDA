import { cut, line, oval } from "../five-seven/paper.js";

// Alternating crystalline fronds rise from a slanted silver stem.
const palette = {
  "ground": "#304760",
  "frost": "#e9f8e9",
  "jade": "#88c9bd",
  "violet": "#9b9cc8",
  "blue": "#506d93"
};

const patches = [
  cut("blue", [[4, -2], [8, 13], [16, 24], [18, 39], [28, 51], [33, 64], [33, 50], [25, 37], [23, 23], [13, 10], [11, -2]]),
  ...line("frost", [[2, 1], [9, 14], [16, 25], [20, 40], [22, 51], [21, 66]], 1.8),
  cut("jade", [[9, 13], [1, 16], [-1, 27], [5, 23], [11, 17]]),
  cut("violet", [[13, 21], [20, 19], [30, 25], [22, 26], [16, 25]]),
  cut("frost", [[17, 31], [9, 35], [4, 46], [13, 41], [18, 35]]),
  cut("jade", [[19, 37], [24, 37], [31, 46], [25, 44], [20, 42]]),
  cut("jade", [[21, 46], [13, 51], [11, 61], [16, 57], [22, 51]]),
  cut("frost", [[22, 52], [26, 55], [29, 63], [24, 60], [21, 58]]),
  cut("violet", [[21, 64], [17, 69], [18, 76], [22, 71]]),
  oval("frost", 29, 15, 1, 1),
  oval("frost", 6, 55, 0.8, 0.8)
];

const front = [
  ...line("frost", [[6, 0], [13, 25], [17, 46], [20, 75]], 2),
  cut("jade", [[13, 26], [4, 32], [3, 43], [12, 36], [15, 30]]),
  cut("violet", [[16, 43], [25, 48], [29, 60], [21, 54], [17, 49]]),
  cut("frost", [[19, 60], [12, 64], [12, 71], [18, 68]])
];

export default {
  id: "chroma-sail-ice-fern", name: "Ice Fern", palette, patches, front,
  surfaces: { metal: "#5a7990" }
};
