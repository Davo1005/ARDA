import { cut, line, oval } from "./illustration.js";

const subject = [
cut("main",[[1,8],[20,8],[17,4],[6,4]]),
  cut("light",[[4,9],[6,13],[15,13],[18,9]]),
  cut("spark",[[7,13],[8,16],[12,16],[13,13]]),
  ...[7,10,13].map(x=>cut("shadow",[[x,10],[x+.3,12],[x+1.6,12],[x+1.6,10]])),
  ...line("light",[[0,3],[5,2],[11,3],[16,2],[20,3]],.64)
];

const border = [
oval("spark",17,19,6,5,16), oval("ground",19,21,4.8,4.3,16),
  ...line("light",[[0,7],[15,8],[32,7]],.65),
  ...line("spark",[[65,6],[75,5],[87,7],[100,5]],1.2)
];

export default {
  id: "p250-last-ferry", name: "Last Ferry",
  palette: {ground: "#374665", shadow: "#293751", main: "#df6857", light: "#f3daa5", spark: "#75bdbe"},
  placement: [8, 0, 1.05], subject, border, surfaces: {}
};
