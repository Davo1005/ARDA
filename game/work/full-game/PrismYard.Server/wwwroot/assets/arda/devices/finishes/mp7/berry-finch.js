import { cut, line, oval } from "./panel-paint.js";

// A round finch sits above a branch that traverses both side panels.
const palette = {
  ground: "#183e48",
  leaf: "#48a79a",
  feather: "#ec6547",
  bib: "#f7d8a1",
  ink: "#292b40"
};

const border = [
  ...line("leaf", [[0, 5], [20, 11], [45, 8], [69, 11], [100, 19]], 1.3),
  cut("leaf", [[60, 11], [61, 17], [69, 21], [67, 14]]),
  cut("leaf", [[78, 15], [79, 22], [91, 24], [87, 18]]),
  oval("feather", 74, 15, 1.2, 1.7),
  oval("feather", 89, 19, 1.1, 1.6)
];

const subject = [
  cut("ink", [[1, 8], [6, 8], [12, 13], [11, 7], [3, 5]]),
  oval("feather", 10, 11, 6.1, 5.8, 16),
  oval("feather", 14, 14, 3.8, 3.7),
  cut("bib", [[12, 11], [16, 13], [16, 10], [13, 6], [9, 5], [7, 6]]),
  cut("ink", [[5, 11], [11, 13], [13, 12], [10, 9], [5, 8]]),
  cut("bib", [[17, 15], [21, 14], [17, 13]]),
  oval("ink", 15.2, 15.2, 0.9, 1),
  ...line("ink", [[10, 5], [9.4, 2.7], [7.7, 2.7]], 0.8),
  ...line("ink", [[12.6, 5.3], [12.3, 3], [10.9, 2.8]], 0.8)
];

export default {
  id: "mp7-berry-finch",
  name: "Berry Finch",
  placement: [-4, 0, 1],
  palette, border, subject,
  surfaces: {}
};
