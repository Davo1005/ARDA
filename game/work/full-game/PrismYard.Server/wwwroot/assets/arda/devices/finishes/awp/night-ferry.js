import { cut, line, oval } from "../five-seven/paper.js";

// A striped night ferry crosses a low bank, leaving an unbroken wake along the narrow body.
const palette = {
  ground: "#24364c",
  water: "#467e8a",
  hull: "#e58b61",
  cabin: "#efd3a0",
  light: "#f7e598",
};

const patches = [
cut("water",[[-1,3],[16,7],[36,11],[53,13],[77,16],[102,19],[102,15],[0,0]]),
  cut("hull",[[4,12],[30,12],[25,8],[13,7],[8,8]]),
  cut("cabin",[[10,12],[12,16],[23,16],[25,12]]), cut("hull",[[14,16],[14,19],[17,19],[17,16]]),
  ...[13,17,21].map(x=>cut("ground",[[x,13],[x,15],[x+1.7,15],[x+1.7,13]])),
  ...line("cabin",[[23,8],[31,9],[38,12],[52,14],[66,16],[86,17],[100,20]],.9),
  ...line("water",[[35,15],[44,16],[54,16],[64,19],[76,18],[90,20]],1.2),
  ...[48,61,74,88].map((x,i)=>oval("light",x,20+i*.7,.8,.8,8)),
  oval("light",38,22.4,2.2,2.2,12),
];

const front = [
cut("water",[[0,9],[25,12],[48,9],[71,13],[100,10],[100,6],[0,5]]),
  cut("hull",[[14,17],[83,17],[68,11],[31,11]]), cut("cabin",[[34,17],[39,22],[60,22],[65,17]]),
];

export default {
  id: "awp-night-ferry", name: "Night Ferry", palette, patches, front,
  surfaces: {metal: "#465562", bevel: "#8e9a94", seam: "#303849"}
};
