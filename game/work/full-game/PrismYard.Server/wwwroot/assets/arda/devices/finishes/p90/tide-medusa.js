import { cut, line, oval, arc } from "../p250/illustration.js";

const subject = [
cut("main",[[2,11],[3.2,15],[6,17.8],[10,19],[15,17],[18,13],[18,11],[15,10],[12,11],[9,10],[6,11],[4,10]]),
  ...arc("light",10,13,5.6,3.8,45,152,.76),
  ...[[4,3],[8,-1],[12,2],[16,1]].flatMap(([x,k])=>line(k===-1?"spark":"main",[[x,11],[x-.8,8],[x+1,5.5],[x-1,2.4+k*.21]],.65))
];

const border = [
...line("shadow",[[0,5],[12,9],[23,8],[35,12],[49,10],[64,14],[84,12],[101,17]],2.3),
  ...[[15,18],[25,22],[74,7],[87,10],[94,22]].map(([x,y],i)=>oval("spark",x,y,1.3-i%2*.5,1.3-i%2*.5))
];

export default {
  id: "p90-tide-medusa", name: "Tide Medusa",
  palette: {ground: "#293859", shadow: "#694b7a", main: "#db91a8", light: "#f7d8a4", spark: "#76c9c0"},
  placement: [8, 1, 1.02], subject, border, surfaces: {}
};
