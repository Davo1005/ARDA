import { cut, line } from "./illustration.js";

const subject = [
cut("main",[[6,2],[7.8,11],[12.2,11],[14,2]]),
  cut("light",[[7,5],[13.3,6.5],[12.9,8.1],[7.4,6.7]]),
  cut("shadow",[[6,11],[14,11],[14,12],[6,12]]),
  cut("light",[[7.5,12],[7.5,15.9],[12.5,15.9],[12.5,12]]),
  ...line("main",[[10,12],[10,16]],.6),
  cut("main",[[5.7,16],[10,19],[14.3,16]])
];

const border = [
cut("shadow",[[0,13],[42,18],[42,15],[0,5]]),
  cut("spark",[[58,19],[100,25],[100,22],[58,17]]),
  ...line("main",[[0,4],[13,5],[28,4]],1)
];

export default {
  id: "p250-harbor-lantern", name: "Harbor Lantern",
  palette: {ground: "#204758", shadow: "#386578", main: "#da9158", light: "#ffdc8d", spark: "#96cfcb"},
  placement: [3, 1, 1.1], subject, border, surfaces: {}
};
