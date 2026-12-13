import { cut, line, oval } from "../five-seven/paper.js";

// A steam curl and three pale score marks sit above a loaf on a blue bakery sill.
const palette = {
  "ground": "#405367",
  "crust": "#cd844d",
  "crumb": "#f7cf88",
  "flour": "#fbe6bb",
  "tile": "#80a9ad"
};

const patches = [
  cut("tile", [[-1, 18], [33, 18], [33, 14], [-1, 14]]),
  cut("crust", [[2, 19], [2, 23], [6, 30], [13, 33], [22, 32], [29, 27], [31, 22], [29, 19]]),
  cut("crumb", [[3, 23], [6, 28], [13, 31], [21, 31], [26, 28], [21, 29], [15, 28], [9, 28]]),
  ...line("flour", [[8, 25], [11, 29]], 1.7),
  ...line("flour", [[14, 25], [17, 30]], 1.6),
  ...line("flour", [[20, 24], [23, 28]], 1.5),
  ...line("flour", [[9, 36], [6, 41], [7, 45], [12, 48], [13, 52], [10, 56]], 1.1),
  ...line("tile", [[16, 37], [15, 42], [20, 46], [21, 51], [17, 58], [18, 63]], 1.4),
  cut("tile", [[8, 67], [10, 69], [12, 67], [10, 65]]),
  oval("crumb", 11, 11, 1, 0.75),
  oval("crumb", 22, 12, 1.5, 0.8)
];

const front = [
  cut("crust", [[0, 21], [3, 30], [10, 36], [22, 36], [30, 30], [33, 23], [29, 20]]),
  ...line("flour", [[6, 26], [11, 32]], 2),
  ...line("flour", [[15, 26], [20, 33]], 2),
  ...line("tile", [[10, 41], [8, 47], [14, 53], [15, 59], [11, 65]], 1.7),
  cut("tile", [[-1, 19], [34, 19], [34, 15], [-1, 15]])
];

export default {
  id: "chroma-fold-bread-window", name: "Bread Window", palette, patches, front,
  surfaces: { metal: "#637884" }
};
