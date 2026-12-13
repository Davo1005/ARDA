import { cut, line, oval } from "./paper.js";

const palette = { ground: "#15445b", water: "#27768a", rim: "#d3878b", pearl: "#ffe9cb", glow: "#9fdcd7" };

const subject=[
  cut("rim",[[2.1,7],[2.8,11],[4.3,13.2],[6.1,14],[8.3,13.5],[10.2,11.1],[10.7,7.2],[8.1,5.5],[4.2,5.4]]),
  ...[3.2,5.1,7.4,9.4].flatMap((x,i)=>line("pearl",[[6.2,6.8],[x,10.7+(i===1||i===2?1.9:0)]],.37)),
  oval("pearl",6.3,7.4,1.51,1.51,14)
];
for(const [cx,cy,rad] of [[11.9,10.0,1.22],[14.6,12.8,1.03],[16.5,16.3,.84],[18.9,17.8,.56]]){
  subject.push(oval("glow",cx,cy,rad,rad),oval("water",cx+.12,cy-.12,rad*.68,rad*.68),oval("pearl",cx-.19,cy+.23,rad*.32,rad*.29));
}

const border = [
...line("water",[[0,20],[10,23],[20,23],[31,20],[40,19]],1.3),
  ...line("water",[[60,5],[72,6],[81,9],[96,10]],1.6),
  ...[11,25,42,62,81,92].map((x,i)=>cut(i%2?"glow":"water",[[x-3,-2],[x+1,-2],[x+4,4],[x,4]]))
];

export default {
  id: "chroma-crescent-divers-pearls", name: "Diver’s Pearls",
  along: 58, across: 30, station: 48,
  placement: [-1, -0.3, 0.95], palette, subject, border,
  surfaces: { polymer: "#315e65", rubber: "#34464b", bevel: "#b3c8bc" }
};
