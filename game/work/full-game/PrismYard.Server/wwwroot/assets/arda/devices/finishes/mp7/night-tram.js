import { cut, line, oval } from "./panel-paint.js";

// A two-window streetcar sits low under a hairline wire; the tracks continue past it.
const palette = {
  ground: "#243558",
  carriage: "#ec8458",
  glass: "#a0c9ca",
  light: "#ffda78",
  ink: "#44384c"
};

const border = [
  ...line("glass", [[0, 22], [24, 23], [57, 21], [100, 25]], 0.65),
  ...line("light", [[0, 6], [28, 5], [63, 7], [97, 13]], 0.8),
  ...line("carriage", [[0, 3], [27, 2], [64, 4], [100, 10]], 0.6),
  cut("ink", [[75, 11], [75, 20], [77, 20], [77, 11]])
];

const subject = [
  cut("carriage", [[1, 4], [1, 12.5], [3.4, 15.1], [15.8, 15.1], [18.3, 13.2], [19, 5.1], [16.2, 4]]),
  cut("ink", [[1.8, 12.8], [4.1, 14.1], [15.2, 14.1], [17, 12.8]]),
  cut("glass", [[2.8, 8.8], [3.4, 12.2], [8.3, 12.2], [8.3, 8.8]]),
  cut("glass", [[9.5, 8.8], [9.5, 12.2], [15.7, 12.2], [16.3, 8.8]]),
  ...line("ink", [[6, 15.3], [8.4, 18.4], [12.9, 17.2], [10.8, 15.3]], 0.85),
  cut("light", [[1.7, 6.7], [18.3, 6.7], [18.3, 7.6], [1.7, 7.6]]),
  oval("ink", 5.2, 4.2, 1.65, 1.65),
  oval("ink", 15.3, 4.4, 1.55, 1.55),
  oval("light", 2.8, 6, 1, 0.6)
];

export default {
  id: "mp7-night-tram",
  name: "Night Tram",
  placement: [-5, -1, 1.09],
  palette, border, subject,
  surfaces: {}
};
