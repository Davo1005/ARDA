import { cut, line, oval } from "../five-seven/paper.js";

// Thin irregular metallic seams separate glazed blocks and a single dark pottery stamp.
const palette = {
  "ground": "#36676b",
  "clay": "#b98a72",
  "glaze": "#9fc0ae",
  "gold": "#f4c679",
  "seal": "#814f53"
};

const patches = [
  cut("glaze", [[-1, 31], [8, 37], [14, 34], [19, 44], [17, 53], [23, 63], [16, 82], [-1, 82]]),
  cut("clay", [[16, 0], [15, 16], [19, 24], [16, 32], [24, 43], [33, 40], [34, 0]]),
  ...line("gold", [[-1, 31], [8, 37], [14, 34], [19, 44], [17, 53], [23, 63], [16, 82]], 1.3),
  ...line("gold", [[16, 0], [15, 16], [19, 24], [16, 32], [24, 43], [33, 40]], 1),
  ...line("gold", [[15, 35], [12, 44], [6, 48], [5, 60]], 0.85),
  ...line("gold", [[21, 60], [27, 56], [32, 57]], 0.8),
  cut("seal", [[4, 13], [12, 15], [13, 23], [5, 22]]),
  ...line("gold", [[6, 16], [8, 20], [9, 17], [11, 21]], 0.85),
  cut("clay", [[1, 72], [6, 69], [10, 71], [7, 74]])
];

const front = [
  cut("glaze", [[-1, 22], [8, 31], [17, 30], [14, 42], [21, 53], [15, 66], [19, 81], [-1, 81]]),
  ...line("gold", [[-1, 22], [8, 31], [17, 30], [14, 42], [21, 53], [15, 66], [19, 81]], 1.5),
  ...line("gold", [[15, 41], [23, 40], [31, 46]], 1),
  cut("seal", [[18, 10], [27, 12], [27, 20], [19, 18]])
];

export default {
  id: "chroma-fold-raku-seam", name: "Raku Seam", palette, patches, front,
  surfaces: { metal: "#60817a" }
};
