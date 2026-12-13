import { cut, line, oval } from "../mp7/panel-paint.js";

// A folded alpine massif breaks into angular paper planes and a dotted ridge path.
const palette = {
  ground: "#334459",
  snow: "#ebe4ce",
  ice: "#8cbec4",
  rock: "#67819a",
  sun: "#e39a68"
};

const border = [
  cut("rock", [[0, 4], [15, 14], [26, 11], [34, 17], [47, 12], [62, 15], [71, 9], [89, 17], [100, 14], [100, 4]]),
  cut("ice", [[73, 10], [88, 17], [83, 11]]),
  oval("sun", 14, 21, 5, 4.5),
  ...line("snow", [[0, 10], [12, 12], [19, 10]], 0.7),
  cut("sun", [[87, 21], [92, 20], [96, 22], [93, 22]])
];

const subject = [
  cut("ice", [[-2, 4], [5.6, 11.8], [8.1, 9.9], [12.6, 18], [21.5, 5]]),
  cut("rock", [[12.6, 18], [15.1, 10.4], [21.5, 5], [15.4, 5]]),
  cut("snow", [[8.6, 11.1], [12.6, 18], [15.8, 13.5], [13.3, 14.1], [12.2, 12.4], [11.4, 14.2]]),
  cut("snow", [[2.6, 8.6], [5.6, 11.8], [7.9, 10], [6.4, 10.1], [5.3, 9.2], [4.8, 10]]),
  cut("ground", [[2, 4], [8, 6.4], [11.8, 5], [14.2, 6], [18.5, 4.5]]),
  oval("sun", 6, 5.4, 0.65, 0.4),
  oval("sun", 8.3, 5.7, 0.63, 0.4),
  oval("sun", 10.7, 6.2, 0.6, 0.4)
];

export default {
  id: "famas-folded-summit",
  name: "Folded Summit",
  placement: [9, 0, 1.17],
  palette, border, subject,
  surfaces: {}
};
