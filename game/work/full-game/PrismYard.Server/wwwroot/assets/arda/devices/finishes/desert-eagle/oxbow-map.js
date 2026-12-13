import { cut, line } from "../five-seven/paper.js";

const palette = {
  ground: "#cbbf92",
  bank: "#68744f",
  river: "#345f70",
  shoal: "#73aca2",
  reeds: "#f2dfae"
};

const patches = [
  cut("bank",[[-4,2],[16,5],[25,11],[37,8],[55,0],[-4,0]]),
  cut("bank",[[40,30],[52,20],[61,19],[72,22],[94,22],[106,27],[106,30]]),
  ...line("river",[[-4,18],[11,17],[21,12],[29,12],[36,17],[34,22],[27,22],[26,19],[29,16],[37,12],[49,11],[62,15],[77,16],[105,12]],3.6),
  ...line("shoal",[[38,12],[49,11],[62,15],[77,16],[100,12.8]],1),
  ...[10,13,16].flatMap(x=>line("reeds",[[x,4],[x+2,8]],0.7)),
  ...line("reeds",[[52,24],[60,20],[73,24],[89,24]],0.7)
];

const front = [
  ...line("river",[[0,18],[27,13],[42,9],[60,13],[62,20],[49,22],[43,18],[53,13],[77,10],[100,13]],4),
  ...line("shoal",[[63,12],[79,10],[100,13]],1)
];

export default {
  id: "desert-eagle-oxbow-map",
  name: "Oxbow Map",
  palette, patches, front,
  surfaces: {metal: "#737966", bevel: "#afb295", polymer: "#606754"}
};
