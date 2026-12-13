import { cut, line, oval } from "../five-seven/paper.js";

const palette = {
  ground: "#3a394d",
  leaf: "#6d9279",
  skin: "#956186",
  pulp: "#e99c91",
  seed: "#ecd1a3"
};

const patches = [
  ...line("seed",[[3,22],[16,21],[29,16],[50,13],[74,17],[100,15]],0.9),
  cut("leaf",[[47,14],[53,22],[57,21],[62,24],[68,22],[61,16]]),
  cut("skin",[[14,14],[19,17],[24,22],[26,26],[29,25],[28,21],[33,18],[36,14],[36,10],[32,6],[23,5],[17,8]]),
  cut("pulp",[[18,13],[24,18],[27,22],[28,18],[32,16],[33,12],[30,9],[24,8],[20,10]]),
  ...[[21,13],[25,11],[29,12],[26,15],[28,17]].map(([x,y])=>oval("seed",x,y,0.7,0.75,8)),
  cut("leaf",[[71,16],[72,11],[81,9],[85,12],[81,15]]),
  oval("skin",84,17,2,1.7)
];

const front = [
  oval("skin",50,15,30,12,18),oval("pulp",50,15,21,8.5,16),
  ...[[40,15],[50,18],[57,13],[47,11]].map(([x,y])=>oval("seed",x,y,2,1.3))
];

export default {
  id: "desert-eagle-velvet-fig",
  name: "Velvet Fig",
  palette, patches, front,
  surfaces: {metal: "#615462", bevel: "#b09589", polymer: "#4e4656"}
};
