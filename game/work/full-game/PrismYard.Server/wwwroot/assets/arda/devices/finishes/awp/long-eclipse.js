import { cut, line, oval } from "../five-seven/paper.js";

// An off-centre glowing eclipse is followed by small phases along an inclined orbital track.
const palette = {
  ground: "#333046",
  dark: "#242b40",
  amber: "#efbb6d",
  halo: "#d8766a",
  star: "#f6ddad",
};

const patches = [
...line("halo",[[-1,5],[13,9],[28,12],[44,15],[62,18],[79,20],[103,21.5]],.78),
  oval("halo",17,14,8.9,8.1,22),oval("amber",17,14,7.7,7.1,22),oval("dark",18.5,15.0,6.65,6.65,22),
  cut("star",[[8.4,11],[10.7,12.2],[11.1,15],[12.4,12.5],[14.2,12],[12.3,11],[11.4,8.7],[10.7,10.7]]),
  ...[[41,16.3,2.7],[56,18.8,2.45],[70,20.3,2.1],[84,21.6,1.7]].flatMap(([x,y,r],i)=>[
    oval("amber",x,y,r,r,12),oval("ground",x+r*(.3+i*.20),y+.18,r*.87,r*.87,12)]),
  ...[[5,18],[31,20],[49,23],[62,14],[90,24],[94,19]].map(([x,y])=>oval("star",x,y,.6,.6,5)),
];

const front = [
oval("halo",47,15,27,11,18), oval("amber",47,15,23,9.2,18), oval("dark",52,16.5,21,8.6,18),
  cut("star",[[18,12],[21,14],[22,17],[24,14],[28,13],[24,12],[22,9],[21,11]]),
];

export default {
  id: "awp-long-eclipse", name: "Long Eclipse", palette, patches, front,
  surfaces: {metal: "#575364", bevel: "#a29699", seam: "#363044"}
};
