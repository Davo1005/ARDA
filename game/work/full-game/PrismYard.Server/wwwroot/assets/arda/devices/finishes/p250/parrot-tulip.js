import { cut, line } from "./illustration.js";

const subject = [
...line("spark",[[8,1],[9,5],[11,11]],.95),
  cut("spark",[[9,4],[4,6],[2,10],[6,9],[9,7]]),
  cut("main",[[6,17],[10,15],[12,19],[13,15],[17,17],[15,11],[12,8],[9,9],[7,12]]),
  cut("light",[[12,17],[13,14],[16,16],[14,12],[12,10],[11,11]]),
  cut("shadow",[[5,15],[7,14],[10,12],[10,10],[7,12]])
];

const border = [
...line("spark",[[39,6],[52,8],[65,12],[81,15],[101,16]],1.0),
  ...[56,68,80].map((x,i)=>cut("shadow",[[x,9+i*2],[x+2,14+i*2],[x+8,16+i*2],[x+5,11+i*2]]))
];

export default {
  id: "p250-parrot-tulip", name: "Parrot Tulip",
  palette: {ground: "#efe2b9", shadow: "#ba5961", main: "#c83c4f", light: "#74335c", spark: "#397a69"},
  placement: [-11, 0.5, 1], subject, border, surfaces: {}
};
