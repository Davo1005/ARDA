import { cut, line, oval } from "../five-seven/paper.js";

// A small crested head leads one spreading fan. Eye spots taper with the long back of the painted panel.
const palette = {
  ground: "#243a4c",
  neck: "#51a9a2",
  quill: "#a2b373",
  gold: "#ecd090",
  eye: "#41688a",
};

const patches = [
cut("neck",[[7,10],[11,14],[13,19],[16,20],[19,18],[18,15],[16,14],[16,12],[25,13],[28,11],[23,8],[15,7],[10,8]]),
  cut("gold",[[12,18],[9,17],[13,16]]), oval("ground",14.5,17.9,.65,.65,6),
  ...line("neck",[[16,20],[16,22],[18,23]],.72),
  ...line("quill",[[22,10],[32,15],[48,21],[65,23],[80,24],[98,22]],1.3),
  ...line("quill",[[22,10],[35,13],[51,17],[68,17],[86,20]],1.0),
  ...[[36,15,3.2],[49,21,3.6],[64,17,2.9],[73,23,2.8],[87,21,2.1]].flatMap(([x,y,r])=>[
    cut("quill",[[x-r*1.8,y-1.5],[x-r,y+r*.8],[x+r*.2,y+r],[x+r*1.5,y+r*.3],[x+r*.5,y-r],[x-r*.5,y-r*.8]]),
    oval("gold",x,y,r*.71,r*.67,10),oval("eye",x+.28,y+.12,r*.43,r*.45,8)]),
];

const front = [
cut("quill",[[9,9],[21,19],[44,25],[67,22],[87,13],[66,9],[40,7]]),
  oval("gold",47,16,15,6), oval("eye",47,16,9,4), oval("neck",47,17,3.5,1.8),
];

export default {
  id: "awp-peacock-train", name: "Peacock Train", palette, patches, front,
  surfaces: {metal: "#4d6168", bevel: "#95a99e", seam: "#2c4147"}
};
