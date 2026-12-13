import { cut, line } from "../five-seven/paper.js";

const palette = {
  ground: "#214d55",
  tile: "#65b5aa",
  brass: "#e2bd6e",
  chalk: "#f1e0b3",
  shade: "#33445e"
};

const patches = [
  cut("tile",[[6,24],[19,25],[29,21],[40,24],[49,21],[45,13],[33,8],[22,7],[13,12]]),
  cut("chalk",[[8,22],[20,22],[27,18],[24,10],[18,12],[13,15]]),
  cut("brass",[[27,18],[31,21],[34,15],[30,10],[26,11]]),
  cut("shade",[[14,18],[19,19],[24,16],[19,16]]),
  cut("shade",[[34,17],[40,20],[44,19],[39,16]]),
  ...line("shade",[[22,11],[27,9.7],[32,11]],0.85),
  ...[54,65,76,87].map((x,i)=>cut(i%2?"brass":"tile",[[x-4,15],[x,18],[x+4,15],[x,12]]))
];

const front = [
  cut("tile",[[8,21],[32,25],[50,21],[70,25],[89,21],[76,10],[50,6],[24,10]]),
  cut("shade",[[20,18],[34,19],[44,14],[29,15]]),cut("shade",[[56,14],[67,19],[80,18],[71,15]])
];

export default {
  id: "desert-eagle-tessera-mask",
  name: "Tessera Mask",
  palette, patches, front,
  surfaces: {metal: "#365963", bevel: "#bbab7e", polymer: "#31515a"}
};
