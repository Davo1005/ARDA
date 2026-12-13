import { cut, line } from "../p250/illustration.js";

const subject = [
cut("main",[[1,11],[3,15],[6,17],[11,18],[15,17],[18,15],[20,11],[17,12],[15,10],[12,12],[9,10],[7,12],[4,10]]),
  cut("light",[[10,17.8],[13,16],[15,13],[15,11],[12,12]]),
  ...line("shadow",[[10.6,11.4],[10.6,4],[9.5,2.5],[7.9,2.5],[7.1,3.7]],.8),
  ...line("shadow",[[10.5,18],[10.5,19.2]],.6)
];

const border = [
...[3,11,20,28,75,84,93].flatMap((x,i)=>line("spark",[[x,21-i%3*3],[x+2.2,25-i%3*3]],.9)),
  ...line("shadow",[[0,4],[14,4.5],[25,4],[35,5]],.7)
];

export default {
  id: "p90-rain-parasol", name: "Rain Parasol",
  palette: {ground: "#c9d5bf", shadow: "#395767", main: "#c15461", light: "#f2c995", spark: "#78a69d"},
  placement: [7, 0, 1.1], subject, border, surfaces: {}
};
