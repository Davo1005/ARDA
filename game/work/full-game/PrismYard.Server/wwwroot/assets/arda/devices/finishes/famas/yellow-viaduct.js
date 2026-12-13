import { cut, line, oval } from "../mp7/panel-paint.js";

// A receding rhythm of stone piers carries a single ochre parapet into the distance.
const palette = {
  ground: "#8db1b5",
  stone: "#f3ce76",
  shadow: "#b36c51",
  dusk: "#726175",
  cream: "#f9e6b5"
};

const border = [
  cut("dusk", [[0, 8], [18, 17], [36, 12], [56, 19], [68, 17], [86, 22], [100, 19], [100, 6], [0, 2]]),
  cut("stone", [[47, 15], [100, 21], [100, 22.6], [47, 17]]),
  cut("shadow", [[53, 15], [55, 15], [55, 7], [53, 7]]),
  cut("shadow", [[67, 17], [69, 17], [69, 11], [67, 11]]),
  cut("shadow", [[83, 18.6], [85, 19], [85, 13], [83, 13]]),
  oval("cream", 73, 23, 3.6, 3.7)
];

const subject = [
  cut("stone", [[0, 4], [0, 14.4], [20, 15.5], [20, 5], [18, 5], [18, 8.7], [17.2, 10.6], [15.8, 11.4], [14.2, 10.8], [13.5, 9.3], [13.5, 5], [11.8, 4.8], [11.8, 9.1], [11.1, 10.9], [9.6, 11.8], [8.1, 11.2], [7.1, 9.1], [7.1, 4.4], [5.3, 4.3], [5.3, 8.7], [4.6, 10.4], [3.2, 11.1], [1.6, 9.6], [1.6, 4]]),
  ...line("cream", [[0, 14.5], [20, 15.6]], 0.9),
  ...line("shadow", [[0, 13.2], [20, 14.4]], 0.7),
  ...line("dusk", [[0, 3], [5, 3.2], [8, 2.7]], 0.7),
  ...line("cream", [[13, 3.8], [19, 4.2]], 0.5)
];

export default {
  id: "famas-yellow-viaduct",
  name: "Yellow Viaduct",
  placement: [-7, -0.1, 1.06],
  palette, border, subject,
  surfaces: {}
};
