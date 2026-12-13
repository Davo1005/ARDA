import { cut, line, oval } from "../five-seven/paper.js";

// A hanging faceted stone is suspended from fine angular links, with a tiny reflection below.
const palette = {
  "ground": "#433551",
  "lilac": "#b495cc",
  "teal": "#65bdba",
  "amber": "#edbf81",
  "glint": "#f7ebd1"
};

const patches = [
  ...line("amber", [[0, 78], [6, 69], [10, 61], [11, 53]], 1.1),
  ...line("amber", [[23, 80], [19, 70], [17, 62], [12, 52]], 1.1),
  oval("amber", 11.5, 51, 2.2, 3),
  oval("ground", 11.5, 51, 1, 1.5),
  cut("lilac", [[4, 44], [10, 49], [15, 47], [19, 42], [17, 31], [10, 24], [4, 31], [2, 39]]),
  cut("teal", [[4, 44], [10, 46], [8, 36], [3, 38]]),
  cut("amber", [[10, 47], [17, 42], [12, 37], [8, 36]]),
  cut("glint", [[4, 32], [8, 36], [10, 26]]),
  cut("teal", [[12, 37], [17, 41], [16, 32], [10, 26]]),
  ...line("lilac", [[5, 15], [10, 18], [15, 16]], 1.2),
  oval("amber", 10, 12, 1.2, 1.2)
];

const front = [
  ...line("amber", [[2, 80], [15, 56], [29, 80]], 1.1),
  cut("lilac", [[4, 45], [12, 53], [20, 53], [29, 44], [25, 31], [16, 20], [7, 32]]),
  cut("teal", [[4, 45], [15, 49], [11, 37], [7, 32]]),
  cut("glint", [[16, 50], [26, 44], [18, 38], [11, 37]]),
  cut("amber", [[18, 38], [25, 42], [23, 32], [16, 23]])
];

export default {
  id: "chroma-spire-cut-opal", name: "Cut Opal", palette, patches, front,
  surfaces: { metal: "#71617d" }
};
