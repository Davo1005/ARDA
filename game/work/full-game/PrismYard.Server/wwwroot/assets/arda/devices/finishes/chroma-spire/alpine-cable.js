import { cut, line, oval } from "../five-seven/paper.js";

// A tiny vermilion cable car hangs between twin diagonals over a fir-green valley.
const palette = {
  "ground": "#e4d9b8",
  "pine": "#427c71",
  "peak": "#89a9a0",
  "rail": "#364958",
  "cabin": "#db6345"
};

const patches = [
  cut("peak", [[-2, 22], [8, 39], [15, 29], [22, 43], [33, 33], [33, 0], [-2, 0]]),
  cut("pine", [[-1, 10], [5, 21], [12, 18], [20, 29], [26, 23], [34, 28], [34, 0], [-1, 0]]),
  ...line("rail", [[0, 57], [32, 72]], 1),
  ...line("rail", [[-1, 53], [32, 68]], 0.75),
  oval("rail", 11, 61.8, 1.2, 1.2),
  ...line("rail", [[11, 61], [11, 54], [9, 51]], 1.5),
  cut("cabin", [[3, 49], [5, 52], [13, 52], [16, 49], [15, 39], [12, 37], [5, 37], [3, 40]]),
  cut("rail", [[4, 48], [7, 50], [9, 50], [9, 45], [4, 44]]),
  cut("rail", [[10, 50], [13, 50], [15, 48], [14, 45], [10, 45]]),
  ...line("ground", [[5, 41], [13, 42]], 1),
  cut("pine", [[3, 22], [5, 29], [6, 24], [8, 25], [6, 20]]),
  cut("ground", [[20, 39], [22, 43], [25, 40], [23, 40]])
];

const front = [
  ...line("rail", [[0, 56], [32, 69]], 1.4),
  ...line("rail", [[17, 63], [16, 54]], 1.5),
  cut("cabin", [[8, 52], [23, 52], [25, 49], [23, 38], [9, 37], [7, 40]]),
  cut("ground", [[10, 49], [14, 49], [14, 44], [10, 44]]),
  cut("ground", [[17, 49], [21, 49], [21, 44], [17, 44]]),
  cut("pine", [[-1, 19], [9, 27], [18, 19], [27, 31], [34, 22], [34, 0], [-1, 0]])
];

export default {
  id: "chroma-spire-alpine-cable", name: "Alpine Cable", palette, patches, front,
  surfaces: { metal: "#71918a" }
};
