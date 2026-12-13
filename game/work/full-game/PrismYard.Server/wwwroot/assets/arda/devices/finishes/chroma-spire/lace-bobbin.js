import { cut, line, oval } from "../five-seven/paper.js";

// An ivory bobbin feeds a loose loop past alternating plum thread wraps.
const palette = {
  "ground": "#544158",
  "thread": "#e4a59d",
  "wood": "#e4c17c",
  "lace": "#f9ead2",
  "shade": "#936474"
};

const patches = [
  cut("wood", [[4, 29], [6, 27], [5, 19], [3, 17], [3, 14], [16, 14], [16, 18], [13, 20], [13, 28], [16, 30], [16, 32], [3, 32], [3, 30]]),
  cut("thread", [[5, 21], [13, 22], [13, 28], [5, 27]]),
  ...line("shade", [[5, 24], [13, 26]], 0.9),
  ...line("lace", [[5, 22], [13, 24]], 1.1),
  ...line("lace", [[6, 29], [3, 36], [4, 43], [10, 47], [15, 46], [17, 41], [14, 37], [10, 38], [8, 43], [11, 52], [18, 58], [19, 65]], 1.4),
  ...line("thread", [[18, 57], [23, 62], [22, 68], [17, 72]], 1.1),
  oval("wood", 7, 56, 2, 2),
  oval("lace", 4, 52, 0.8, 0.8),
  cut("shade", [[17, 10], [23, 8], [31, 12], [34, 17], [29, 15], [24, 12], [18, 13]])
];

const front = [
  cut("wood", [[5, 25], [9, 23], [9, 18], [5, 16], [5, 13], [26, 13], [26, 16], [22, 18], [22, 24], [26, 27], [26, 30], [5, 30]]),
  cut("thread", [[9, 19], [22, 20], [22, 24], [9, 23]]),
  ...line("lace", [[13, 29], [6, 38], [8, 47], [16, 50], [23, 46], [22, 40], [16, 39], [13, 43], [14, 54], [21, 64]], 1.6)
];

export default {
  id: "chroma-spire-lace-bobbin", name: "Lace Bobbin", palette, patches, front,
  surfaces: { metal: "#8c6872" }
};
