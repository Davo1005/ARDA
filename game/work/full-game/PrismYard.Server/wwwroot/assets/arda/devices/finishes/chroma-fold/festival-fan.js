import { cut, line, oval } from "../five-seven/paper.js";

// A vermilion paper fan opens from the lower joint, with alternating gilded ribs and scallops.
const palette = {
  "ground": "#40354f",
  "paper": "#dc725b",
  "gold": "#f4c17f",
  "coral": "#b75155",
  "jade": "#a1c1ad"
};

const patches = [
  cut("paper", [[9, 13], [0, 32], [1, 37], [6, 40], [10, 40], [13, 44], [18, 44], [22, 42], [27, 44], [31, 41], [34, 36]]),
  cut("coral", [[9, 13], [1, 36], [6, 40]]),
  cut("coral", [[9, 13], [13, 43], [18, 44]]),
  cut("coral", [[9, 13], [26, 43], [30, 41]]),
  ...line("gold", [[9, 13], [6, 40]], 0.95),
  ...line("gold", [[9, 13], [13, 43]], 0.95),
  ...line("gold", [[9, 13], [22, 42]], 0.95),
  ...line("gold", [[9, 13], [31, 40]], 0.95),
  oval("gold", 9, 13, 1.8, 1.8),
  ...line("jade", [[9, 12], [13, 8], [18, 8], [20, 5]], 1.2),
  cut("gold", [[16, 55], [17, 58], [20, 59], [17, 60], [16, 64], [15, 61], [12, 60], [15, 58]]),
  oval("jade", 22, 68, 1.4, 1.4),
  oval("paper", 13, 51, 1, 1)
];

const front = [
  cut("paper", [[16, 17], [0, 42], [3, 48], [10, 49], [15, 53], [22, 51], [29, 50], [33, 44]]),
  cut("coral", [[16, 17], [3, 47], [9, 48]]),
  cut("coral", [[16, 17], [16, 52], [22, 51]]),
  ...line("gold", [[16, 17], [10, 48]], 1.1),
  ...line("gold", [[16, 17], [23, 50]], 1.1),
  oval("gold", 16, 17, 2, 2)
];

export default {
  id: "chroma-fold-festival-fan", name: "Festival Fan", palette, patches, front,
  surfaces: { metal: "#78565d" }
};
