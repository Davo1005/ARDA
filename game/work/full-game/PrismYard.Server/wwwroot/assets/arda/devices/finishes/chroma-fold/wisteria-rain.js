import { cut, line, oval } from "../five-seven/paper.js";

// Three loose flower clusters hang at unequal heights beneath an angular arching vine.
const palette = {
  "ground": "#e4dfc7",
  "vine": "#567b66",
  "leaf": "#88a87d",
  "violet": "#8376aa",
  "petal": "#b498c5"
};

const patches = [
  ...line("vine", [[-1, 48], [5, 54], [12, 63], [18, 65], [26, 72], [33, 70]], 2.2),
  ...line("vine", [[9, 59], [8, 48], [10, 34]], 0.9),
  ...line("vine", [[17, 65], [18, 54], [18, 46]], 0.9),
  cut("leaf", [[12, 62], [6, 67], [5, 73], [11, 69], [15, 64]]),
  cut("leaf", [[21, 68], [26, 63], [31, 64], [28, 68]]),
  oval("violet", 8, 51, 3.9, 4.1),
  oval("petal", 11, 48, 3.4, 3.9),
  oval("violet", 7.5, 44, 3.2, 3.8),
  oval("petal", 10, 40, 2.6, 3.2),
  oval("violet", 9.4, 35.5, 1.7, 2.7),
  oval("petal", 17, 57, 3.4, 3.8),
  oval("violet", 20, 54, 2.8, 3.2),
  oval("petal", 18, 50, 2.3, 3.2),
  oval("violet", 18, 46, 1.45, 2.3),
  cut("leaf", [[2, 16], [6, 20], [12, 20], [9, 16], [4, 14]]),
  oval("petal", 14, 25, 1.8, 2.5)
];

const front = [
  ...line("vine", [[0, 59], [10, 68], [21, 70], [33, 64]], 2),
  ...line("vine", [[12, 67], [13, 51], [15, 36]], 1.1),
  oval("violet", 11, 55, 4.5, 5),
  oval("petal", 16, 51, 4.1, 4.7),
  oval("violet", 12, 46, 3.8, 4.5),
  oval("petal", 15, 41, 3, 3.8),
  oval("violet", 14, 36, 1.9, 3)
];

export default {
  id: "chroma-fold-wisteria-rain", name: "Wisteria Rain", palette, patches, front,
  surfaces: { metal: "#a1a58f" }
};
