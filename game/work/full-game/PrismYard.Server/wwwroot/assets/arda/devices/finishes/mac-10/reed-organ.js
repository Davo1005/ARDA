import { cut, line } from "./illustration.js";

const palette = { ground: "#382d36", arch: "#ad6f49", brass: "#efa844", light: "#f5e9c6", dark: "#573a37" };

const subject = [];
const heights = [8,10.8,14,17.6,15,12,9.5];
for (const [i,top] of heights.entries()) {
  const x = 1.7+i*2.55;
  subject.push(cut("brass",[[x,4],[x,top-1.2],[x+1,top],[x+1.9,top-.75],[x+1.9,4]]));
  subject.push(...line("light",[[x+.4,5],[x+.4,top-1.25]],.28));
  subject.push(cut("dark",[[x+.38,6],[x+1.5,6],[x+1.5,6.85],[x+.38,6.5]]));
}
subject.push(...line("arch",[[.8,3.6],[19.5,3.6]],1.35));
for(let i=0;i<12;i++){
  const x=1+i*1.53;
  subject.push(cut("light",[[x,1],[x+1.3,1],[x+1.3,2.9],[x,2.9]]));
}

const border = [
...line("arch",[[0,4],[11,4],[18,7],[23,7]],1.25),
  ...line("arch",[[77,7],[82,7],[89,4],[100,4]],1.25)
];

export default {
  id: "mac-10-reed-organ", name: "Reed Organ",
  placement: [0, 1, 1], palette, subject, border,
  surfaces: { rubber: "#4d3535", metal: "#63584c", bevel: "#ae997c" }
};
