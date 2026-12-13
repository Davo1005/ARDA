import { cut, line, oval } from "../five-seven/paper.js";

// Three curled peppers hang at different heights from a tied kitchen string.
const palette = {
  "ground": "#ddd2ac",
  "cord": "#77765c",
  "green": "#61805b",
  "pepper": "#c95345",
  "shine": "#ef9661"
};

const patches = [
  ...line("cord", [[18, 81], [14, 65], [12, 51], [13, 33], [10, 11]], 1.3),
  ...line("green", [[14, 64], [10, 59], [7, 58]], 1.6),
  cut("pepper", [[6, 58], [10, 58], [12, 55], [11, 50], [8, 45], [3, 42], [4, 45], [6, 48], [5, 52]]),
  ...line("shine", [[8, 55], [9, 53], [7, 48]], 1),
  ...line("green", [[13, 50], [18, 47], [20, 43]], 1.5),
  cut("pepper", [[18, 44], [22, 45], [25, 41], [25, 36], [23, 32], [19, 29], [21, 34], [20, 37], [18, 39]]),
  ...line("shine", [[22, 41], [23, 38], [22, 35]], 0.9),
  ...line("green", [[13, 35], [9, 32], [8, 29]], 1.5),
  cut("pepper", [[6, 30], [10, 30], [12, 27], [11, 22], [9, 17], [5, 13], [6, 18], [5, 22], [5, 26]]),
  ...line("shine", [[9, 27], [10, 25], [8, 20]], 1),
  ...line("cord", [[10, 71], [19, 68], [13, 67]], 1.1)
];

const front = [
  ...line("cord", [[18, 80], [13, 55], [15, 34], [10, 11]], 1.5),
  ...line("green", [[13, 56], [9, 50]], 1.5),
  cut("pepper", [[7, 50], [13, 51], [16, 46], [14, 38], [9, 33], [5, 32], [8, 37], [8, 42]]),
  ...line("shine", [[12, 46], [12, 42], [10, 38]], 1.4),
  cut("pepper", [[16, 32], [22, 33], [25, 28], [23, 20], [19, 16], [20, 22]])
];

export default {
  id: "chroma-spire-drying-peppers", name: "Drying Peppers", palette, patches, front,
  surfaces: { metal: "#9b9b7c" }
};
