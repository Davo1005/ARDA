import { cut, line, oval, star } from "../mp7/panel-paint.js";

// Curtains draw back on a miniature stage, with incandescent bulbs stepping down the long edge.
const palette = {
  ground: "#3a344c",
  velvet: "#c45561",
  gold: "#e8ad63",
  lining: "#edc8a5",
  dark: "#633a50"
};

const border = [
  cut("velvet", [[42, 14], [56, 15], [72, 20], [89, 21], [100, 25], [100, 22], [84, 18], [69, 17], [55, 12]]),
  ...line("gold", [[48, 13], [71, 18], [88, 19], [100, 23]], 0.9),
  oval("lining", 57, 15, 1, 0.9),
  oval("lining", 68, 18, 1, 0.9),
  oval("lining", 80, 19, 1, 0.9),
  oval("lining", 93, 21, 1, 0.9)
];

const subject = [
  cut("gold", [[1, 2], [1, 16], [4, 18.8], [16.4, 18.8], [19, 16], [19, 2], [17.8, 2], [17.8, 15.4], [15.5, 17.3], [4.6, 17.3], [2.3, 15.4], [2.3, 2]]),
  cut("dark", [[2, 3], [2, 16.2], [9.3, 16.2], [8.2, 13.9], [5.2, 10.7], [4.1, 9.3], [5.8, 3]]),
  cut("velvet", [[2, 3], [2, 16.7], [8, 16.7], [7.2, 14], [4.2, 11], [3.4, 9.7], [4.7, 3]]),
  cut("velvet", [[18, 3], [15, 3], [16.2, 9.8], [13.2, 12.8], [11.1, 16.7], [18, 16.7]]),
  ...line("lining", [[2.7, 9.7], [4.3, 9.2]], 0.65),
  ...line("lining", [[15.7, 9.1], [17.6, 9.7]], 0.65),
  cut("gold", [[2, 2], [18, 2], [17, 3.2], [3, 3.2]]),
  star("lining", 10.1, 10.4, 2.3, 3, 4)
];

export default {
  id: "famas-velvet-marquee",
  name: "Velvet Marquee",
  placement: [-5, 0.4, 1.06],
  palette, border, subject,
  surfaces: {}
};
