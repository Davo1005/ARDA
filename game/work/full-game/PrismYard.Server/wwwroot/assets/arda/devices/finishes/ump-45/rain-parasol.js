import { cut, line } from "../five-seven/paper.js";

// A broad scalloped canopy and hooked handle shelter a pocket of still colour below slanting rain.
const palette = {
  ground: "#384362",
  rain: "#88b2bf",
  cloth: "#e4775c",
  light: "#ffc589",
  handle: "#eadfbf",
};

const patches = [
...[0,1,2,3,4,5,6].flatMap(i=>line("rain",[[4+i*14,27],[1+i*14,22]],.8)),
  ...[0,1,2].flatMap(i=>line("rain",[[57+i*15,17],[54+i*15,12]],1.1)),
  ...line("handle",[[30,21],[27,9],[25,7],[23,7],[22,9]],1.35),
  cut("cloth",[[11,14],[15,19],[21,22],[29,24],[36,22],[43,18],[48,13],[42,15],[37,13],[32,15],[27,13],[22,15],[17,13],[15,15]]),
  cut("light",[[17,15],[20,19],[25,22],[29,24],[26,20],[23,15],[22,15]]),
  cut("light",[[30,23],[35,21],[40,18],[42,15],[37,13],[34,19]]),
  ...line("handle",[[29,24],[30,26]],.85),
  ...line("rain",[[52,8],[63,8],[68,9],[80,9]],.8),
];

const front = [
cut("cloth",[[13,14],[28,20],[48,24],[66,22],[88,14],[76,15],[65,12],[52,15],[40,12],[28,15]]),
  ...line("handle",[[52,16],[48,7],[41,7]],1.8),
];

export default {
  id: "ump-45-rain-parasol", name: "Rain Parasol", palette, patches, front,
  surfaces: {metal: "#4d5267", bevel: "#a8a3a4", seam: "#2c344c"}
};
