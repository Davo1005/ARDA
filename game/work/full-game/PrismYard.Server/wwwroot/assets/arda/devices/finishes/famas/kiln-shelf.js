import { cut, line } from "../mp7/panel-paint.js";

// Three mismatched ceramic vessels share a shelf line, continuing into small glaze swatches.
const palette = {
  ground: "#203f50",
  clay: "#d48365",
  slip: "#ebce9d",
  glaze: "#76aaa8",
  blue: "#486d93"
};

const border = [
  cut("slip", [[0, 5], [43, 4], [61, 9], [100, 11], [100, 12.5], [61, 10.5], [43, 5.5], [0, 7]]),
  cut("blue", [[76, 13], [81, 15], [81, 21], [76, 19]]),
  cut("glaze", [[83, 15], [88, 16], [88, 22], [83, 21]]),
  cut("clay", [[90, 16], [95, 17], [95, 23], [90, 22]])
];

const subject = [
  cut("blue", [[0, 4.2], [1.8, 7.8], [2.7, 10], [2.8, 14], [2, 14.9], [6, 14.9], [5.3, 13.8], [5.4, 10], [7.4, 6.6], [6.8, 4.2]]),
  cut("clay", [[6.2, 4.2], [4.8, 7.6], [5.5, 10], [8.9, 12.6], [9.8, 14.2], [9.2, 17.2], [14, 17.2], [13.1, 14.1], [13.8, 12.5], [16, 10], [16.5, 7.2], [15.1, 4.2]]),
  cut("slip", [[6.5, 10.2], [8, 11.7], [14.4, 11.7], [15.5, 10.1]]),
  cut("glaze", [[14.9, 4.1], [14, 6.9], [14.6, 8.5], [18.8, 8.5], [19.3, 7], [18.5, 4.1]]),
  ...line("slip", [[2.6, 13.6], [5.3, 13.6]], 0.55),
  ...line("blue", [[8, 7], [11, 8.4], [14, 7]], 0.75),
  ...line("slip", [[0.3, 3.8], [19.4, 3.8]], 0.7)
];

export default {
  id: "famas-kiln-shelf",
  name: "Kiln Shelf",
  placement: [6, -0.7, 1.13],
  palette, border, subject,
  surfaces: {}
};
