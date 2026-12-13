import { cut, line, oval } from "../p250/illustration.js";

const subject = [
cut("main",[[2,8],[3,11],[5,14],[9,16],[12,16],[16,14],[18,11],[18.6,8]]),
  cut("shadow",[[6,8],[7,12],[10.6,16],[12,16],[10.2,12.5],[9.2,8]]),
  cut("light",[[2.8,7.9],[18,7.9],[18,4],[2.8,4]]),
  ...[5,9,13].map(x=>cut("shadow",[[x,5],[x,6.7],[x+1.6,6.7],[x+1.6,5]])),
  ...line("spark",[[1,3.6],[19.7,3.6]],.73),
  oval("spark",3,16.8,1.12,1.12,10)
];

const border = [
...line("shadow",[[0,10],[12,15],[24,12],[33,17],[45,14],[54,17]],1.1),
  ...line("light",[[73,13],[79,18],[86,16],[93,21]],.4),
  ...[[73,13],[79,18],[86,16],[93,21]].map(([x,y],i)=>oval("light",x,y,.8+i%2*.45,.8+i%2*.45))
];

export default {
  id: "ak-47-high-desert-dome", name: "High Desert Dome",
  palette: {ground: "#343957", shadow: "#544768", main: "#8b9eaa", light: "#e8ce97", spark: "#e3a076"},
  placement: [-2, 1, 1.11], subject, border, surfaces: {}
};
