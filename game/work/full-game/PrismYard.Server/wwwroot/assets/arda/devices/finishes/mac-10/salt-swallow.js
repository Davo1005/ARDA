import { cut, line, oval } from "./illustration.js";

const palette = { ground: "#9ad5d4", indigo: "#243955", blue: "#357aa0", white: "#fff4dd", orange: "#e67c4b" };

const subject = [
  cut("blue",[[2,4],[5,8],[11,9],[15,12],[19,13],[17,10],[13,6],[6,5]]),
  cut("indigo",[[6,7],[9,11],[6,18.8],[13.5,14],[15.2,11],[18,12.1],[19,11.6],[16,10],[12,6.8],[8,5.9],[3.1,2.6]]),
  cut("white",[[5.1,7.4],[9.1,8.1],[14.8,11],[13.2,8.9],[9.1,6.6]]),
  cut("orange",[[17.1,11.5],[20.2,11.2],[17.3,10.7]]),
  oval("white",16.6,11.3,.34,.36,8),
  ...line("white",[[6.9,17.3],[11.7,13.3],[13.2,11.5]],.42)
];

const border = [
...line("blue",[[0,8],[10,10],[18,8],[26,8]],1),
  ...line("white",[[0,5],[9,7],[17,5],[22,5]],.75),
  ...line("blue",[[72,23],[84,22],[89,24],[100,23]],.8)
];

export default {
  id: "mac-10-salt-swallow", name: "Salt Swallow",
  placement: [-2, 0, 1], palette, subject, border,
  surfaces: { rubber: "#304857", bevel: "#a5c6c4", polymer: "#4e7780" }
};
