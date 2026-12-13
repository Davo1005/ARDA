import { cut, line } from "../p250/illustration.js";

const subject = [
cut("shadow",[[.5,6],[19.5,7],[16,3.6],[5,3.6]]),
  ...line("shadow",[[8.8,6.2],[9.5,18.6]],.67),
  cut("light",[[10.1,18.1],[18.5,8.3],[10,9.2]]),
  cut("main",[[8.9,16.8],[8.1,8.6],[2.4,7.9]]),
  cut("spark",[[9.5,18.9],[14,18.1],[9.5,17.4]]),
  ...line("light",[[2,2.2],[6,2.5],[11,1.8],[16.7,2.5]],.6)
];

const border = [
cut("main",[[1,21],[25,27],[36,26],[14,20]]),
  ...line("spark",[[65,6],[74,8],[81,6.8],[92,9.1],[101,8.3]],1.45),
  ...line("shadow",[[76,4],[86,6],[96,4.8]],.7)
];

export default {
  id: "ak-47-lateen-letter", name: "Lateen Letter",
  palette: {ground: "#8b5c58", shadow: "#324552", main: "#e2ab72", light: "#f9e2b6", spark: "#79b3ad"},
  placement: [-7, 1, 1.08], subject, border, surfaces: {}
};
