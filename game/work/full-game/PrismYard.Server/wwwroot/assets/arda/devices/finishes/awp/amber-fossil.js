import { cut, line, oval } from "../five-seven/paper.js";

// The broad end holds a coiled ammonite; small broken shell impressions are spaced along a limestone seam.
const palette = {
  ground: "#d4bd91",
  shale: "#836d61",
  amber: "#ce8955",
  shell: "#f3d99b",
  ink: "#6e574e",
};

const patches = [
...line("shale",[[-2,5],[22,9],[36,12],[47,16],[62,16],[78,20],[101,19]],1.1),
  oval("shale",17,14,9.4,7.3,18), oval("amber",17,14,8.6,6.5,18),
  ...line("shell",[[25,12],[25,15],[22.7,18.3],[19,20],[14.5,19.1],[10.7,17],[9.4,13.4],[11,10.2],[15.4,8.6],[19.4,9.2],[21.5,11.7],[21,15],[18.4,16.7],[15.6,16.2],[14.2,14],[15.4,12.4],[17.6,12.3],[18.4,14]],1.05),
  ...[[11,16.2,8.6,17],[14,18.6,12.7,21],[18.8,19.3,20,21.5],[22.7,17.3,25.1,19.2]].flatMap(([x,y,a,b])=>line("ink",[[x,y],[a,b]],.60)),
  ...[[39,16],[55,18],[72,21],[87,22]].flatMap(([x,y])=>[
    cut("amber",[[x-4,y-1],[x-2,y+2.4],[x+2,y+2],[x+4,y],[x+1,y-1.4]]),
    ...line("shell",[[x-2,y-.6],[x,y+.9],[x+2,y+.8]],.7)]),
];

const front = [
oval("amber",50,15,28,10,16),
  ...line("shell",[[74,14],[68,20],[49,23],[30,19],[28,13],[40,9],[56,10],[61,14],[53,17],[45,16],[45,13]],2),
];

export default {
  id: "awp-amber-fossil", name: "Amber Fossil", palette, patches, front,
  surfaces: {metal: "#776e65", bevel: "#b2ab95", seam: "#494944"}
};
