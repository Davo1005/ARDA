import { cut, line, oval } from "./illustration.js";

const subject = [
cut("main",[[4,3],[4,10],[7,12],[7,15],[13,15],[13,12],[16,10],[16,3]]),
  cut("light",[[6,5],[6,9],[14,9],[14,5]]),
  cut("shadow",[[7,15],[13.5,15],[13.5,17],[7,17]]),
  ...line("main",[[7,7],[9,8],[11,6],[13,7]],.55),
  cut("spark",[[12,12],[13,16],[18,20],[17,16]]),
  ...line("light",[[11,11],[16.7,18.5]],.38)
];

const border = [
...line("light",[[0,12],[15,19],[22,18],[26,14],[20,11],[16,13],[19,17],[33,21]],.85),
  ...[75,81,94].map((x,i)=>oval("shadow",x,7+i*1.9,1.5-i*.3,1.1-i*.18))
];

export default {
  id: "p250-ink-post", name: "Ink Post",
  palette: {ground: "#c88068", shadow: "#414062", main: "#344d69", light: "#f2dbaa", spark: "#7cc4bb"},
  placement: [12, -0.4, 1], subject, border, surfaces: {}
};
