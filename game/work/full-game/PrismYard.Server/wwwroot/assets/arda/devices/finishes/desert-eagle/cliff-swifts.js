import { cut, oval } from "../five-seven/paper.js";

const palette = {
  ground: "#dc8569",
  cloud: "#efb78b",
  light: "#ffe4a5",
  wing: "#263746",
  shade: "#4c5365"
};

const patches = [
  oval("light",22,21,8,7,18),
  cut("cloud",[[-2,13],[10,15],[28,15],[34,16],[48,16],[43,13]]),
  cut("wing",[[15,11],[28,17],[35,16],[42,19],[56,21],[43,15],[37,12],[36,9],[33,13],[28,14]]),
  cut("shade",[[51,11],[60,15],[65,14],[72,17],[83,18],[70,14],[65,11],[63,10],[61,12]]),
  cut("wing",[[78,13],[85,15],[88,14],[95,17],[101,17],[91,14],[88,12],[86,13]])
];

const front = [
  oval("light",51,16,24,10,18),
  cut("wing",[[6,10],[32,18],[48,14],[61,19],[94,22],[61,14],[49,8],[43,12],[32,15]])
];

export default {
  id: "desert-eagle-cliff-swifts",
  name: "Cliff Swifts",
  palette, patches, front,
  surfaces: {metal: "#765b59", bevel: "#c7a587", polymer: "#534c50"}
};
