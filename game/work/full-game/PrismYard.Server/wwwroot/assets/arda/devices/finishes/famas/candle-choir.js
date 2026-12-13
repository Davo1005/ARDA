import { cut, line, star } from "../mp7/panel-paint.js";

// Candles of unequal heights rise above a striped runner, with hand-shaped flames and small wax drips.
const palette = {
  ground: "#58425e",
  wax: "#f6dcb1",
  flame: "#ffad50",
  berry: "#d35c64",
  shade: "#af8b95"
};

const border = [
  cut("berry", [[0, 4], [38, 4], [60, 10], [90, 10], [100, 13], [100, 11], [87, 8], [61, 8], [40, 2], [0, 2]]),
  ...line("wax", [[44, 7], [64, 13], [80, 13], [99, 17]], 0.8),
  star("flame", 55, 18, 2.7, 3.7, 4),
  star("wax", 82, 21, 1.6, 2.3, 4)
];

const subject = [
  cut("wax", [[2, 2.4], [2, 8.5], [5.6, 8.5], [5.6, 2.4]]),
  cut("shade", [[2, 8.6], [3, 7.4], [3.6, 8.1], [4, 6.8], [4.6, 8.4], [5.6, 8.6]]),
  cut("wax", [[7.7, 2.4], [7.7, 13.1], [12.1, 13.1], [12.1, 2.4]]),
  cut("berry", [[14, 2.4], [14, 10.4], [17.6, 10.4], [17.6, 2.4]]),
  cut("flame", [[2.5, 9.2], [2.2, 10.4], [3.8, 13.4], [5.1, 10.5], [4.8, 9.4], [3.8, 8.9]]),
  cut("flame", [[8.3, 14], [8.4, 16.1], [10.8, 19.5], [11.6, 16.2], [10.7, 14.1], [9.4, 13.5]]),
  cut("flame", [[14.7, 11.5], [14.8, 12.6], [16.8, 15.3], [17.1, 12.9], [16.4, 11.4]]),
  cut("shade", [[7.7, 13.2], [9, 11.6], [9.6, 12.2], [10.1, 10.6], [11, 12.7], [12.1, 13.2]]),
  ...line("flame", [[1.4, 1.6], [18.4, 1.6]], 0.8)
];

export default {
  id: "famas-candle-choir",
  name: "Candle Choir",
  placement: [-8, -0.7, 1],
  palette, border, subject,
  surfaces: {}
};
