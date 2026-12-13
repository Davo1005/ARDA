import { cut, line } from "../p250/illustration.js";

const subject = [
cut("main",[[2,3],[4,3],[4,18],[2,18]]),
  cut("main",[[16,3],[18,3],[18,18],[16,18]]),
  ...[5,15.9].map(y=>cut("main",[[1,y],[19,y],[19,y+1.1],[1,y+1.1]])),
  ...[5.4,7.2,9.1,11,12.9,14.7].flatMap(x=>line("light",[[x,5.5],[x,15.9]],.44)),
  ...[6.8,8.4,10].flatMap((y,i)=>line(i%2?"main":"spark",[[4.7,y],[8.5,y+.55],[12,y-.3],[15.3,y+.35]],.94)),
  cut("spark",[[5.5,11.8],[9.5,13.6],[15.6,13.6],[12.7,12]]),
  ...line("shadow",[[8.4,12.6],[12.2,13.1]],.38)
];

const border = [
...[4,9,14,19].flatMap(y=>line("shadow",[[0,y],[12,y],[21,y+4],[32,y+4]],1)),
  ...[71,78,85].map((x,i)=>cut(i%2?"main":"spark",[[x,9],[x+3,12],[x+6,9],[x+3,6]]))
];

export default {
  id: "ak-47-shuttle-loom", name: "Shuttle Loom",
  palette: {ground: "#304b59", shadow: "#27384a", main: "#b7805d", light: "#f1cf90", spark: "#80b5a7"},
  placement: [-12, 0.3, 1.07], subject, border, surfaces: {}
};
