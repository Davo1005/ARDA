import { cut, line, oval } from "../five-seven/paper.js";

// An original ornamental G-shaped flourish opens a rising staff with short paired dance notes.
const palette = {
  ground: "#e8d6ae",
  ink: "#493449",
  rule: "#a66a63",
  accent: "#598789",
  gold: "#cf9755",
};

const patches = [
...[-2,0,2].flatMap(offset=>line("rule",[[-1,9+offset],[22,13+offset],[48,17+offset],[70,19+offset],[100,21+offset]],.42)),
  ...line("ink",[[16,6],[18,7],[19,9],[18,12],[16,16],[15,20],[16,22],[18,22.5],[19,21],[18,18],[15,15],[12,13],[11,11],[12,9],[15,8.8],[17,10],[17.6,12],[16,13.3],[14.6,12.5]],1.0),
  ...[[32,14],[46,16],[66,19],[79,20]].flatMap(([x,y],i)=>[
    oval(i%2?"accent":"ink",x,y,2.2,1.35,10),
    ...line(i%2?"accent":"ink",[[x+1.75,y],[x+1.75,y+4.8],[x+5.2,y+4.2]],.8)]),
  ...line("gold",[[52,14],[54,20]],.75), ...line("gold",[[54,14],[56,20.5]],.65),
];

const front = [
...[8,13,18].flatMap(y=>line("rule",[[7,y],[89,y+4]],.8)),
  oval("ink",36,12,6.5,3.4), oval("accent",60,14,6.5,3.4),
  ...line("ink",[[42,12],[42,22],[65,24],[65,14]],1.8),
];

export default {
  id: "awp-waltz-score", name: "Waltz Score", palette, patches, front,
  surfaces: {metal: "#705f65", bevel: "#ad9d91", seam: "#463c48"}
};
