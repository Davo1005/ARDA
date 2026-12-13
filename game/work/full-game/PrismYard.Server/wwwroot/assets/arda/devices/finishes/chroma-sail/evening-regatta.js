import { cut, line, oval } from "../five-seven/paper.js";

// Two linen sails cross the warm evening disc above successive cuts of water.
const palette = {
  "ground": "#29445d",
  "sun": "#ff9359",
  "linen": "#fff0c9",
  "red": "#e76549",
  "sea": "#4da6a7",
  "glint": "#abdfcd"
};

const patches = [
  oval("sun", 22, 58, 7, 7, 20),
  cut("sea", [[-2, 21], [8, 25], [20, 23], [34, 28], [34, -2], [-2, -2]]),
  cut("red", [[14, 31], [24, 58], [24, 32]]),
  cut("linen", [[25, 55], [25, 31], [32, 29]]),
  cut("linen", [[3, 24], [10, 41], [10, 26]]),
  cut("sun", [[12, 39], [12, 25], [17, 24]]),
  cut("red", [[2, 24], [17, 24], [13, 20], [7, 20]]),
  cut("glint", [[13, 30], [33, 28], [29, 24], [20, 25]]),
  ...line("glint", [[-2, 15], [8, 18], [16, 16], [26, 20], [34, 18]], 1.4),
  ...line("linen", [[6, 8], [14, 10], [22, 9]], 0.9),
  ...line("glint", [[18, 5], [26, 7], [34, 6]], 1)
];

const front = [
  oval("sun", 16, 63, 6, 7),
  cut("linen", [[4, 33], [18, 57], [18, 33]]),
  cut("red", [[19, 52], [20, 33], [30, 31]]),
  ...line("sea", [[0, 21], [10, 23], [21, 20], [32, 23]], 2),
  ...line("glint", [[0, 16], [9, 18], [20, 15], [32, 18]], 1)
];

export default {
  id: "chroma-sail-evening-regatta", name: "Evening Regatta", palette, patches, front,
  surfaces: { metal: "#3f626e" }
};
