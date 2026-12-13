import { cut, line, oval } from "../five-seven/paper.js";

// A small ochre chalet holds a clock dial above a long oscillating pear-shaped weight.
const palette = {
  "ground": "#35535c",
  "timber": "#ba7855",
  "roof": "#7e5559",
  "face": "#f3d69a",
  "brass": "#e7ac64"
};

const patches = [
  cut("timber", [[3, 45], [11, 53], [19, 47], [17, 34], [5, 34]]),
  cut("roof", [[1, 46], [10, 57], [13, 56], [22, 47], [20, 44], [12, 51], [4, 43]]),
  oval("face", 11, 42, 4.3, 4.3, 16),
  ...line("roof", [[11, 45], [11, 42], [14, 41]], 1),
  cut("face", [[9, 49], [11, 51], [13, 49], [13, 47], [9, 47]]),
  ...line("brass", [[8, 34], [8, 18]], 1),
  ...line("brass", [[14, 34], [14, 24]], 1),
  oval("brass", 8, 15.5, 2, 3.3),
  oval("timber", 14, 22, 1.7, 2.7),
  ...line("face", [[2, 15], [5, 12], [9, 11], [12, 12]], 0.8),
  cut("roof", [[16, 53], [16, 59], [18, 59], [18, 51]]),
  cut("brass", [[12, 67], [14, 70], [15, 67], [18, 65], [15, 65], [13, 63]])
];

const front = [
  cut("timber", [[4, 45], [15, 56], [27, 46], [24, 34], [7, 34]]),
  cut("roof", [[2, 45], [14, 60], [18, 59], [30, 46], [27, 43], [16, 53], [5, 42]]),
  oval("face", 15, 43, 5, 5, 16),
  ...line("roof", [[15, 47], [15, 43], [18, 41]], 1.3),
  ...line("brass", [[14, 34], [12, 18]], 1.5),
  oval("brass", 12, 15, 2.7, 4)
];

export default {
  id: "chroma-fold-cuckoo-clock", name: "Cuckoo Clock", palette, patches, front,
  surfaces: { metal: "#6b7c79" }
};
