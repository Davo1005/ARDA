import { cut, oval, arc } from "./illustration.js";

const subject = [
cut("shadow",[[2,11],[4,14],[10,16],[16,14],[19,10],[17,5],[12,2],[6,3],[3,6]]),
  cut("main",[[2,12],[5,15],[11,15],[17,13],[17,9],[14,5],[9,4],[5,6]]),
  cut("spark",[[6,17],[10,15],[13,18],[12,15],[17,16],[13,13],[10,14],[8,12],[9,15]]),
  ...arc("light",8,10,4,3,134,230,.9), oval("light",14,11,.8,1.1)
];

const border = [
cut("shadow",[[0,0],[43,0],[34,4],[13,8],[0,17]]),
  ...[8,18,28].map((x,i)=>cut("spark",[[x,18+i],[x+6,19+i],[x+9,23+i],[x+4,22+i]]))
];

export default {
  id: "p250-persimmon-seal", name: "Persimmon Seal",
  palette: {ground: "#273d42", shadow: "#82474c", main: "#ec744c", light: "#f9ce87", spark: "#89ab7c"},
  placement: [10, 0, 1], subject, border, surfaces: {}
};
