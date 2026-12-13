import { arc, cut, line, oval } from "./panel-paint.js";

// An open pea pod hangs diagonally from a curling vine across a cream seed packet.
const palette = {
  ground: "#efe3b7",
  rind: "#467d62",
  pea: "#a6bf55",
  deep: "#275954",
  gold: "#e3a73b"
};

const border = [
  ...arc("rind", 12, 19, 8, 6, 192, 419, 0.9),
  ...line("rind", [[18, 18], [35, 12], [60, 16], [78, 21]], 0.95),
  cut("pea", [[67, 18], [74, 24], [84, 25], [79, 20]]),
  cut("gold", [[3, 3], [18, 3], [14, 6], [5, 6]]),
  ...line("deep", [[79, 5], [99, 9]], 0.8)
];

const subject = [
  cut("deep", [[0, 3], [2.5, 7], [6, 11], [12.5, 15.4], [18.8, 17.3], [20, 18.4], [19.3, 14], [16, 9.4], [10, 5], [4.5, 3]]),
  cut("rind", [[1.4, 4.2], [5.3, 8.9], [10.6, 12.9], [17.8, 16], [16.5, 12.1], [11, 7.2], [5.5, 4.6]]),
  oval("pea", 5.1, 6.2, 1.7, 1.6),
  oval("pea", 8.7, 8.5, 2, 2),
  oval("pea", 12.3, 11.1, 2.2, 2.15),
  oval("pea", 15.9, 13.9, 1.75, 1.75),
  oval("gold", 12.7, 11.7, 0.65, 0.57),
  ...line("deep", [[17.9, 16.2], [18.9, 17.8], [18.8, 19.6]], 0.9)
];

export default {
  id: "mp7-greenhouse-peas",
  name: "Greenhouse Peas",
  placement: [0, -0.3, 1.04],
  palette, border, subject,
  surfaces: {}
};
