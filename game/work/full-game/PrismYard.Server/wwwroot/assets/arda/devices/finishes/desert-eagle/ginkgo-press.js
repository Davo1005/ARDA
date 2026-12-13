import { cut, line } from "../five-seven/paper.js";

const palette = {
  ground: "#253d42",
  leaf: "#e5bb57",
  vein: "#866b38",
  stem: "#c4cfad",
  gold: "#f7df91"
};

const patches = [
  ...line("stem",[[7,1],[23,7],[37,12],[51,15],[74,14],[96,17]],1.3),
  cut("leaf",[[36,11],[18,16],[15,20],[18,25],[26,28],[30,27],[31,24],[34,28],[42,27],[49,23],[52,18]]),
  ...[[19,20],[26,25],[34,25],[43,23],[48,20]].flatMap(tip=>line("vein",[[36,11],tip],0.65)),
  cut("gold",[[63,15],[57,21],[57,24],[63,25],[68,23],[70,20]]),
  cut("leaf",[[76,14],[82,8],[89,10],[87,13]])
];

const front = [
  cut("leaf",[[48,4],[17,15],[18,23],[31,26],[46,25],[50,21],[55,25],[72,24],[84,18]]),
  ...[[24,20],[39,23],[62,22],[77,19]].flatMap(tip=>line("vein",[[48,4],tip],1.1))
];

export default {
  id: "desert-eagle-ginkgo-press",
  name: "Ginkgo Press",
  palette, patches, front,
  surfaces: {metal: "#425657", bevel: "#ad935c", polymer: "#34474a"}
};
