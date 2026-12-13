import { cut, line, oval } from "../five-seven/paper.js";

// A folded white wing and long dark legs cross the open right flank; reeds catch the lower edge.
const palette = {
  "ground": "#36545b",
  "feather": "#f7efda",
  "shade": "#b1cfc8",
  "reed": "#d7a64d",
  "ink": "#273b48"
};

const patches = [
  cut("shade", [[-1, 0], [0, 18], [9, 26], [15, 24], [32, 36], [33, 0]]),
  ...line("ink", [[21, 30], [22, 17], [17, 8]], 1.4),
  ...line("ink", [[24, 31], [26, 18], [24, 9]], 1.2),
  cut("feather", [[8, 39], [14, 34], [23, 32], [27, 36], [25, 40], [19, 42], [13, 47]]),
  cut("shade", [[9, 40], [16, 36], [22, 35], [18, 39], [13, 43]]),
  ...line("feather", [[24, 36], [27, 43], [23, 50], [25, 55]], 2.8),
  oval("feather", 25.5, 55, 3.6, 2.3),
  cut("reed", [[27, 56], [34, 55], [28, 54]]),
  oval("ink", 26.4, 55.8, 0.65, 0.65),
  ...line("reed", [[2, 1], [5, 14], [4, 22]], 1.1),
  ...line("reed", [[5, 5], [10, 17], [10, 25]], 1.3),
  oval("reed", 10.2, 24, 1, 3),
  oval("reed", 4, 21, 1, 3)
];

const front = [
  ...line("reed", [[5, 0], [11, 30], [10, 52]], 1.6),
  oval("feather", 11, 53, 2.2, 8),
  ...line("shade", [[13, 13], [24, 39], [24, 63]], 1.4),
  oval("reed", 24, 62, 2, 7)
];

export default {
  id: "chroma-sail-salt-heron", name: "Salt Heron", palette, patches, front,
  surfaces: { metal: "#566d6b" }
};
