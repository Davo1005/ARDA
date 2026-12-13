import { arc, cut, line, oval } from "./panel-paint.js";

// A crate label is hand-lettered with a pictorial fruit cluster and a stepped corner.
const palette = {
  ground: "#344d58",
  fruit: "#ffac4d",
  blush: "#e57549",
  leaf: "#83ad74",
  cream: "#ffe5bc"
};

const border = [
  cut("cream", [[2, 4], [4, 24], [43, 25], [44, 23], [6, 22], [5, 5]]),
  ...line("fruit", [[63, 9], [76, 12], [97, 11]], 2),
  ...line("blush", [[67, 5.8], [77, 8.2], [96, 7.2]], 1),
  cut("leaf", [[81, 16], [87, 22], [96, 22], [90, 17]])
];

const subject = [
  ...line("leaf", [[6, 11], [9, 15.5], [14, 18]], 1.3),
  cut("leaf", [[9, 15], [8, 18], [2, 19], [4, 16]]),
  cut("leaf", [[11, 16], [13, 20], [19, 19], [16, 16]]),
  oval("blush", 13.4, 9.1, 5, 5.3, 16),
  oval("fruit", 7.6, 8.1, 5, 5.4, 16),
  ...arc("blush", 7.7, 8.1, 2.4, 4.5, -64, 69, 0.65),
  ...arc("cream", 6.5, 9.5, 2.2, 2.6, 104, 170, 0.9),
  oval("cream", 14.7, 11, 1.1, 0.85)
];

export default {
  id: "mp7-apricot-label",
  name: "Apricot Label",
  placement: [-10, 0.2, 0.91],
  palette, border, subject,
  surfaces: {}
};
