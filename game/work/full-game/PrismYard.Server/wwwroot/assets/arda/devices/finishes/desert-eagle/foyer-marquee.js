import { cut, line, oval } from "../five-seven/paper.js";

const palette = {
  ground: "#592b42",
  frame: "#dfad69",
  black: "#302b3d",
  ruby: "#b85162",
  pearl: "#ffe8be"
};

const patches = [
  cut("black",[[4,9],[19,23],[44,23],[60,16],[46,7],[21,5]]),
  ...line("frame",[[5,9],[20,22],[43,22],[57,16],[45,9],[19,6],[5,9]],1.2),
  cut("ruby",[[18,13],[29,20],[40,15],[28,9]]),
  cut("pearl",[[25,14],[29,17],[33,14],[29,11]]),
  ...[10,18,26,34].map((x,i)=>oval("pearl",x+3,11+i*3,0.95,0.68)),
  ...line("frame",[[58,16],[69,16],[77,20],[97,20]],1.25),
  ...line("ruby",[[58,13],[73,13],[80,16],[102,16]],2.1),
  ...line("frame",[[58,10],[72,10],[79,13],[102,13]],0.8)
];

const front = [
  cut("frame",[[10,15],[49,27],[91,15],[50,3]]),
  cut("black",[[23,15],[49,23],[77,15],[50,7]]),
  cut("ruby",[[39,15],[50,19],[62,15],[50,11]])
];

export default {
  id: "desert-eagle-foyer-marquee",
  name: "Foyer Marquee",
  palette, patches, front,
  surfaces: {metal: "#65515b", bevel: "#bfa17a", polymer: "#583d4b"}
};
