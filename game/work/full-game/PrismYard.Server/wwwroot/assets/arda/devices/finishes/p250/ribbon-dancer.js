import { cut, line, oval } from "./illustration.js";

const subject = [
...line("main",[[1,4],[4,8],[8,10],[12,10],[16,8],[16,6],[14,5],[12,6],[13,9],[17,13],[19,16]],1.15),
  oval("light",9.2,15.8,1.24,1.35),
  cut("spark",[[8.4,14],[10.1,14],[10.7,11.5],[13,9],[10,9],[8,10.4]]),
  ...line("light",[[9.2,13.4],[6.5,12.2],[4.4,14]],.7),
  ...line("light",[[10,13.4],[12.4,15],[14.5,17.4]],.62),
  ...line("light",[[9.2,10],[7.4,7],[5,5.6]],.72),
  ...line("light",[[10.4,10],[11.7,7],[11.5,3]],.7)
];

const border = [
...line("shadow",[[0,20],[10,24],[23,23],[31,17],[30,12],[25,11],[23,15],[27,20],[41,23]],1.4),
  ...line("spark",[[71,7],[82,8],[88,11],[99,12]],.93)
];

export default {
  id: "p250-ribbon-dancer", name: "Ribbon Dancer",
  palette: {ground: "#282f50", shadow: "#a04a71", main: "#eb8976", light: "#f9e2ac", spark: "#7dd1c0"},
  placement: [3, 0, 1.02], subject, border, surfaces: {}
};
