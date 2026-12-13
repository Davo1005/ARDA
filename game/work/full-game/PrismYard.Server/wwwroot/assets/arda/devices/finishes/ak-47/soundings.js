import { cut, line, oval } from "../p250/illustration.js";

const subject = [
cut("main",[[.2,11],[2,13.5],[6,14.6],[11,13.6],[14,11],[16,11],[19.7,15],[19,11],[20,8.5],[16,9],[13,8],[10,6],[6,5],[2.5,6.5],[1,8.5]]),
  cut("light",[[1,8.4],[4,7.3],[7,7.4],[10.5,8.8],[8,6.4],[5,6],[2.6,6.7]]),
  cut("shadow",[[8,10],[11.6,9.5],[14,7.2],[11.3,7.1]]),
  oval("shadow",4.1,11.3,.52,.52),...line("spark",[[3,15],[2.6,17.5],[.8,18]],.57),
  ...line("spark",[[3,15],[4,17],[5.5,17.5]],.55)
];

const border = [
...[5,10,15].flatMap((y,i)=>line("shadow",[[0,y],[14,y+3],[25,y+1],[34,y+4]],.75)),
  ...[76,86,95].map((x,i)=>cut("light",[[x,8+i],[x+2,10+i],[x+6,10+i],[x+2,8.6+i]]))
];

export default {
  id: "ak-47-soundings", name: "Soundings",
  palette: {ground: "#25445c", shadow: "#396481", main: "#67abae", light: "#f0ddae", spark: "#e5a56c"},
  placement: [-6, 0.6, 1.06], subject, border, surfaces: {}
};
