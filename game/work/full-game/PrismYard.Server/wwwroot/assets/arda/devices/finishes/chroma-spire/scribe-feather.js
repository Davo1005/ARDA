import { cut, line, oval } from "../five-seven/paper.js";

// A pale quill climbs in a backward curve above a pool of blue ink.
const palette = {
  "ground": "#efe1bd",
  "ink": "#344856",
  "vane": "#65a59d",
  "straw": "#df9e54",
  "pool": "#667f9a"
};

const patches = [
  oval("pool", 8, 12, 6, 2),
  cut("ink", [[4, 13], [4, 17], [6, 19], [6, 22], [12, 22], [12, 19], [14, 17], [13, 13]]),
  ...line("straw", [[9, 21], [11, 33], [14, 43], [16, 57], [17, 67]], 1.3),
  cut("vane", [[10, 31], [7, 40], [7, 51], [10, 61], [17, 70], [18, 65], [17, 53], [15, 43]]),
  cut("ink", [[10, 36], [11, 48], [15, 62], [17, 66], [14, 50]]),
  cut("ground", [[8, 42], [12, 47], [8, 45]]),
  cut("ground", [[8, 50], [13, 55], [9, 53]]),
  cut("ground", [[15, 51], [18, 58], [17, 53]]),
  cut("straw", [[18, 14], [24, 15], [27, 18], [30, 17], [26, 13]]),
  oval("ink", 2, 9, 1, 1)
];

const front = [
  ...line("straw", [[6, 14], [12, 35], [18, 56], [21, 72]], 1.6),
  cut("vane", [[11, 33], [7, 42], [8, 54], [14, 65], [23, 75], [23, 66], [20, 54], [15, 39]]),
  ...line("ink", [[10, 45], [15, 51], [19, 61]], 1.4),
  cut("ground", [[8, 55], [15, 60], [10, 58]]),
  oval("pool", 6, 10, 5, 2)
];

export default {
  id: "chroma-spire-scribe-feather", name: "Scribe Feather", palette, patches, front,
  surfaces: { metal: "#a29d88" }
};
