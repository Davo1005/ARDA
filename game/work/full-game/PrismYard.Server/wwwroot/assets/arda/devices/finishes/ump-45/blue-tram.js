import { cut, oval, line } from "../five-seven/paper.js";

// An original three-window streetcar sits below an overhead wire with a narrow rail leading away.
const palette = {
  ground: "#f3d5aa",
  body: "#357388",
  glass: "#aedbcc",
  rail: "#42465a",
  stripe: "#d57751",
};

const patches = [
...line("rail",[[-3,26],[27,24],[57,26],[101,23]],.65),
  ...line("rail",[[25,21],[29,24],[35,24],[32,21]],.8),
  cut("body",[[9,11],[11,19],[16,21],[41,21],[46,18],[47,10],[43,8],[15,8]]),
  ...[0,1,2].map(i=>cut("glass",[[14+i*9,15],[15+i*9,19],[21+i*9,19],[22+i*9,15]])),
  cut("stripe",[[11,12],[45,12],[45,10.5],[12,10.5]]),
  oval("rail",18,8.2,2.7,2.5), oval("rail",39,8.2,2.7,2.5),
  oval("glass",18,8.2,1,1), oval("glass",39,8.2,1,1),
  ...line("rail",[[4,5],[40,5],[56,8],[71,15],[99,15]],1),
  ...[0,1,2,3].flatMap(i=>line("stripe",[[55+i*10,8+i*1.4],[57+i*10,11+i*1.4]],1.2)),
];

const front = [
cut("body",[[17,8],[20,21],[29,24],[75,24],[82,20],[84,8]]),
  cut("glass",[[27,15],[29,21],[48,21],[48,15]]), cut("glass",[[54,15],[54,21],[73,21],[76,15]]),
  ...line("stripe",[[19,11],[82,11]],2),
];

export default {
  id: "ump-45-blue-tram", name: "Blue Tram", palette, patches, front,
  surfaces: {metal: "#5c6268", bevel: "#ada393", seam: "#3b4350"}
};
