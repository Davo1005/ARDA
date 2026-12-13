import { cut, line, oval } from "../five-seven/paper.js";

// The seahorse curls its tail around an empty pocket at the broad foot of the swept panel.
const palette = {
  "ground": "#31545d",
  "copper": "#e5a369",
  "light": "#f4d89b",
  "weed": "#87b29b",
  "foam": "#c6e1d2"
};

const patches = [
  cut("weed", [[-2, -1], [0, 18], [5, 27], [4, 37], [8, 28], [7, 20], [4, 14], [4, -1]]),
  cut("copper", [[12, 48], [8, 48], [6, 46], [1, 46], [3, 50], [7, 52], [9, 57], [12, 56], [13, 60], [15, 55], [17, 56], [17, 51], [19, 48], [17, 42], [13, 38], [12, 34], [14, 30], [14, 26], [11, 24], [8, 26], [9, 30], [8, 34], [8, 39]]),
  ...line("copper", [[13, 26], [14, 20], [12, 16], [8, 15], [5, 17], [6, 21], [9, 22], [11, 20]], 2.4),
  cut("light", [[9, 52], [12, 54], [14, 52], [12, 49]]),
  oval("ground", 10, 52.5, 0.85, 0.85),
  ...line("light", [[10, 38], [14, 40]], 1),
  ...line("light", [[10, 35], [13, 36]], 1),
  cut("weed", [[15, 43], [20, 48], [22, 45], [18, 39]]),
  oval("foam", 20, 60, 1.4, 1.4),
  oval("foam", 18, 66, 1, 1),
  oval("foam", 22, 72, 1.7, 1.7)
];

const front = [
  cut("copper", [[13, 52], [7, 49], [2, 49], [6, 54], [12, 57], [16, 61], [20, 57], [23, 49], [19, 39], [15, 33], [17, 26], [13, 24], [10, 31], [10, 39], [14, 45]]),
  ...line("copper", [[15, 27], [18, 21], [16, 15], [10, 14], [7, 19], [11, 22], [14, 20]], 2.4),
  oval("light", 13, 54, 1.8, 1.8),
  oval("ground", 13, 54, 0.65, 0.65),
  oval("foam", 23, 66, 2, 2)
];

export default {
  id: "chroma-fold-copper-seahorse", name: "Copper Seahorse", palette, patches, front,
  surfaces: { metal: "#47747a" }
};
