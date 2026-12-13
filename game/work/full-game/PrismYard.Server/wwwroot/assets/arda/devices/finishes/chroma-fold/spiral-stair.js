import { cut, line, oval } from "../five-seven/paper.js";

// Wedge-shaped steps rotate around a dark upright, with warmer risers where they turn into light.
const palette = {
  "ground": "#e5c9a4",
  "rail": "#304851",
  "tread": "#6aa9a1",
  "riser": "#cc795f",
  "light": "#f6e5b8"
};

const patches = [
  ...line("rail", [[15, 10], [14, 68]], 1.6),
  cut("tread", [[14, 18], [28, 15], [25, 21], [14, 22]]),
  cut("riser", [[14, 18], [28, 15], [27, 12], [14, 16]]),
  cut("light", [[14, 25], [23, 25], [27, 29], [14, 29]]),
  cut("riser", [[14, 25], [23, 25], [24, 23], [14, 23]]),
  cut("tread", [[14, 32], [7, 34], [3, 40], [14, 36]]),
  cut("riser", [[4, 38], [14, 34], [14, 31], [7, 34]]),
  cut("light", [[14, 41], [2, 45], [4, 49], [14, 45]]),
  cut("riser", [[2, 45], [14, 41], [14, 39], [2, 43]]),
  cut("tread", [[14, 50], [7, 55], [10, 58], [14, 54]]),
  cut("light", [[14, 58], [23, 61], [25, 65], [14, 62]]),
  ...line("rail", [[29, 19], [29, 26], [23, 31], [9, 35], [2, 43], [3, 50], [10, 56]], 1.1)
];

const front = [
  ...line("rail", [[16, 10], [16, 71]], 2),
  cut("tread", [[16, 20], [29, 17], [27, 23], [16, 25]]),
  cut("riser", [[16, 30], [25, 30], [30, 35], [16, 34]]),
  cut("light", [[16, 41], [5, 43], [2, 48], [16, 45]]),
  cut("tread", [[16, 52], [5, 57], [7, 60], [16, 56]]),
  cut("light", [[16, 63], [25, 65], [28, 70], [16, 67]])
];

export default {
  id: "chroma-fold-spiral-stair", name: "Spiral Stair", palette, patches, front,
  surfaces: { metal: "#9c9a86" }
};
