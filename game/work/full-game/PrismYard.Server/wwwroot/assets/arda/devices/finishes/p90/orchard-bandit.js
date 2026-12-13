import { cut, line, oval } from "../p250/illustration.js";

const subject = [
cut("main",[[1,18],[6,16],[10,17],[14,16],[19,18],[18,12],[17,8],[10,3],[3,8],[2,12]]),
  cut("light",[[2,16],[5,14],[3,13]]), cut("light",[[18,16],[17,13],[15,14]]),
  cut("shadow",[[2,12],[7,13],[10,10],[13,13],[18,12],[15,8],[12,8],[10,6],[8,8],[5,8]]),
  oval("light",6.6,11,.9,.8),oval("light",13.4,11,.9,.8),
  cut("shadow",[[8,6],[12,6],[10,4]])
];

const border = [
...[8,15,22].map((x,i)=>cut("spark",[[x,4+i*2],[x+2,12+i*2],[x+5,13+i*2],[x+4,7+i*2]])),
  ...line("shadow",[[65,7],[76,11],[86,10],[101,16]],2.1)
];

export default {
  id: "p90-orchard-bandit", name: "Orchard Bandit",
  palette: {ground: "#37575b", shadow: "#293342", main: "#d29972", light: "#ebd7b8", spark: "#9eb969"},
  placement: [2, 0.4, 1.08], subject, border, surfaces: {}
};
