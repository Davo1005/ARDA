import { cut, line, oval } from "../five-seven/paper.js";

const palette = {
  ground: "#e7c774",
  night: "#303f59",
  reed: "#d88a54",
  white: "#f3e9c9",
  teal: "#488c83"
};

const patches = [
  cut("night",[[1,4],[8,20],[24,26],[38,24],[32,18],[16,14],[10,5]]),
  ...[0,1,2,3,4].map(i=>cut("white",[[8+i*4,10+i*1.7],[10+i*4,16+i*1.7],[13+i*4,17+i*1.7],[11+i*4,10.7+i*1.7]])),
  ...line("reed",[[39,24],[40,15],[38,10],[32,9],[29,12],[30,15]],2.7),
  cut("reed",[[26,17],[35,18],[30,13]]),
  ...line("teal",[[47,12],[60,12],[70,17],[95,17]],1),
  ...line("night",[[53,9],[65,9],[75,14],[101,14]],1),
  oval("night",61,15,2.8,1.8),...line("night",[[63,15],[63,21],[68,20]],1.1)
];

const front = [
  cut("night",[[14,6],[24,24],[81,24],[70,6]]),
  ...[0,1,2,3].map(i=>cut("white",[[22+i*12,8],[28+i*12,21],[35+i*12,21],[29+i*12,8]]))
];

export default {
  id: "desert-eagle-blue-note",
  name: "Blue Note",
  palette, patches, front,
  surfaces: {metal: "#5e5756", bevel: "#c09c69", polymer: "#58515b"}
};
