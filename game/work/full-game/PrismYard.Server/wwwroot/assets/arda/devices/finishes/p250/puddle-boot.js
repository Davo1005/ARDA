import { cut, line } from "./illustration.js";

const subject = [
cut("shadow",[[4,17],[14,17],[13,9],[16,7],[19,6],[19,3],[3,3],[4,7]]),
  cut("main",[[5,17],[13,17],[12,9],[14,7],[18,6],[18,4],[4,4],[5,8]]),
  cut("light",[[5,15],[13,15],[13,17],[5,17]]),
  ...line("shadow",[[7.5,13],[7.4,8],[6.7,6]],.65),
  ...line("spark",[[1,2],[5,1.7],[15,1.7],[20,2.5]],.6)
];

const border = [
...[9,22,70,86].map((x,i)=>cut("spark",[[x,22-i%2*4],[x+2,26-i%2*4],[x+2.8,23-i%2*4],[x+1.5,21-i%2*4]])),
  ...line("shadow",[[0,6],[16,7],[29,5],[46,7],[68,4],[99,5]],1.35)
];

export default {
  id: "p250-puddle-boot", name: "Puddle Boot",
  palette: {ground: "#243d55", shadow: "#354f68", main: "#e8aa43", light: "#f6e2a0", spark: "#70bec5"},
  placement: [6, -1, 1], subject, border, surfaces: {}
};
