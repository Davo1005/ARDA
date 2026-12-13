import { arc, cut, line, oval } from "./panel-paint.js";

// Thin spokes connect eight suspended gondolas; the trestle opens onto a striped midway.
const palette = {
  ground: "#233452",
  sky: "#5582a5",
  wheel: "#f3c379",
  lamp: "#f96c65",
  cream: "#f5e2bc"
};

const border = [
  cut("sky", [[0, 2], [18, 12], [34, 6], [49, 11], [71, 5], [89, 12], [100, 8], [100, 0], [0, 0]]),
  ...line("wheel", [[0, 6], [21, 6], [37, 3]], 0.7),
  cut("lamp", [[75, 8], [82, 14], [89, 8]]),
  cut("cream", [[80, 8], [82, 14], [84, 8]])
];

const subject = [
  ...arc("wheel", 10, 11.3, 7.7, 7.3, 0, 360, 0.8),
  ...line("cream", [[2.4, 11.3], [17.6, 11.3]], 0.55),
  ...line("cream", [[10, 4.1], [10, 18.5]], 0.55),
  ...line("cream", [[4.6, 6.2], [15.5, 16.5]], 0.55),
  ...line("cream", [[4.6, 16.5], [15.5, 6.2]], 0.55),
  ...line("sky", [[5, 0.7], [10, 11.3], [15, 0.7]], 1.15),
  oval("lamp", 10, 11.3, 1.5, 1.4),
  cut("lamp", [[1, 11], [4, 11], [3.4, 9.2], [1.5, 9.2]]),
  cut("lamp", [[8.5, 18.4], [11.6, 18.4], [11, 16.8], [9, 16.8]]),
  cut("lamp", [[16, 11], [19, 11], [18.6, 9.2], [16.5, 9.2]]),
  cut("lamp", [[3, 16.4], [6, 16.4], [5.5, 15], [3.4, 15]]),
  cut("lamp", [[14, 16.4], [17, 16.4], [16.6, 15], [14.4, 15]]),
  cut("lamp", [[3, 6.3], [6, 6.3], [5.6, 4.8], [3.4, 4.8]]),
  cut("lamp", [[14, 6.3], [17, 6.3], [16.6, 4.8], [14.4, 4.8]]),
  cut("lamp", [[8.5, 4.1], [11.5, 4.1], [11, 2.7], [9, 2.7]])
];

export default {
  id: "mp7-pocket-wheel",
  name: "Pocket Wheel",
  placement: [5, 0.5, 0.98],
  palette, border, subject,
  surfaces: {}
};
