import { cut, line, oval } from "../five-seven/paper.js";

// Drooping indigo cups hang to the left of a rising spring stem under three small pollen dabs.
const palette = {
  "ground": "#e2daba",
  "stem": "#539384",
  "petal": "#585f9f",
  "fold": "#9399d4",
  "sun": "#f1b45a"
};

const patches = [
  ...line("stem", [[18, -1], [12, 16], [13, 32], [11, 49], [17, 66], [20, 77]], 1.8),
  ...line("stem", [[13, 35], [9, 40], [5, 39]], 1.3),
  cut("petal", [[3, 39], [7, 39], [9, 36], [9, 30], [12, 26], [8, 27], [6, 25], [4, 28], [1, 27], [3, 33]]),
  cut("fold", [[4, 38], [6, 37], [6, 30], [4, 28]]),
  ...line("stem", [[13, 54], [9, 58], [6, 56]], 1.2),
  cut("petal", [[4, 56], [8, 57], [10, 54], [9, 50], [11, 47], [8, 48], [6, 46], [4, 49], [2, 49], [4, 52]]),
  cut("fold", [[5, 55], [7, 55], [7, 51], [5, 49]]),
  cut("stem", [[12, 22], [18, 25], [23, 34], [18, 32], [12, 27]]),
  cut("stem", [[14, 60], [11, 65], [11, 73], [15, 69], [16, 64]]),
  oval("sun", 8, 24, 0.9, 1),
  oval("sun", 5, 22, 0.8, 0.9),
  oval("sun", 11, 26, 0.65, 0.7)
];

const front = [
  ...line("stem", [[5, 0], [11, 32], [18, 66], [22, 78]], 2),
  cut("petal", [[13, 56], [18, 57], [22, 54], [22, 47], [25, 44], [20, 45], [18, 42], [15, 46], [12, 45], [14, 50]]),
  cut("fold", [[15, 55], [18, 55], [18, 49], [16, 46]]),
  oval("sun", 18, 39, 1.5, 2)
];

export default {
  id: "chroma-spire-bluebell-hour", name: "Bluebell Hour", palette, patches, front,
  surfaces: { metal: "#9bb7ac" }
};
