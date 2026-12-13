import { cut, line } from "../five-seven/paper.js";

// Alternating page edges open from one valley; a red bookmark breaks the symmetry.
const palette = {
  ground: "#2f6371",
  cover: "#b55248",
  page: "#f5dfae",
  shade: "#d3ad85",
  type: "#574f56",
};

const patches = [
cut("cover",[[7,19],[23,22],[33,18],[45,22],[55,20],[51,7],[36,9],[30,6],[24,9],[10,7]]),
  cut("shade",[[10,20],[20,23],[29,21],[33,18],[30,8],[23,11],[12,10]]),
  cut("page",[[12,21],[20,24],[28,22],[33,18],[30,10],[22,13],[13,12]]),
  cut("page",[[33,18],[42,23],[53,23],[51,13],[42,13],[30,10]]),
  ...line("type",[[16,18],[22,19],[28,17]],.65), ...line("type",[[16,15.5],[22,16.5],[27,15]],.65),
  ...line("shade",[[37,18],[43,20],[49,20.3]],.85),
  cut("cover",[[42,22],[44,22.5],[42,10],[40,11],[38.8,9.5]]),
  ...[0,1,2].map(i=>cut("page",[[58+i*11,16+i],[62+i*11,20+i],[68+i*11,19+i],[64+i*11,15+i]])),
];

const front = [
cut("shade",[[9,20],[37,22],[50,15],[46,6],[24,12],[10,11]]),
  cut("page",[[50,15],[69,22],[93,20],[89,12],[68,13],[46,6]]),
  ...line("cover",[[67,20],[63,9]],3),
];

export default {
  id: "ump-45-paperback", name: "Paperback", palette, patches, front,
  surfaces: {metal: "#515e62", bevel: "#a5aba1", seam: "#343e45"}
};
