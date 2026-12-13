import { cut, line, oval } from "../p250/illustration.js";

const subject = [
cut("main",[[1,6],[1,14],[12,14],[17,12],[20,8],[20,6]]),
  ...[3,6,9].map(x=>cut("light",[[x,10],[x,12.8],[x+1.8,12.8],[x+1.8,10]])),
  cut("spark",[[12,10],[12,12.7],[16.2,11.8],[18.4,9.6]]),
  ...line("shadow",[[1,7.2],[19,7.2]],.7),oval("light",17.8,8.2,.9,.5),
  ...[5,15].map(x=>oval("shadow",x,5.7,1.3,1.1))
];

const border = [
...line("spark",[[0,10],[18,10],[24,14],[33,14]],1.35),
  ...line("main",[[61,8],[75,8],[82,13],[100,13]],1.6),
  ...[72,82,92].map((x,i)=>oval("light",x,20+i%2,1,1))
];

export default {
  id: "p90-night-platform", name: "Night Platform",
  palette: {ground: "#233a56", shadow: "#182d40", main: "#cd7664", light: "#fad999", spark: "#7dbdc1"},
  placement: [-5, 0, 1.08], subject, border, surfaces: {}
};
