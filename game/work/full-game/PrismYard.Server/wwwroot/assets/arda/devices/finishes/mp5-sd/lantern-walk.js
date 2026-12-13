import { cut, line, oval } from "../five-seven/paper.js";

const palette = {
  ground: "#273748",
  cord: "#c29e6e",
  red: "#d95c55",
  glow: "#f5c775",
  teal: "#557c77"
};

const patches = [
  ...line("cord",[[-2,27],[16,23],[33,21],[51,22],[83,27]],0.9),
  ...line("teal",[[0,3],[19,5],[38,4],[67,7],[100,6]],2),
  ...[[14,18,5,5],[32,13,8,6],[52,16,4.8,4.2]].flatMap(([x,y,rx,ry])=>[
  ...line("cord",[[x,y+ry],[x,y+ry+3]],0.8),
  oval("red",x,y,rx,ry,12),oval("glow",x,y,rx*.53,ry*.95,12),
  cut("cord",[[x-2,y+ry-.4],[x+2,y+ry-.4],[x+2,y+ry+.7],[x-2,y+ry+.7]]),
  ...line("glow",[[x,y-ry],[x,y-ry-2]],0.8)])
];

const front = [
  oval("red",50,15,30,11.5,12),oval("glow",50,15,16,11.3,12),
  ...line("cord",[[38,26],[62,26]],1.9),...line("cord",[[38,4],[62,4]],1.9)
];

export default {
  id: "mp5-sd-lantern-walk",
  name: "Lantern Walk",
  palette, patches, front,
  surfaces: {metal: "#485462", bevel: "#b7a37f", polymer: "#445657"}
};
