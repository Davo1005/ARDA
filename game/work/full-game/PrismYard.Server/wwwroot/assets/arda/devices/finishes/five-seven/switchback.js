import { cut, line, oval } from "./paper.js";

// Two transit lines climb a folded route. Transfer rings read at thumbnail scale.
const palette={ground:"#e6a83d",rail:"#453349",second:"#a43b46",stop:"#ffedbe",mint:"#59bda7"};
const route=[[-3,7],[21,7],[32,18],[52,18],[62,8],[81,8],[96,23],[104,23]];
const crossRoute=[[4,32],[25,12],[44,12],[54,22],[74,22],[88,8],[103,8]];
const transfer=(x,y)=>[oval("rail",x,y,4.3,4.3),oval("stop",x,y,2.6,2.6)];
const patches=[...line("second",crossRoute,3.4),...line("rail",route,4.6),
  ...transfer(19,7),...transfer(51.5,18),...transfer(80.5,8),
  oval("mint",69,22,2.4,2.4,8),oval("mint",36,12,2.3,2.3,8),
  cut("rail",[[2,23],[5,23],[10,28],[7,28]]),cut("rail",[[9,23],[12,23],[17,28],[14,28]])];
export default {id:"five-seven-switchback",name:"Switchback",palette,patches,
  surfaces:{metal:"#8b7150",bevel:"#c5a775",gripEdge:"#68544d"},
  front:[...line("rail",[[-2,4],[42,4],[60,20],[102,20]],5),oval("rail",54,14,16,8),oval("stop",54,14,9,4.3)]};
