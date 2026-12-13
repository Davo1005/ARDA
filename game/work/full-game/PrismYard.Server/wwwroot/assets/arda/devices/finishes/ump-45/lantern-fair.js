import { cut, line, oval } from "../five-seven/paper.js";

// One broad paper lantern fills the tall panel. The small lamps climb its sloping shoulder.
const palette = {
  ground: "#172e42",
  night: "#25465b",
  paper: "#ee6d48",
  gold: "#ffda85",
  rose: "#b93e46",
};

function lantern(x, y, r) {
  return [
    oval("rose",x,y,r,r*.87), oval("paper",x,y,r*.73,r*.87),
    ...line("gold",[[x-r*.72,y],[x+r*.72,y]],.62),
    cut("gold",[[x-r*.51,y+r*.78],[x+r*.51,y+r*.78],[x+r*.38,y+r],[x-r*.38,y+r]]),
    ...line("gold",[[x,y-r*.85],[x,y-r*1.3]],.9),
  ];
}

const patches = [
cut("night",[[0,4],[22,10],[53,6],[83,12],[100,10],[100,0],[0,0]]),
  ...line("gold",[[-1,27],[23,24],[43,25],[69,22],[101,29]],.75),
  ...line("gold",[[24,24],[24,21]],.9), ...lantern(24,14.3,7.9),
  ...line("gold",[[51,24],[51,20]],.8), ...lantern(51,16.4,4.2),
  ...line("gold",[[78,24],[78,19.5]],.72), ...lantern(78,16.9,2.9),
  ...[[9,17],[39,18],[62,10],[69,20],[90,18]].map(([x,y])=>oval("gold",x,y,.65,.7,5)),
];

const front = [
oval("rose",50,16,28,9), oval("paper",50,16,18,9),
  ...line("gold",[[22,16],[78,16]],1.4), ...line("gold",[[50,7],[50,2]],2.5),
];

export default {
  id: "ump-45-lantern-fair", name: "Lantern Fair", palette, patches, front,
  surfaces: {metal: "#575958", bevel: "#a68c72", seam: "#292e38"}
};
