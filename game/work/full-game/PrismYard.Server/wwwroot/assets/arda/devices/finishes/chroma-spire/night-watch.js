import { cut, line, oval } from "../five-seven/paper.js";

// A barn owl peers through a pale heart-shaped facial disc above two rows of flight feathers.
const palette = {
  "ground": "#303f56",
  "chest": "#c88b5e",
  "mask": "#f2dfb7",
  "eye": "#343243",
  "feather": "#849399"
};

const patches = [
  cut("feather", [[-1, 7], [6, 12], [14, 12], [23, 17], [31, 18], [33, 15], [15, 8], [4, 7], [-1, 3]]),
  cut("chest", [[3, 25], [3, 43], [7, 50], [12, 51], [17, 47], [20, 39], [18, 26], [13, 18], [8, 17]]),
  cut("mask", [[2, 46], [3, 51], [7, 54], [10, 53], [12, 51], [15, 53], [19, 52], [20, 48], [16, 43], [11, 39], [6, 42]]),
  oval("eye", 7, 48, 1.8, 2),
  oval("eye", 15, 48, 1.7, 2),
  cut("chest", [[9, 46], [12, 46], [10, 42]]),
  cut("feather", [[4, 37], [9, 33], [8, 25], [4, 29]]),
  cut("mask", [[10, 35], [12, 32], [14, 35], [13, 30], [11, 29]]),
  cut("mask", [[13, 25], [15, 23], [16, 26], [16, 21], [14, 20]]),
  ...line("chest", [[7, 18], [6, 13], [4, 12]], 1.3),
  ...line("chest", [[12, 18], [11, 13], [9, 12]], 1.3),
  oval("mask", 23, 65, 1.3, 1.3),
  oval("mask", 15, 71, 0.75, 0.75)
];

const front = [
  cut("mask", [[5, 53], [9, 58], [15, 56], [17, 53], [21, 56], [27, 53], [26, 46], [16, 35], [6, 46]]),
  oval("eye", 11, 49, 2.3, 2.8),
  oval("eye", 21, 49, 2.3, 2.8),
  cut("chest", [[14, 47], [18, 47], [16, 40]]),
  ...line("feather", [[2, 25], [12, 21], [22, 22], [32, 28]], 2)
];

export default {
  id: "chroma-spire-night-watch", name: "Night Watch", palette, patches, front,
  surfaces: { metal: "#566472" }
};
