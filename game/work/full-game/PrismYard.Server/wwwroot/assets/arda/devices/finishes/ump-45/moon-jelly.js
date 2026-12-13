import { cut, line, oval } from "../five-seven/paper.js";

// A coral bell rises off centre. Long forked tentacles cross the shorter side panel.
const palette = {
  ground: "#193d57",
  current: "#286c7a",
  coral: "#f398a1",
  glow: "#f9d6a5",
  foam: "#97d9c9",
};

const patches = [
...line("current",[[-3,5],[18,8],[35,5],[52,7],[72,15],[102,12]],3.2),
  cut("coral",[[13,14],[15,19],[19,23],[24,25],[29,24],[34,20],[36,16],[31,17],[28,14],[24,16],[20,13],[17,15]]),
  ...line("glow",[[16,18],[20,21.5],[25,23],[29,22]],1),
  ...line("coral",[[20,14],[23,10],[31,9],[37,12],[44,10],[52,7]],1.35),
  ...line("foam",[[26,16],[29,12],[36,11],[43,14],[51,13],[59,10],[70,12]],1.15),
  ...line("glow",[[32,16],[39,14],[46,17],[55,18],[63,15],[77,16],[86,20]],.9),
  ...[[9,20,1],[47,23,1.3],[60,21,.75],[82,12,1],[91,17,.8]].map(([x,y,r])=>oval("foam",x,y,r,r,8)),
];

const front = [
cut("coral",[[19,13],[23,19],[36,23],[52,24],[68,22],[79,17],[83,13],[65,15],[53,12],[40,15],[28,12]]),
  ...line("foam",[[40,13],[49,8],[61,8],[72,5]],2),
];

export default {
  id: "ump-45-moon-jelly", name: "Moon Jelly", palette, patches, front,
  surfaces: {metal: "#4d646b", bevel: "#88a29e", seam: "#293d51"}
};
