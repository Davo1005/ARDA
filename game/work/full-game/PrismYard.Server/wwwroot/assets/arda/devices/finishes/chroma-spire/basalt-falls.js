import { cut, line, oval } from "../five-seven/paper.js";

// A blue cataract breaks into offset pools between dark basalt columns.
const palette = {
  "ground": "#263946",
  "rock": "#566272",
  "spray": "#e3edda",
  "water": "#6cc5ca",
  "pool": "#488baf"
};

const patches = [
  cut("rock", [[0, 6], [0, 59], [5, 65], [7, 62], [6, 12]]),
  cut("rock", [[20, 27], [22, 69], [27, 74], [29, 69], [27, 28]]),
  cut("water", [[4, 68], [16, 65], [19, 68], [16, 56], [13, 53], [12, 40], [9, 34], [5, 34], [9, 44], [9, 57]]),
  cut("spray", [[7, 66], [11, 64], [13, 65], [12, 55], [10, 51], [10, 60]]),
  cut("pool", [[-1, 33], [7, 36], [16, 36], [20, 33], [12, 29], [3, 29]]),
  cut("water", [[14, 30], [21, 32], [19, 24], [15, 21], [14, 15], [10, 12], [9, 14], [12, 21]]),
  cut("spray", [[13, 29], [16, 31], [15, 26], [12, 22]]),
  cut("pool", [[1, 10], [11, 14], [22, 13], [29, 16], [33, 13], [22, 9], [9, 8]]),
  ...line("spray", [[4, 33], [10, 34], [15, 33]], 0.9),
  ...line("water", [[6, 6], [14, 7], [21, 6]], 1.2)
];

const front = [
  cut("water", [[1, 66], [30, 72], [22, 57], [20, 45], [13, 35], [6, 37], [12, 52]]),
  cut("spray", [[5, 66], [13, 65], [15, 61], [13, 53], [12, 60]]),
  cut("pool", [[1, 31], [11, 36], [25, 35], [32, 32], [19, 28], [4, 28]]),
  ...line("spray", [[7, 32], [17, 33], [26, 32]], 1.2)
];

export default {
  id: "chroma-spire-basalt-falls", name: "Basalt Falls", palette, patches, front,
  surfaces: { metal: "#43596b" }
};
