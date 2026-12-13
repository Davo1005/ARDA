import { cut, line, oval } from "../five-seven/paper.js";

const palette = {
  ground: "#e8cda8",
  stamp: "#40847d",
  edge: "#fff0cf",
  sun: "#ed9663",
  ink: "#48485e"
};

const patches = [
  cut("edge",[[12,7],[42,6],[44,24],[14,25]]),
  ...[0,1,2,3,4,5,6].flatMap(i=>[oval("ground",14.2+i*4.2,6.8-i*.13,1,.75),oval("ground",15+i*4.2,25-i*.13,1,.75)]),
  cut("stamp",[[16,9],[40,8.4],[41,21.7],[17,22.6]]),
  oval("sun",32,17,4.2,3.65),cut("edge",[[17,9.5],[23,16],[27,13],[32,17],[40,9.4]]),
  ...[0,1,2].flatMap(i=>line("ink",[[38,10+i*3],[49,11+i*3],[57,15+i*3],[65,16+i*3],[76,13+i*3],[89,14+i*3],[104,19+i*3]],.8)),
  cut("sun",[[2,9],[7,11],[9,8],[4,6]])
];

const front = [
  cut("edge",[[15,5],[83,5],[83,25],[15,25]]),cut("stamp",[[21,8],[77,8],[77,22],[21,22]]),
  oval("sun",55,16,8,4.8),cut("edge",[[23,8],[39,17],[48,13],[56,17],[74,8]])
];

export default {
  id: "tec-9-prism-post",
  name: "Prism Post",
  palette, patches, front,
  surfaces: {metal: "#797261", bevel: "#baa889", polymer: "#68685d"}
};
