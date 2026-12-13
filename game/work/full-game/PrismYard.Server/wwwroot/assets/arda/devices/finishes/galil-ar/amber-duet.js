import { cut, line, oval } from "../mp7/panel-paint.js";

// An amber cello and a single slanting bow sit at the beginning of an open musical stave.
const palette = {
  ground: "#2b3d53",
  amber: "#d9884d",
  varnish: "#f1b96c",
  cream: "#f1dab0",
  wood: "#714857"
};

const border = [
  ...line("cream", [[50, 11], [71, 14], [99, 15]], 0.6),
  ...line("cream", [[50, 13], [71, 16], [99, 17]], 0.55),
  ...line("cream", [[50, 15], [71, 18], [99, 19]], 0.55),
  oval("amber", 64, 14.5, 1.6, 1),
  ...line("amber", [[65.3, 15], [65.3, 19]], 0.65),
  oval("amber", 83, 18.2, 1.4, 0.9),
  ...line("amber", [[84.2, 18.5], [84.2, 22]], 0.65)
];

const subject = [
  cut("amber", [[7.7, 3.7], [5.7, 4.4], [4.9, 6.3], [5.2, 8.1], [6.7, 9.2], [7.2, 10.5], [6.5, 11.4], [6.5, 12.8], [7.8, 14], [10.1, 14.1], [11.3, 13.1], [11.4, 11.8], [10.6, 10.8], [11.4, 9.3], [12.9, 8], [13.4, 6.2], [12.5, 4.4], [10.4, 3.5]]),
  cut("wood", [[8.7, 10], [9, 17.3], [10.1, 17.3], [9.8, 10]]),
  oval("varnish", 9.7, 18, 1.35, 1.1),
  ...line("cream", [[9.4, 15.8], [9, 6]], 0.46),
  cut("wood", [[7.8, 6.6], [10.3, 6.6], [9.7, 4.8], [8.7, 4.8]]),
  ...line("wood", [[6.4, 7.5], [7, 8.4], [6.7, 9.2]], 0.5),
  ...line("wood", [[11.8, 7.3], [11.1, 8.4], [11.4, 9.1]], 0.5),
  ...line("wood", [[8.7, 3.7], [8.5, 1.2]], 0.66),
  ...line("cream", [[14, 2.2], [18.5, 18.5]], 0.48),
  ...line("varnish", [[13.6, 2.2], [18.3, 18.6]], 0.64)
];

export default {
  id: "galil-ar-amber-duet",
  name: "Amber Duet",
  placement: [1, 0.6, 1.02],
  palette, border, subject,
  surfaces: {}
};
