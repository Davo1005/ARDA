import { cut, line, oval, arc } from "../p250/illustration.js";

const subject = [
...[4.8,9,14.7].flatMap(x=>[oval("spark",x,3.9,1.7,1.5),oval("shadow",x,3.9,.58,.52)]),
  ...line("shadow",[[2.4,5.3],[15.6,5.3],[17.6,6.1]],1.15),
  cut("main",[[3,6.5],[3.6,16.8],[8.8,16.8],[10,11],[13,9.5],[17.1,8.8],[18.5,7.6],[17.2,6.3]]),
  cut("light",[[3.7,15],[4,16.7],[8.8,16.7],[9.2,15]]),
  ...[0,1,2].flatMap(i=>line("light",[[7.7+i*.6,13.7-i*1.45],[9.4+i*.74,14.2-i*1.45]],.55)),
  ...line("spark",[[3,6.6],[15.6,6.6],[18.1,7.4]],.65)
];

const border = [
...[6,12,18].flatMap((y,i)=>line(i%2?"main":"light",[[0,y],[15,y+3],[26,y+2]],.68)),
  ...arc("spark",83,14,8,6,208,485,1.35)
];

export default {
  id: "ak-47-jam-skate", name: "Jam Skate",
  palette: {ground: "#613f61", shadow: "#333f54", main: "#c57589", light: "#f3d9ab", spark: "#83c4b9"},
  placement: [-12, -0.2, 1], subject, border, surfaces: {}
};
