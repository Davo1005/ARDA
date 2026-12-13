import { arc, cut, line, oval } from "../mp7/panel-paint.js";

// Ivory water spills from two scalloped basins, above a border of blue and gold ceramic lozenges.
const palette = {
  ground: "#e4cf9e",
  tile: "#36697d",
  light: "#fbecd0",
  water: "#6faaa8",
  ochre: "#cc8651"
};

const border = [
  cut("tile", [[49, 9], [55, 13], [61, 10], [55, 6.5]]),
  cut("ochre", [[61, 11], [66, 14.5], [72, 12], [66, 8.4]]),
  cut("tile", [[72, 13], [78, 16.5], [84, 14], [78, 10.4]]),
  cut("ochre", [[84, 15], [90, 18.5], [96, 16], [90, 12.4]]),
  ...line("water", [[48, 5], [69, 8], [99, 13]], 0.9)
];

const subject = [
  cut("tile", [[7, 2], [13, 2], [12, 3.8], [11, 4.2], [10.8, 7.1], [9.2, 7.1], [9, 4.2], [8, 3.8]]),
  cut("tile", [[1, 9.6], [19, 9.6], [18.1, 7.9], [15.1, 6.4], [10, 5.8], [5, 6.4], [2, 7.8]]),
  cut("water", [[1, 9.6], [3.5, 10.4], [16.3, 10.4], [19, 9.6]]),
  cut("ochre", [[9.2, 10], [9.5, 12.5], [10.5, 12.5], [10.8, 10]]),
  cut("tile", [[5.6, 14.3], [14.8, 14.3], [13.6, 12.8], [10.2, 11.8], [7.2, 12.8]]),
  ...line("light", [[10, 14.6], [10, 17.3], [9.4, 18.5]], 0.65),
  ...arc("water", 8.1, 13.4, 2.2, 3, 2, 166, 0.62),
  ...arc("water", 12.3, 13.5, 2.2, 3, 8, 177, 0.62),
  ...arc("light", 4.8, 9.6, 2.5, 3.2, 8, 174, 0.55),
  ...arc("light", 15.8, 9.6, 2.5, 3.2, 8, 174, 0.55),
  oval("ochre", 10, 18.5, 0.7, 0.7)
];

export default {
  id: "galil-ar-tilers-fountain",
  name: "Tiler's Fountain",
  placement: [-5, 0.2, 1.04],
  palette, border, subject,
  surfaces: {}
};
