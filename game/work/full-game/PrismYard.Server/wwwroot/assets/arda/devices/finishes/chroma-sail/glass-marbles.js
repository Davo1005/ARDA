import { cut, line, oval } from "../five-seven/paper.js";

// A curved boardwalk channels three marbles of unequal size across the panel.
const palette = {
  "ground": "#223d46",
  "rail": "#86c1af",
  "coral": "#ff845d",
  "glass": "#70cde1",
  "light": "#fff5c8"
};

const patches = [
  ...line("rail", [[-2, 65], [12, 59], [25, 59], [29, 55], [28, 50], [21, 46], [4, 40], [1, 34], [5, 29], [20, 28], [30, 22]], 3.8),
  ...line("light", [[0, 66], [12, 61], [24, 61], [28, 59]], 0.9),
  ...line("coral", [[-2, 13], [10, 17], [18, 15], [30, 10], [34, 10]], 1.4),
  oval("coral", 20, 65, 6.5, 6.5, 18),
  oval("light", 18, 67, 1.8, 1.8),
  oval("glass", 24, 37, 5.5, 5.5, 18),
  ...line("light", [[20, 37], [21, 40], [24, 41]], 1.1),
  oval("rail", 9, 19, 3.4, 3.4, 14),
  oval("light", 8, 20, 1, 1),
  oval("coral", 27, 8, 2, 2)
];

const front = [
  ...line("rail", [[2, 71], [23, 62], [28, 57], [22, 51], [5, 44], [3, 38], [12, 33], [30, 30]], 3),
  oval("coral", 21, 68, 5, 6),
  oval("glass", 16, 42, 4, 5),
  oval("light", 15, 44, 1, 1)
];

export default {
  id: "chroma-sail-glass-marbles", name: "Glass Marbles", palette, patches, front,
  surfaces: { metal: "#355864" }
};
