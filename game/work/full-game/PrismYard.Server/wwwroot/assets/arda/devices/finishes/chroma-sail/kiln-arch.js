import { cut, line, oval } from "../five-seven/paper.js";

// Stacked fired tiles form an open terracotta arcade around a dark doorway.
const palette = {
  "ground": "#cf805c",
  "brick": "#9f4e47",
  "sand": "#f4cb94",
  "door": "#384e58",
  "glaze": "#80aa9c"
};

const patches = [
  cut("sand", [[6, 11], [6, 42], [10, 51], [17, 56], [24, 54], [30, 46], [30, 11]]),
  cut("door", [[11, 11], [11, 40], [14, 46], [19, 50], [24, 46], [26, 40], [26, 11]]),
  ...line("brick", [[6, 36], [11, 36]], 1.6),
  ...line("brick", [[7, 45], [12, 43]], 1.4),
  ...line("brick", [[11, 52], [15, 47]], 1.4),
  ...line("brick", [[19, 55], [19, 50]], 1.5),
  ...line("brick", [[26, 51], [23, 47]], 1.3),
  ...line("brick", [[28, 45], [25, 42]], 1.5),
  ...line("brick", [[26, 32], [32, 32]], 1.5),
  cut("glaze", [[-1, 11], [33, 11], [33, 7], [-1, 7]]),
  cut("brick", [[2, 6], [22, 6], [22, 3], [2, 3]]),
  ...line("glaze", [[2, 65], [10, 61], [18, 64], [26, 61], [33, 65]], 2)
];

const front = [
  cut("sand", [[3, 13], [3, 43], [9, 54], [16, 58], [25, 54], [30, 43], [30, 13]]),
  cut("door", [[11, 13], [11, 42], [16, 48], [22, 41], [22, 13]]),
  ...line("brick", [[16, 57], [16, 49]], 2),
  ...line("brick", [[5, 45], [12, 41]], 2),
  ...line("glaze", [[0, 9], [32, 9]], 3)
];

export default {
  id: "chroma-sail-kiln-arch", name: "Kiln Arch", palette, patches, front,
  surfaces: { metal: "#a86a52" }
};
