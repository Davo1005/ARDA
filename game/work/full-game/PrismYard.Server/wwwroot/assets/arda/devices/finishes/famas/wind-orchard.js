import { cut, line, oval } from "../mp7/panel-paint.js";

// Four canvas sails share a hub above the treetops; pruned fruit trees continue along the strip.
const palette = {
  ground: "#b7d2bd",
  leaves: "#548075",
  blade: "#fff0c9",
  clay: "#d47d55",
  dusk: "#435c70"
};

const border = [
  cut("leaves", [[0, 8], [14, 11], [28, 6], [47, 8], [58, 13], [73, 10], [93, 16], [100, 14], [100, 8], [0, 1]]),
  ...line("dusk", [[60, 8], [60, 16]], 0.7),
  oval("leaves", 60, 17, 3.9, 3.2),
  ...line("dusk", [[74, 9], [74, 17]], 0.7),
  oval("leaves", 74, 18, 3.3, 3.1),
  oval("clay", 74.8, 18, 1, 0.8),
  oval("clay", 58.7, 17.2, 1, 0.8)
];

const subject = [
  cut("clay", [[6, 2.1], [8, 11.4], [12, 11.4], [14.8, 2.1]]),
  cut("dusk", [[7.1, 11.4], [9.6, 14.4], [12.9, 11.4]]),
  cut("blade", [[10, 12.4], [13.4, 17.8], [16, 19.1], [13.5, 14.2]]),
  cut("blade", [[10.1, 12.3], [16.8, 11.6], [19, 9.5], [13, 10.2]]),
  cut("blade", [[9.9, 12.1], [7.6, 5.4], [4.8, 4.2], [7.6, 10.3]]),
  cut("blade", [[9.9, 12.5], [4, 14.1], [2.2, 16.6], [7.7, 14.8]]),
  oval("dusk", 10, 12.4, 1.05, 1.05),
  cut("dusk", [[9.3, 2.1], [9.3, 5.4], [11.1, 5.4], [11.1, 2.1]])
];

export default {
  id: "famas-wind-orchard",
  name: "Wind Orchard",
  placement: [0, -0.6, 1],
  palette, border, subject,
  surfaces: {}
};
