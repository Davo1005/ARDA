import { cut, line, oval } from "../five-seven/paper.js";

const palette = {
  ground: "#283e48",
  coral: "#c76b54",
  buff: "#e1bd87",
  ivory: "#f1dcbb",
  wood: "#855d4b"
};

const patches = [
  ...line("wood",[[-1,3],[101,3]],2),...line("wood",[[-1,27],[101,27]],2),
  ...Array.from({length:8},(_,i)=>{const x=3+i*12;return cut(i%2?"buff":"coral",[[x,26],[x+10,26],[x+5,13]])}),
  ...Array.from({length:7},(_,i)=>{const x=9+i*12;return cut(i%2?"coral":"buff",[[x,4],[x+10,4],[x+5,15]])}),
  ...[[21,8],[23,12],[59,23],[58,19]].flatMap(([x,y],i)=>[oval("wood",x,y,4.1,2.7),oval(i<2?"ivory":"ground",x,y+.6,3.7,2.2)]),
  cut("ivory",[[36,12],[42,10],[46,15],[40,17]]),oval("ground",41,13.5,.9,.75)
];

const front = [
  ...[[12,"coral"],[35,"buff"],[58,"coral"]].map(([x,ink])=>cut(ink,[[x,25],[x+16,25],[x+8,10]])),
  oval("wood",53,9,10,4.5),oval("ivory",53,10,9,3.7)
];

export default {
  id: "tec-9-backgammon-club",
  name: "Backgammon Club",
  palette, patches, front,
  surfaces: {metal: "#665e55", bevel: "#b29b7e", polymer: "#595850"}
};
