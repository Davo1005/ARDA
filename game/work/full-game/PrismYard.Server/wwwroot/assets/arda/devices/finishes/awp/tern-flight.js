import { cut, line, oval } from "../five-seven/paper.js";

// The near tern spans the broad heel; two distant silhouettes ride the rising strip of sky.
const palette = {
  ground: "#396780",
  sea: "#5599aa",
  cloud: "#f3e6c9",
  wing: "#273d55",
  bill: "#e88c5c",
};

const patches = [
cut("sea",[[-1,3],[18,7],[33,11],[56,14],[74,15],[102,18],[102,11],[0,0]]),
  cut("wing",[[3,12],[9,16],[15,18],[25,24],[22,18],[18,15],[30,15],[24,12],[15,12],[9,9]]),
  cut("cloud",[[4,12],[12,16],[16,17],[23,23],[21,18],[16,14],[24,15],[30,15],[25,13],[16,13],[10,11]]),
  cut("bill",[[28,15],[35,15],[29,13.6]]), oval("wing",26,14.4,.65,.65,6),
  ...line("cloud",[[31,12],[44,15],[54,14],[67,18],[80,17],[98,20]],.95),
  cut("cloud",[[46,19],[52,23],[56,22],[61,25],[58,21],[54,20],[52,21]]),
  cut("cloud",[[69,21],[75,24],[78,23],[85,25],[80,22],[77,21],[75,22]]),
];

const front = [
cut("cloud",[[8,13],[24,19],[41,19],[68,26],[56,20],[76,18],[62,14],[42,15],[28,12]]),
  cut("bill",[[71,18],[94,17],[72,15]]),
];

export default {
  id: "awp-tern-flight", name: "Tern Flight", palette, patches, front,
  surfaces: {metal: "#596570", bevel: "#abb3af", seam: "#313e4c"}
};
