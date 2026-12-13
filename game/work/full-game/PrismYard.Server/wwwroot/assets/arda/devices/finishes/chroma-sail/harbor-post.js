import { cut, line, oval } from "../five-seven/paper.js";

// A red tower interrupts three cancellation waves on a blue-and-cream postage field.
const palette = {
  "ground": "#f1dbad",
  "navy": "#354f66",
  "red": "#c7524e",
  "sea": "#68a1a1",
  "gold": "#dfa458"
};

const patches = [
  cut("navy", [[0, 1], [0, 15], [7, 19], [14, 16], [24, 19], [33, 17], [33, 0]]),
  cut("red", [[18, 17], [20, 44], [25, 44], [28, 17]]),
  cut("ground", [[19, 28], [26, 28], [25, 34], [20, 34]]),
  cut("navy", [[17, 44], [27, 44], [27, 47], [17, 47]]),
  cut("gold", [[19, 47], [25, 47], [25, 52], [19, 52]]),
  cut("red", [[16, 52], [22, 58], [28, 52]]),
  ...line("sea", [[-1, 59], [5, 62], [12, 61], [18, 63]], 1.3),
  ...line("navy", [[-1, 64], [5, 67], [12, 66], [18, 68]], 1),
  ...line("red", [[-1, 69], [5, 72], [12, 71], [18, 73]], 1),
  ...line("ground", [[2, 8], [7, 10], [13, 9], [17, 11], [24, 10], [30, 12]], 1.4),
  oval("red", 7, 40, 3, 3, 14)
];

const front = [
  cut("red", [[9, 18], [12, 42], [19, 42], [22, 18]]),
  cut("navy", [[7, 42], [24, 42], [24, 45], [7, 45]]),
  cut("gold", [[11, 45], [20, 45], [20, 51], [11, 51]]),
  cut("red", [[8, 51], [16, 58], [24, 51]]),
  ...line("sea", [[0, 11], [10, 14], [22, 12], [32, 15]], 2)
];

export default {
  id: "chroma-sail-harbor-post", name: "Harbor Post", palette, patches, front,
  surfaces: { metal: "#77918e" }
};
