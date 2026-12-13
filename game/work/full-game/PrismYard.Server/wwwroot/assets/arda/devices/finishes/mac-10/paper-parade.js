import { cut, line, oval } from "./illustration.js";

const palette = { ground: "#292447", night: "#433d67", rose: "#e65f73", gold: "#ffc871", milk: "#f9eed3" };

function lantern(x, y, size, silk) {
  const at = (u,v) => [x + u*size, y + v*size];
  return [
    cut(silk, [[-3,2],[-2,4],[2,4],[3,2],[3,-2],[2,-4],[-2,-4],[-3,-2]].map(([u,v])=>at(u,v))),
    ...line("milk",[at(-2,3.5),at(2,3.5)],.6*size),
    ...line("gold",[at(-2,-3.5),at(2,-3.5)],.65*size),
    ...line("gold",[at(0,-4),at(0,-6)],.65*size),
    ...line("gold",[at(-1.4,-1.8),at(-1.5,1.8)],.42*size)
  ];
}
const subject = [
  ...line("gold",[[0,19],[6,17],[12,16],[20,18]],.5),
  ...line("milk",[[5,17.3],[5,15.5]],.35),
  ...line("milk",[[15,16.8],[15,13]],.35),
  ...lantern(5,11.4,1.05,"rose"), ...lantern(15,9.8,.81,"gold"),
  oval("milk",15.8,11.9,.45,1.25)
];

const border = [
cut("night",[[0,0],[0,16],[19,12],[39,0]]),
  ...[73,81,89,97].map((x,i)=>oval("rose",x,9+i*2,.85,.9,6))
];

export default {
  id: "mac-10-paper-parade", name: "Paper Parade",
  placement: [-7, 0, 0.87], palette, subject, border,
  surfaces: { rubber: "#423747", metal: "#565262", bevel: "#a9a1a8" }
};
