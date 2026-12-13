import { cut, line } from "../mp7/panel-paint.js";

// A yellow cabin boat reflects in broad indigo streaks below a distant stone embankment.
const palette = {
  ground: "#254b64",
  hull: "#f2a951",
  roof: "#fff0c4",
  glass: "#8fc8c3",
  water: "#55899d"
};

const border = [
  cut("water", [[0, 4], [13, 9], [27, 7], [40, 8], [35, 5], [18, 5], [8, 2]]),
  ...line("glass", [[0, 20], [15, 20], [25, 18], [43, 18]], 0.9),
  cut("roof", [[63, 18], [65, 22], [71, 22], [72, 18]]),
  cut("roof", [[75, 18], [75, 23], [81, 24], [82, 18]]),
  ...line("water", [[69, 10], [83, 9], [100, 13]], 1.4)
];

const subject = [
  cut("hull", [[0, 9], [4, 9.6], [7, 13.4], [14, 13.4], [16, 10], [20, 10.4], [17.2, 6.4], [5.4, 5.9], [2.4, 7]]),
  cut("roof", [[4.8, 12.7], [6.5, 15.2], [13.4, 15.2], [15.3, 12.8]]),
  cut("glass", [[6.7, 11], [7.7, 13.5], [10, 13.5], [10, 11]]),
  cut("glass", [[11, 11], [11, 13.5], [13.1, 13.5], [14.1, 11]]),
  ...line("roof", [[1.4, 8.6], [7.1, 8.1], [18.3, 9]], 0.8),
  ...line("water", [[3, 4.4], [8, 4.1], [13, 4.5]], 0.95),
  ...line("hull", [[8, 3.1], [15.7, 3.6]], 0.65),
  ...line("water", [[5.2, 1.8], [11.8, 1.5]], 0.65)
];

export default {
  id: "famas-canal-taxi",
  name: "Canal Taxi",
  placement: [13, -0.1, 1],
  palette, border, subject,
  surfaces: {}
};
