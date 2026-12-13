import { arc, cut, line, oval } from "../mp7/panel-paint.js";

// A chambered ammonite anchors fractured strata in cream, slate and burnt red.
const palette = {
  ground: "#65576c",
  shale: "#948498",
  lime: "#e8d7ad",
  rust: "#c78062",
  deep: "#435263"
};

const border = [
  cut("shale", [[0, 7], [17, 13], [29, 12], [43, 16], [60, 13], [76, 19], [100, 21], [100, 17], [77, 16], [61, 10], [44, 12], [26, 9], [15, 10], [0, 4]]),
  ...line("lime", [[42, 16], [60, 13], [77, 19], [100, 21]], 0.9),
  ...line("rust", [[50, 7], [62, 6], [83, 13], [100, 14]], 1.4),
  cut("deep", [[78, 13], [82, 18], [86, 22], [85, 17], [82, 13]])
];

const subject = [
  oval("deep", 10, 10.1, 7.9, 7.5, 18),
  oval("rust", 10.2, 10.1, 6.65, 6.4, 18),
  ...arc("lime", 10.2, 10.2, 6.35, 5.9, -3, 304, 1.2),
  ...arc("lime", 10.9, 9.4, 4.3, 3.8, -46, 251, 0.95),
  ...arc("lime", 10.1, 9.1, 2.5, 2.4, 116, 399, 0.8),
  ...line("lime", [[14.1, 12], [16.1, 12.3]], 0.75),
  ...line("lime", [[13, 13.5], [13.7, 15]], 0.75),
  ...line("lime", [[9.8, 13.2], [9.8, 15.8]], 0.75),
  ...line("lime", [[7.2, 12.3], [5.7, 13.9]], 0.75),
  ...line("lime", [[6.4, 9.8], [4.1, 9.6]], 0.75),
  ...line("lime", [[7.8, 7.1], [6.2, 5.4]], 0.75)
];

export default {
  id: "galil-ar-strata-sample",
  name: "Strata Sample",
  placement: [-4, 0.4, 1.12],
  palette, border, subject,
  surfaces: {}
};
