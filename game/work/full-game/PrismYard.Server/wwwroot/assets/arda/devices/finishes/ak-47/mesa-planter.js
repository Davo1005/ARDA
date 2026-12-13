import { cut, line, oval } from "../p250/illustration.js";

const subject = [
cut("main",[[9,7],[9,10],[6,10],[4,12],[4,15],[5.3,16],[6.4,15],[6.4,12.7],[9,12.2],[9,17.1],[10.4,18.8],[12,17.4],[12,13.6],[14.3,14],[14.3,16.7],[15.6,17.7],[16.5,16.7],[16.5,13],[15,11.6],[12,11.2],[12,7]]),
  ...line("light",[[10.6,16.7],[10.6,8]],.53),
  cut("spark",[[5.9,7.5],[15,7.5],[13.9,2.7],[7.3,2.7]]),
  ...line("shadow",[[5.6,7.3],[15.4,7.3]],1.15)
];

const border = [
cut("light",[[0,6],[12,10],[20,9],[31,13],[39,12],[39,8],[21,5],[0,3]]),
  oval("spark",82,17,5,4.8,16),...line("shadow",[[71,9],[79,10],[88,9],[99,12]],.95)
];

export default {
  id: "ak-47-mesa-planter", name: "Mesa Planter",
  palette: {ground: "#e5c49b", shadow: "#874f45", main: "#527d6a", light: "#b1bb89", spark: "#c66d54"},
  placement: [-7, 0, 1.02], subject, border, surfaces: {}
};
