import { cut, line, oval } from "../mp7/panel-paint.js";

// Two small waders stand at different depths along a continuous mud-flat horizon.
const palette = {
  ground: "#c8e3d7",
  water: "#719d9c",
  bird: "#3a4d60",
  wing: "#71839d",
  bill: "#dd894c"
};

const border = [
  cut("water", [[0, 2], [18, 8], [34, 5], [53, 9], [67, 7], [88, 14], [100, 13], [100, 10], [83, 10], [65, 4], [49, 6], [27, 2]]),
  ...line("bird", [[47, 10], [60, 11], [70, 10]], 0.65),
  ...line("water", [[78, 18], [89, 19], [99, 18]], 1.1),
  cut("bird", [[64, 14], [68, 16], [71, 15.7], [69, 14], [67, 13.7]]),
  ...line("bird", [[70, 15], [71, 16.5], [70.8, 19.3], [72.5, 20]], 0.65),
  cut("bill", [[72, 20.3], [75, 19.7], [72, 19.5]]),
  ...line("bird", [[67, 14], [67, 11.5], [66, 10.8]], 0.5)
];

const subject = [
  cut("bird", [[1, 9], [5, 12.7], [9, 14], [13, 12.8], [11.5, 10], [8, 8.3], [4, 8.2]]),
  cut("wing", [[1.4, 9], [6.5, 12.6], [10.5, 12.8], [8.4, 10.5], [5, 9.4]]),
  ...line("bird", [[11.6, 11.5], [13.8, 12.5], [12.5, 15.5], [13.5, 17.6], [15.4, 18.1]], 1.1),
  oval("bird", 15.3, 18, 1.15, 0.85),
  cut("bill", [[16.2, 18.2], [20, 17.6], [16.1, 17.5]]),
  ...line("bird", [[7.3, 8.9], [6.8, 4.4], [5.9, 1.4], [4.6, 1.3]], 0.55),
  ...line("bird", [[9.5, 9.2], [9.7, 5], [10.2, 2.5], [11.7, 2.5]], 0.55)
];

export default {
  id: "famas-tidal-herons",
  name: "Tidal Herons",
  placement: [-3, 0, 1.13],
  palette, border, subject,
  surfaces: {}
};
