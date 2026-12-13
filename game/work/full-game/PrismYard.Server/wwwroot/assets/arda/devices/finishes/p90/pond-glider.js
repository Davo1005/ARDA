import { cut, line, oval, arc } from "../p250/illustration.js";

const subject = [
cut("main",[[9,10],[4,14],[0,17],[2,18],[7,16],[11,12]]),
  cut("light",[[10,11],[6,17],[5,20],[8,19],[12,13]]),
  cut("main",[[10,10],[15,8],[20,8],[19,6],[14,6]]),
  cut("light",[[11,10],[16,11],[20,14],[19,15],[15,14]]),
  ...line("spark",[[3,4],[8,8],[13,12],[15,14]],1.05),oval("spark",15.3,14.6,1.2,1.15)
];

const border = [
...arc("shadow",16,15,12,7,15,315,.8),...arc("main",16,15,7,4,50,240,.85),
  ...arc("shadow",79,7,14,5,5,178,1.1),...line("light",[[81,20],[86,22],[94,22]],.65)
];

export default {
  id: "p90-pond-glider", name: "Pond Glider",
  palette: {ground: "#293d61", shadow: "#416878", main: "#8ec8bb", light: "#f3d396", spark: "#ed8c69"},
  placement: [8, 1, 1.08], subject, border, surfaces: {}
};
