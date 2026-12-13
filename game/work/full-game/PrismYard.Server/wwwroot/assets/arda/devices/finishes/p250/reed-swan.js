import { cut, line, oval } from "./illustration.js";

const subject = [
cut("main",[[0,11],[5,9],[10,8],[12,10],[13,14],[13,17],[15,19],[18,18],[19,16],[16,16],[15,14],[15,10],[13,5],[9,3],[4,5]]),
  cut("light",[[2,10],[7,9],[10,7],[12,8],[10,5],[6,5]]),
  cut("spark",[[17,17],[19,16],[21,14],[17,15]]),
  oval("shadow",16.4,17,.55,.45,8)
];

const border = [
...line("shadow",[[0,5],[12,7],[23,6],[36,8],[55,5],[78,7],[99,5]],1.1),
  ...[73,79,86].flatMap((x,i)=>line("main",[[x,5],[x+2,12+i*2],[x+4,17+i]],.75))
];

export default {
  id: "p250-reed-swan", name: "Reed Swan",
  palette: {ground: "#28424e", shadow: "#56766f", main: "#e8dfbb", light: "#fff0c8", spark: "#e79566"},
  placement: [-6, 0, 1.04], subject, border, surfaces: {}
};
