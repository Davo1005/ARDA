import { cut, line, oval } from "../mp7/panel-paint.js";

// A tapir in profile crosses a low band of rainforest leaves, with its pale saddle catching the eye.
const palette = {
  ground: "#2b5958",
  fur: "#303647",
  saddle: "#d4d8bf",
  leaf: "#6ca582",
  bloom: "#ec996e"
};

const border = [
  cut("leaf", [[51, 11], [57, 16], [66, 19], [62, 14]]),
  cut("leaf", [[63, 15], [70, 21], [78, 22], [74, 17]]),
  ...line("saddle", [[49, 9], [68, 13], [85, 20]], 0.7),
  cut("leaf", [[79, 16], [89, 21], [97, 22], [91, 17]]),
  oval("bloom", 62, 10, 1.4, 1.4),
  oval("bloom", 85, 17, 1.4, 1.2)
];

const subject = [
  cut("fur", [[1.2, 10.4], [2.5, 13.5], [6.8, 15.3], [11.7, 15], [14.8, 13.5], [16.2, 13.6], [17.9, 11.7], [19.5, 9.9], [19.2, 6.9], [18.3, 6.4], [17.7, 9], [15.1, 9.4], [13.4, 7.8], [13.2, 4.4], [11.9, 4.4], [11.2, 7.9], [6.4, 7.6], [5.5, 4.3], [4, 4.3], [4, 7.7], [2, 8]]),
  cut("saddle", [[4.1, 13.8], [7, 15], [10.8, 14.9], [11.7, 13.5], [10.3, 11], [10.2, 7.7], [6.3, 7.7], [4.2, 9.2]]),
  cut("fur", [[14, 13.2], [14.1, 15.4], [14.8, 15.8], [15.8, 14.3]]),
  cut("bloom", [[14.6, 14.2], [14.6, 15.1], [15.2, 14.4]]),
  oval("saddle", 16.6, 11.8, 0.42, 0.38),
  ...line("leaf", [[1.4, 3.2], [8, 3.3], [13, 3.1]], 0.55)
];

export default {
  id: "galil-ar-rain-tapir",
  name: "Rain Tapir",
  placement: [-1, 0, 1.13],
  palette, border, subject,
  surfaces: {}
};
