import { cut, line, oval } from "../five-seven/paper.js";

const palette = {
  ground: "#22445b",
  green: "#4e9a90",
  jade: "#8fc4a4",
  jewel: "#335785",
  rim: "#e7bd72"
};

const patches = [
  ...[[19,24],[28,26],[40,25],[48,20],[52,14]].flatMap(([x,y],i)=>[
  ...line("green",[[6,5],[18,10],[x-4,y-7],[x,y]],1.25),
  oval("green",x,y,4.6,4.4),oval("rim",x,y+.3,3.5,3),
  oval("jade",x,y+.7,2.4,2.2),oval("jewel",x+.3,y+1,1.35,1.4)]),
  cut("jade",[[3,4],[8,9],[16,12],[21,12],[13,9],[9,5]]),
  ...line("rim",[[53,5],[61,8],[75,9]],0.9)
];

const front = [
  oval("green",50,15,34,12,18),oval("rim",50,16,23,8.4,16),
  oval("jade",50,16.2,16,6,14),oval("jewel",51,17.3,9,4.6,12)
];

export default {
  id: "mp5-sd-peacock-train",
  name: "Peacock Train",
  palette, patches, front,
  surfaces: {metal: "#456671", bevel: "#aaa67b", polymer: "#35565d"}
};
