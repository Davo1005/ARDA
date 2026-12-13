import { arc, cut, line, oval } from "../mp7/panel-paint.js";

// A pale spiral shell and a tiny envelope ride above a hand-cancelled postage line.
const palette = {
  ground: "#f1d8ad",
  body: "#547c77",
  shell: "#d97954",
  ink: "#55435a",
  paper: "#fff2ce"
};

const border = [
  ...line("ink", [[49, 12], [55, 14], [62, 12], [69, 14], [76, 12], [84, 15], [93, 14]], 0.75),
  ...line("body", [[53, 9], [60, 11], [67, 9], [74, 11], [82, 10], [90, 13]], 0.65),
  cut("paper", [[80, 18], [89, 19], [89.7, 24], [81, 23.3]]),
  ...line("shell", [[81, 22.3], [85, 20.2], [88.5, 23.2]], 0.65)
];

const subject = [
  cut("body", [[0, 5.6], [5, 6.9], [11, 6.8], [14, 8], [16.6, 10.6], [18.1, 10.2], [18, 8.2], [15.4, 5.1], [10.4, 4.6], [3.2, 4.7]]),
  oval("shell", 8.1, 10.9, 5.8, 5.5, 18),
  ...arc("ink", 8, 10.8, 3.8, 3.7, 18, 317, 0.75),
  ...arc("paper", 8.7, 10.5, 2, 1.9, 140, 400, 0.65),
  ...line("body", [[16.3, 10.2], [16, 12.5], [15.4, 13.4]], 0.65),
  ...line("body", [[17.5, 10], [18.7, 12.1], [19.4, 12.4]], 0.65),
  oval("ink", 15.4, 13.5, 0.6, 0.55),
  oval("ink", 19.3, 12.5, 0.6, 0.55),
  cut("paper", [[5, 13], [8.9, 15.9], [6.7, 18.9], [2.8, 16.2]]),
  ...line("ink", [[3.5, 16.4], [6.4, 16.1], [6.7, 18]], 0.45)
];

export default {
  id: "galil-ar-parcel-snail",
  name: "Parcel Snail",
  placement: [4, -0.4, 1.03],
  palette, border, subject,
  surfaces: {}
};
