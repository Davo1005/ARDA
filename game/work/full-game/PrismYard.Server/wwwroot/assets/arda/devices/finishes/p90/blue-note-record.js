import { cut, line, oval, arc } from "../p250/illustration.js";

const subject = [
oval("shadow",10,10,8.7,8.5,24),
  ...arc("main",10,10,7.4,7.15,12,278,.55),...arc("main",10,10,5.8,5.6,141,410,.45),
  oval("spark",10,10,3.4,3.2,16),oval("light",10,10,.76,.76),
  ...line("light",[[19,17],[17.2,17],[15.7,10],[13.3,7]],.73),
  cut("main",[[12.9,6.5],[14.5,7.8],[15,7.2],[13.4,5.9]])
];

const border = [
...[6,11,17,24,32].map((x,i)=>cut("light",[[x,7],[x+1.7,7],[x+1.7,10+[2,7,11,5,3][i]],[x,10+[2,7,11,5,3][i]]])),
  ...line("shadow",[[67,14],[76,14],[79,20],[82,6],[85,16],[88,14],[100,14]],.92)
];

export default {
  id: "p90-blue-note-record", name: "Blue Note Record",
  palette: {ground: "#d68660", shadow: "#293549", main: "#41456f", light: "#efce8a", spark: "#84bbad"},
  placement: [-1, 0, 0.99], subject, border, surfaces: {}
};
