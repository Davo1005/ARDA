import { cut, line, oval, star } from "./panel-paint.js";

// A scalloped hotel fob carries a brass-and-cream keyhole on both sides.
const palette = {
  ground: "#573e59",
  enamel: "#dd765e",
  brass: "#e8bd70",
  cream: "#ffe1ae",
  ink: "#343854"
};

const border = [
  ...line("brass", [[2, 8], [23, 8], [42, 18]], 1.1),
  cut("enamel", [[0, 13], [13, 13], [17, 16], [0, 16]]),
  ...line("cream", [[72, 9], [88, 9], [99, 16]], 0.65),
  star("brass", 85, 20, 3, 4, 4)
];

const subject = [
  oval("brass", 11.7, 16.6, 3.2, 2.6, 16),
  oval("ground", 11.7, 16.6, 2.1, 1.6, 16),
  cut("brass", [[4, 13], [8, 16], [13, 15], [17.5, 11], [16, 8], [11, 2], [8, 1.2], [2.8, 5.8], [2, 9.6]]),
  cut("enamel", [[5, 12.5], [8.4, 15], [12.3, 14.1], [16.2, 11.1], [14.8, 8.3], [10.5, 3.1], [8.3, 2.5], [4.1, 6.3], [3.2, 9.4]]),
  oval("ink", 10.8, 13.3, 0.8, 0.7),
  oval("cream", 9.5, 10, 2.2, 2.1, 16),
  cut("cream", [[9.1, 9.3], [10, 9.3], [11.6, 5.3], [7.6, 5.3]])
];

export default {
  id: "mp7-late-checkout",
  name: "Late Checkout",
  placement: [6, 0, 0.98],
  palette, border, subject,
  surfaces: {}
};
