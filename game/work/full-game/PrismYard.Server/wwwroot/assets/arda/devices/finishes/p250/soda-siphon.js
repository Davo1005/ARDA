import { cut, line, oval, arc } from "./illustration.js";

const subject = [
cut("main",[[6,3],[5,5],[5,10],[7,13],[8,15],[12,15],[13,12],[15,10],[15,5],[13,3]]),
  cut("light",[[8,15],[8,17],[11,18],[15,18],[17,16],[14,16],[13,17],[10,17],[10,15]]),
  ...line("light",[[7,5],[6.8,8.8],[8.1,11.7]],.67),
  oval("spark",11,7,2.8,2.2,12),
  ...line("light",[[9.2,6.4],[11,8],[12.8,7.4]],.42)
];

const border = [
...[[8,11,2.5],[16,17,1.6],[24,22,2.2],[75,7,1.8],[85,14,3],[94,22,1.7]].map(([x,y,r])=>oval("shadow",x,y,r,r)),
  ...arc("light",85,14,3,3,40,140,.65)
];

export default {
  id: "p250-soda-siphon", name: "Soda Siphon",
  palette: {ground: "#1c4954", shadow: "#296579", main: "#65bfb3", light: "#fbdfa4", spark: "#de8869"},
  placement: [-4, 1, 1], subject, border, surfaces: {}
};
