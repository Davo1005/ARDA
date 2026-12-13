import { cut, line, oval } from "../mp7/panel-paint.js";

// A rotary dial anchors the back panel and a loose handset cable occupies the long narrow field.
const palette = {
  ground: "#394b66",
  bakelite: "#88b8ae",
  trim: "#efcb8b",
  dial: "#f4e0c0",
  accent: "#cf756e"
};

const border = [
  ...line("trim", [[42, 13], [50, 13], [54, 17], [55, 20], [51, 20], [50, 17], [54, 14], [63, 14], [67, 18], [68, 21], [64, 21], [63, 18], [67, 15], [79, 15], [87, 19], [100, 19]], 1.1),
  cut("accent", [[0, 4], [16, 4], [22, 6], [6, 6]])
];

const subject = [
  cut("bakelite", [[1, 3], [2, 6.4], [5.8, 11.8], [14.1, 11.8], [18, 6.6], [19, 3.2]]),
  cut("trim", [[1, 3.2], [19, 3.2], [18.6, 2], [1.5, 2]]),
  oval("dial", 10.1, 8.2, 3.9, 3.25, 16),
  oval("accent", 10.1, 8.2, 1.65, 1.4),
  oval("ground", 7.5, 8.6, 0.52, 0.48),
  oval("ground", 8.7, 10.25, 0.52, 0.48),
  oval("ground", 10.9, 10.6, 0.52, 0.48),
  oval("ground", 12.6, 9.2, 0.52, 0.48),
  oval("ground", 12.5, 7.1, 0.52, 0.48),
  oval("ground", 9.4, 5.9, 0.52, 0.48),
  cut("bakelite", [[0.9, 13.4], [2, 16.6], [4.3, 17.7], [7.2, 17.2], [7.6, 15.6], [12.5, 15.6], [13, 17.3], [16, 17.8], [18, 16.3], [19, 13.5], [17.4, 12.7], [13.7, 13.8], [6.5, 13.8], [3, 12.7]])
];

export default {
  id: "famas-long-distance",
  name: "Long Distance",
  placement: [-2, -0.4, 1],
  palette, border, subject,
  surfaces: {}
};
