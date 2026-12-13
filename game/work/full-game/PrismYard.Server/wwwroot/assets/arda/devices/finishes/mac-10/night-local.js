import { cut, line, oval } from "./illustration.js";

const palette = { ground: "#26394d", body: "#e8a655", light: "#ffe7aa", glass: "#5c9da8", under: "#334c60", linework: "#c65f4b" };

const subject=[
  cut("under",[[.8,6],[.8,12.4],[2.7,15.3],[17.2,15.3],[19.1,13.4],[19.1,6.2],[17.3,4.4],[3,4.4]]),
  cut("body",[[1.4,7],[1.4,12.4],[3,14.5],[16.7,14.5],[18.5,12.8],[18.5,6.7]]),
  ...[3,6.3,9.6,12.9].map((x,i)=>cut(i===1?"light":"glass",[[x,9.3],[x+2.45,9.3],[x+2.45,13.2],[x,13.2]])),
  ...line("linework",[[1.7,8],[18.2,8]],.68),
  oval("light",17.5,8.7,.45,.53),
  ...[4.2,15.3].map(x=>oval("under",x,5.3,1.2,1.1)),
  ...line("body",[[6.6,15.5],[9.8,18],[12,16.7],[9.1,15.2]],.48)
];

const border = [
...line("glass",[[0,4],[18,4],[24,7],[30,7]],.8),
  ...line("linework",[[72,5],[84,5],[92,10],[100,10]],.85),
  ...[8,85,95].map((x,i)=>oval("light",x,23+i%2*2,.70,.78))
];

export default {
  id: "mac-10-night-local", name: "Night Local",
  placement: [-1, 0.3, 1], palette, subject, border,
  surfaces: { rubber: "#3c4d55", metal: "#53646b", bevel: "#aaa897" }
};
