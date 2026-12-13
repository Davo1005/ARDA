import { cut, line, oval } from "./paper.js";

const palette = { ground: "#4f7576", wood: "#bc8357", thread: "#f5c45e", steel: "#e4eded", shade: "#394c58" };

const subject=[
  cut("wood",[[.4,7.1],[4.4,6.2],[5.6,14.5],[1.3,15.4]]),
  cut("thread",[[.9,8.1],[4.6,7.4],[5.3,13.7],[1.45,14.4]]),
  ...[8.3,9.6,10.9,12.2].flatMap((y,i)=>line("wood",[[1.25+i*.1,y+.7],[4.4+i*.1,y]],.34)),
  ...line("thread",[[4.5,9.2],[6.4,7.1],[8.7,7.5],[9.6,10.1],[8.8,12.7],[10.2,14.8],[12.4,14.9],[14.8,12.9]],.48),
  cut("steel",[[10.7,3.6],[17.2,16.3],[17.9,16.9],[18.5,16.6],[18.1,15.4]]),
  oval("shade",17.55,15.92,.30,.48,8)
];

const border = [
...[6,21,36,51,66,81,96].flatMap((x,i)=>line("steel",[[x-2.7,3.9+i%2],[x+1.3,5+i%2]],.85)),
  ...[8,24,40,56,72,88].map(x=>cut("thread",[[x-2.3,30],[x+2.3,27],[x+3.1,29],[x-.4,32]]))
];

export default {
  id: "chroma-crescent-seamstress", name: "Seamstress",
  along: 66, across: 31, station: 52,
  placement: [-0.6, 0, 0.96], palette, subject, border,
  surfaces: { polymer: "#53676d", rubber: "#3d4d52", bevel: "#b6bec1" }
};
