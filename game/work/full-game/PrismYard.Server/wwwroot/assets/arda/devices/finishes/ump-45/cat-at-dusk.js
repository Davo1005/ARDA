import { cut, line, oval } from "../five-seven/paper.js";

// An ink silhouette watches a crescent from a tiled roof. The tail turns back into the skyline.
const palette = {
  ground: "#686583",
  ink: "#252f46",
  tile: "#ad6c71",
  moon: "#ffdc99",
  window: "#e9a970",
};

const patches = [
oval("moon",36,21,5.4,5.4,16), oval("ground",38,22.5,4.6,4.6,16),
  cut("tile",[[-2,5],[15,11],[31,7],[40,11],[57,6],[66,10],[78,9],[87,13],[103,10],[102,2],[-2,0]]),
  cut("ink",[[11,11],[13,13],[14,16],[13,20],[13,23],[16,21],[19,22],[21,24],[21,20],[22,18],[20,16],[22,13],[24,10],[21,9],[15,11]]),
  ...line("ink",[[22,11],[26,12],[28,15],[27,17],[25,17]],1.3),
  ...[50,61,78,88].map((x,i)=>cut("window",[[x,11+i],[x,14+i],[x+1.6,14+i],[x+1.6,11+i]])),
  ...[[6,23],[48,25],[60,18],[75,23],[95,18]].map(([x,y])=>cut("moon",[[x-1,y],[x,y+1.3],[x+1,y],[x,y-1.3]])),
];

const front = [
oval("moon",52,16,25,10), oval("ground",61,18,20,8),
  cut("ink",[[5,6],[30,11],[53,7],[75,10],[97,6],[96,3],[6,3]]),
];

export default {
  id: "ump-45-cat-at-dusk", name: "Cat at Dusk", palette, patches, front,
  surfaces: {metal: "#515365", bevel: "#96909b", seam: "#30364c"}
};
