import { cut, line, oval } from "../five-seven/paper.js";

// Four asymmetrical folded vanes meet at a brass pin, then shed smaller coloured scraps.
const palette = {
  ground: "#204a51",
  red: "#dc5b46",
  cream: "#f3dca2",
  blue: "#72a8b2",
  shadow: "#326c6f",
};

const patches = [
...line("cream",[[26,13],[13,1]],1.5),
  cut("red",[[27,15],[16,17],[13,25],[23,24]]), cut("cream",[[27,15],[23,24],[28,21]]),
  cut("blue",[[27,15],[31,25],[40,23],[35,16]]), cut("cream",[[27,15],[35,16],[32,13]]),
  cut("red",[[27,15],[38,12],[36,4],[29,9]]), cut("shadow",[[27,15],[29,9],[25,9]]),
  cut("blue",[[27,15],[22,5],[15,9],[20,14]]), oval("cream",27,15,1.4,1.4,8),
  ...[0,1,2].flatMap(i=>[
    cut(i%2?"cream":"blue",[[45+i*15,12+i],[51+i*15,18+i],[55+i*15,17+i],[50+i*15,13+i]]),
    cut("red",[[50+i*15,21+i],[54+i*15,22+i],[52+i*15,19+i]])]),
];

const front = [
cut("red",[[50,15],[20,18],[28,25],[42,22]]), cut("blue",[[50,15],[64,24],[82,20],[63,14]]),
  cut("cream",[[50,15],[74,10],[61,5],[49,9]]), cut("shadow",[[50,15],[35,6],[19,12],[36,15]]),
];

export default {
  id: "ump-45-pinwheel-post", name: "Pinwheel Post", palette, patches, front,
  surfaces: {metal: "#496165", bevel: "#92a5a1", seam: "#293b40"}
};
