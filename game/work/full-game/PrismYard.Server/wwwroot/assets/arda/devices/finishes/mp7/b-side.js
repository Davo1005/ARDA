import { arc, cut, line, oval } from "./panel-paint.js";

// A partially sleeved record contrasts concentric fine grooves with a diagonal paper fold.
const palette = {
  ground: "#f0d6ad",
  ink: "#29384c",
  groove: "#5d8390",
  label: "#f06755",
  paper: "#f9ab51"
};

const border = [
  cut("paper", [[0, 0], [29, 0], [18, 18], [0, 25]]),
  ...line("ink", [[65, 4], [80, 18], [96, 18]], 1.2),
  ...line("groove", [[70, 4], [82, 15], [100, 15]], 0.8),
  cut("label", [[88, 23], [96, 23], [100, 27], [92, 27]])
];

const subject = [
  oval("ink", 10.5, 10.6, 8.3, 8.3, 24),
  ...arc("groove", 10.5, 10.6, 6.6, 6.6, 30, 147, 0.5),
  ...arc("groove", 10.5, 10.6, 7.3, 7.3, 195, 305, 0.5),
  oval("label", 10.5, 10.6, 3.3, 3.3, 14),
  oval("paper", 10.5, 10.6, 0.7, 0.7),
  cut("paper", [[0, 1], [2, 13], [11, 8], [15, 1]]),
  cut("label", [[0, 1], [10, 1], [5, 4]]),
  ...line("ink", [[3, 6.5], [6.5, 4.8]], 0.6)
];

export default {
  id: "mp7-b-side",
  name: "B-Side",
  placement: [2, 0.5, 1.06],
  palette, border, subject,
  surfaces: {}
};
