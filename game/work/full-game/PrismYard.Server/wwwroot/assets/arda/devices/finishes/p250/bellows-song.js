import { cut, line, oval } from "./illustration.js";

const subject = [
cut("shadow",[[1,4],[5,3],[18,10],[19,15],[15,17],[2,11]]),
  cut("main",[[2,4],[6,4],[6,14],[2,13]]),
  cut("main",[[15,9],[19,11],[19,17],[15,16]]),
  ...[0,1,2,3].map(i=>cut("light",[[6+i*2,5+i],[7+i*2,6+i],[7+i*2,14+i*.45],[6+i*2,13+i*.45]])),
  ...[6,8.2,10.4].map(y=>oval("spark",3.7,y,.55,.6,8))
];

const border = [
...line("spark",[[0,19],[18,19],[28,25],[39,25]],1.1),
  ...line("main",[[63,4],[78,4],[87,10],[100,10]],1.7)
];

export default {
  id: "p250-bellows-song", name: "Bellows Song",
  palette: {ground: "#4e3047", shadow: "#202d44", main: "#df8f61", light: "#f3d8a3", spark: "#6eaaa5"},
  placement: [-8, 1, 1.02], subject, border, surfaces: {}
};
