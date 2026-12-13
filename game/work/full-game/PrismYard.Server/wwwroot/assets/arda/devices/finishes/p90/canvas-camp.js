import { cut, line, oval } from "../p250/illustration.js";

const subject = [
cut("main",[[1,4],[9,16],[11,17],[19,5],[15,3]]),
  cut("light",[[1,4],[9,16],[7,5]]),
  cut("shadow",[[8,5],[11,13],[15,4]]),
  ...line("light",[[9.3,15.5],[10.9,17.9]],.52),
  ...line("spark",[[1,3],[4,3.7],[7,4],[15,3.2],[19.4,4.7]],.56)
];

const border = [
cut("shadow",[[0,6],[13,17],[18,12],[23,18],[39,5]]),
  ...[68,76,87].map((x,i)=>cut("spark",[[x,7],[x+3,14+i%2*4],[x+6,7]])),
  oval("light",86,23,2.7,2.7)
];

export default {
  id: "p90-canvas-camp", name: "Canvas Camp",
  palette: {ground: "#453e63", shadow: "#34354c", main: "#d77c58", light: "#f4cd89", spark: "#91b49e"},
  placement: [0, 0, 1.13], subject, border, surfaces: {}
};
