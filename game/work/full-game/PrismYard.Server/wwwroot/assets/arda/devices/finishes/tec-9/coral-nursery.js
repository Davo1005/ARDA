import { cut, line, oval } from "../five-seven/paper.js";

const palette = {
  ground: "#234f64",
  reef: "#e27f6c",
  peach: "#f4b38d",
  sand: "#dbc69e",
  bubble: "#84cfcb"
};

const patches = [
  cut("sand",[[-2,0],[-2,7],[12,6],[26,8],[48,5],[69,6],[86,3],[103,6],[103,0]]),
  ...[[[17,4],[21,10],[21,17],[26,23]],[[21,13],[14,16],[11,22]],[[21,16],[27,17],[31,21]],[[18,9],[12,10],[8,14]],[[26,22],[26,26]]].flatMap(p=>line("reef",p,2.25)),
  ...[[[50,4],[54,9],[55,16],[60,22]],[[54,12],[48,14],[45,19]],[[56,16],[63,17],[67,20]],[[50,7],[45,9],[42,13]]].flatMap(p=>line("peach",p,1.75)),
  ...[[33,9,1.6],[37,13,2.1],[36,19,1.25],[76,12,2.1],[80,17,1.45],[86,20,2.4]].flatMap(([x,y,r])=>[oval("bubble",x,y,r,r),oval("ground",x+.15,y+.12,r*.62,r*.62)])
];

const front = [
  ...[[[35,2],[47,12],[47,19],[54,26]],[[46,13],[32,17],[23,24]],[[48,18],[60,20],[68,24]]].flatMap(p=>line("reef",p,3.1)),
  oval("bubble",72,13,4,3.2),oval("ground",72.4,13.2,2.3,1.7)
];

export default {
  id: "tec-9-coral-nursery",
  name: "Coral Nursery",
  palette, patches, front,
  surfaces: {metal: "#4c6670", bevel: "#adac98", polymer: "#3e5965"}
};
