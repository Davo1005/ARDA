import { cut, line } from "./illustration.js";

const palette = { ground: "#a7c4c2", stock: "#c98d54", face: "#f0bd7b", shade: "#976a50", ribbon: "#b24752", tag: "#fff1c8" };

const subject=[
  cut("face",[[2,7],[10.4,3],[10.4,10.3],[2,13.5]]),
  cut("stock",[[10.4,3],[18,7.5],[18,14],[10.4,10.3]]),
  cut("tag",[[2,13.5],[9.2,17.5],[18,14],[10.4,10.3]]),
  cut("ribbon",[[5.4,5.4],[7.2,4.6],[7.2,11.4],[5.4,12.1]]),
  cut("ribbon",[[14.2,5.2],[15.8,6.1],[15.8,12.9],[14.2,12.15]]),
  ...line("ribbon",[[5.8,12.2],[13.6,15.8]],1.25),
  ...line("ribbon",[[6.1,15.7],[14.75,12.15]],1.28),
  ...line("ribbon",[[10,14.3],[6.5,16.5],[6.3,18.3],[8.1,18],[10,14.3],[11.5,19],[13.3,18.2],[13,16.8],[10,14.3]],.76),
  cut("tag",[[11.1,10.1],[12.4,10.8],[13.4,9.7],[12.75,7.8],[11.0,8.4]])
];

const border = [
...line("shade",[[0,16],[12,12],[20,12]],.65),
  ...[75,82,89,96].flatMap((x,i)=>line("ribbon",[[x,22],[x+2,24+i%2]],.85))
];

export default {
  id: "mac-10-ribbon-parcel", name: "Ribbon Parcel",
  placement: [0, 0.3, 1], palette, subject, border,
  surfaces: { rubber: "#4a6463", metal: "#697d76", bevel: "#c1bfab" }
};
