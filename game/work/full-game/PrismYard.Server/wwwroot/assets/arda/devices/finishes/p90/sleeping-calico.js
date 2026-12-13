import { cut, line, oval, arc } from "../p250/illustration.js";

const subject = [
oval("light",10,9,8,4.9,16),
  cut("spark",[[2,9],[4,13],[8,14],[9,12],[7,10],[8,8],[5,7]]),
  cut("main",[[10,11],[11,16],[13,14],[16,14],[19,16],[18.5,10],[16,8],[12,8]]),
  ...line("shadow",[[12,11],[13.2,10.6],[14,11]],.42),
  ...line("shadow",[[15.4,11],[16.4,10.6],[17.4,11.1]],.42),
  ...arc("spark",9,8,6.6,3.3,170,355,1.45)
];

const border = [
...line("shadow",[[0,8],[12,6],[20,7],[30,6]],.95),
  ...[75,87].flatMap((x,i)=>[oval("main",x,10+i*7,2.4,1.6),
    ...[-1.7,0,1.7].map(k=>oval("light",x+k,12.4+i*7+.4*(k===0),.62,.75))])
];

export default {
  id: "p90-sleeping-calico", name: "Sleeping Calico",
  palette: {ground: "#6b7874", shadow: "#353b46", main: "#d4a276", light: "#f2dfbc", spark: "#c47452"},
  placement: [5, -1, 1.08], subject, border, surfaces: {}
};
