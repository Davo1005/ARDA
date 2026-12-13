import { cut, line, oval } from "../five-seven/paper.js";

// A fig in section and its uncut neighbour share a stem; the tiny seeds follow the fruit outline.
const palette = {
  ground: "#e4d6b5",
  leaf: "#456e57",
  rind: "#6f4566",
  flesh: "#c95769",
  seed: "#ffe1aa",
};

const patches = [
...line("leaf",[[3,7],[17,12],[32,19],[44,22],[64,19],[83,22],[100,19]],1.65),
  cut("leaf",[[41,21],[46,27],[57,27],[54,23],[47,20]]),
  cut("leaf",[[65,19],[74,11],[86,10],[81,15],[72,19]]),
  cut("rind",[[30,23],[33,23],[34,19],[40,14],[42,10],[39,6],[32,5],[25,7],[23,11],[25,16],[30,20]]),
  cut("flesh",[[31,20],[34,17],[39,13],[39,10],[36,8],[30,8],[26,10],[26,13]]),
  ...[[28,12],[30,14],[32.5,16],[32,11],[35,13],[37,11],[30,9.5],[34.4,9.6]].map(([x,y])=>oval("seed",x,y,.54,.88,6)),
  cut("rind",[[12,16],[15,17],[15,14],[20,10],[20,7],[16,6],[12,7],[10,10],[12,13]]),
  ...line("seed",[[47,20.7],[50,23],[54,25]],.55),
];

const front = [
oval("rind",50,14,30,10), oval("flesh",50,14,24,7.8),
  ...[[37,14],[49,17],[56,11],[64,15]].map(([x,y])=>oval("seed",x,y,1.6,1.8,6)),
];

export default {
  id: "ump-45-split-fig", name: "Split Fig", palette, patches, front,
  surfaces: {metal: "#685d62", bevel: "#aa9a87", seam: "#413b43"}
};
