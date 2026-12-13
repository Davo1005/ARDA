import { arc, cut, line, oval } from "./panel-paint.js";

// An inky cat sits in an amber window; a curved tail crosses the frame.
const palette = {
  ground: "#cf714b",
  dark: "#273949",
  pane: "#edb766",
  cream: "#ffe5ad",
  teal: "#487e7e"
};

const border = [
  cut("teal", [[0, 5], [18, 5], [18, 20], [2, 20]]),
  ...line("cream", [[2, 14], [16, 14]], 0.9),
  ...line("cream", [[9, 6], [9, 20]], 0.8),
  cut("dark", [[61, 6], [99, 6], [99, 8], [62, 8]]),
  ...line("pane", [[72, 9], [80, 16], [96, 17]], 1.4)
];

const subject = [
  cut("pane", [[1, 2], [1, 18], [18, 18], [18, 2]]),
  ...line("cream", [[2, 13], [17, 13]], 0.6),
  ...line("cream", [[7, 3], [7, 18]], 0.65),
  cut("dark", [[4, 2.7], [5, 6.5], [7.7, 9.8], [6.8, 12], [7, 17], [10, 14.2], [13, 14], [15.6, 16.2], [15.2, 10.8], [13.3, 9], [13.8, 3]]),
  oval("cream", 9.8, 12.2, 0.72, 0.43),
  oval("cream", 13.1, 12.2, 0.72, 0.43),
  ...arc("dark", 14.2, 5.4, 3.4, 2.8, 258, 485, 1.15),
  cut("teal", [[0, 2], [19, 2], [19, 3], [0, 3]])
];

export default {
  id: "mp7-sill-cat",
  name: "Sill Cat",
  placement: [-3, 0, 1],
  palette, border, subject,
  surfaces: {}
};
