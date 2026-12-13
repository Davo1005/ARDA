import { cut, line, star } from "./panel-paint.js";

// A knit cuff and an offset thumb make a soft silhouette against diagonal snow.
const palette = {
  ground: "#356373",
  wool: "#df6662",
  cuff: "#f1a887",
  ice: "#c1e5d8",
  shadow: "#804c61"
};

const border = [
  ...line("ice", [[1, 24], [13, 18]], 1),
  ...line("ice", [[13, 28], [24, 23]], 0.7),
  ...line("cuff", [[74, 10], [86, 5]], 0.8),
  star("ice", 15, 13, 2.8, 3.2, 4),
  star("ice", 88, 18, 3.1, 4, 4),
  star("cuff", 75, 23, 1.6, 2.3, 4)
];

const subject = [
  cut("shadow", [[3, 3], [8, 1], [12, 2], [13, 5], [17.3, 9], [18.7, 12], [17.1, 13.4], [14.4, 12], [14.7, 16.8], [12.4, 19], [8, 19.1], [5.4, 17], [4.8, 10]]),
  cut("wool", [[4, 5], [8.4, 3], [11, 4.2], [12.4, 7.4], [16.5, 10.2], [17.8, 12], [16.8, 12.8], [13.2, 10.4], [13.6, 16.3], [11.8, 18], [8.5, 18.3], [6, 16.4]]),
  cut("cuff", [[2.4, 5.5], [11.8, 2.6], [12.6, 4.6], [3.3, 7.7]]),
  ...line("shadow", [[4.5, 6.7], [4, 5.3]], 0.55),
  ...line("shadow", [[7, 5.8], [6.5, 4.5]], 0.55),
  ...line("shadow", [[9.5, 5.1], [9, 3.8]], 0.55),
  star("ice", 9.7, 12.6, 2.3, 3, 4)
];

export default {
  id: "mp7-snow-mitten",
  name: "Snow Mitten",
  placement: [7, -0.3, 0.99],
  palette, border, subject,
  surfaces: {}
};
