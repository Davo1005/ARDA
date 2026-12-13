import { cut, line, oval } from "./illustration.js";

const palette = { ground: "#4a3951", gold: "#e9a94e", bright: "#ffe1a0", dusk: "#79515d", disc: "#242b42", red: "#d96b60" };

const subject=[
  cut("dusk",[[1.7,2.2],[12.6,2.2],[14.6,4.3],[3.5,5.3]]),
  cut("red",[[3.5,5.3],[14.6,4.3],[14.4,5.6],[4,6.7]]),
  oval("disc",8,6.9,5.1,1.25,16), oval("bright",8,7.05,1.15,.4),
  ...line("gold",[[5.2,7.6],[5.8,10.2],[8,10.7],[9.7,9.8],[11.9,10.6],[13,12.8]],.95),
  cut("gold",[[11.5,11.6],[13.4,15.6],[12.4,18.5],[15.1,19.2],[18.7,17.4],[19.2,14],[17.5,12.1],[14.1,12.6]]),
  cut("dusk",[[13.1,18.1],[15.2,18.35],[18,16.8],[18.4,14.4],[16.5,14.9],[14.2,16.4]]),
  ...line("bright",[[12.9,12.4],[15.8,13.6],[18.2,13.4]],.6)
];

const border = [
...[2,8,14].flatMap((x,i)=>line("gold",[[x,15],[x+2,18+i],[x+2,20+i]],.62)),
  ...line("red",[[76,5],[84,6],[93,5],[100,6]],1.1)
];

export default {
  id: "mac-10-brass-chorus", name: "Brass Chorus",
  placement: [1, 0, 1], palette, subject, border,
  surfaces: { rubber: "#4d3845", metal: "#736968", bevel: "#bdac88" }
};
