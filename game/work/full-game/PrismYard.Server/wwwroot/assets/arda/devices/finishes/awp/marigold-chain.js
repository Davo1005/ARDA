import { cut, line, oval } from "../five-seven/paper.js";

// Rounded petals mass at the broad heel while a thin branching garland climbs the narrow painted edge.
const palette = {
  ground: "#264e43",
  leaf: "#83a876",
  sun: "#f0ae4c",
  heart: "#944f39",
  cream: "#f4d691",
};

function marigold(x,y,r) {
  const petals = Array.from({length:8},(_,i)=>{
    const a=i*Math.PI/4;
    return oval(i%2?"sun":"cream",x+Math.cos(a)*r*.61,y+Math.sin(a)*r*.61,r*.43,r*.43,8);
  });
  return [...petals,oval("heart",x,y,r*.38,r*.38,10),oval("sun",x,y,r*.15,r*.15,6)];
}

const patches = [
...line("leaf",[[-1,5],[15,11],[32,14],[47,17],[61,19],[81,20],[102,23]],1.25),
  ...[[28,13],[56,18],[77,20]].flatMap(([x,y])=>[
    cut("leaf",[[x,y],[x+2,y+5],[x+8,y+7],[x+6,y+3]]),
    cut("leaf",[[x+6,y+.6],[x+10,y-3],[x+15,y-3.5],[x+11,y]] )]),
  ...marigold(15,13.5,6.8), ...marigold(43,17.7,4.5), ...marigold(69,21,3.7),
  oval("sun",90,22,2.1,1.8,8),
];

const front = [
...marigold(48,15,10), ...line("leaf",[[57,14],[70,16],[85,21]],2),
  cut("leaf",[[62,15],[65,21],[76,23],[72,18]]),
];

export default {
  id: "awp-marigold-chain", name: "Marigold Chain", palette, patches, front,
  surfaces: {metal: "#556158", bevel: "#a3ad94", seam: "#33453e"}
};
