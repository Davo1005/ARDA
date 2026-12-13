import { cut, line, oval } from "../mp7/panel-paint.js";

// A suspended carousel pony crosses a barber-pole stripe below a scalloped canopy.
const palette = {
  ground: "#ecdcbd",
  horse: "#4c7982",
  saddle: "#c65b58",
  pole: "#b28a4a",
  light: "#fff1d0"
};

const border = [
  cut("saddle", [[0, 25], [11, 20], [22, 24], [34, 20], [44, 24], [55, 21], [68, 24], [78, 22], [91, 25], [100, 23], [100, 30], [0, 30]]),
  ...line("pole", [[2, 4], [35, 4], [68, 9], [100, 13]], 1.25),
  cut("horse", [[64, 16], [67, 20], [71, 18], [69, 15]]),
  cut("saddle", [[81, 18], [84, 22], [88, 20], [86, 17]])
];

const subject = [
  ...line("pole", [[10.6, 0.4], [10.6, 19.6]], 1.2),
  ...line("light", [[10.2, 4], [11, 5.2]], 0.6),
  ...line("light", [[10.2, 14.6], [11, 15.8]], 0.6),
  cut("horse", [[1, 12], [4.5, 11.5], [7, 12.8], [12.2, 12.5], [14, 15], [16.1, 15.9], [16.3, 18], [17.7, 16], [19.4, 13.3], [18.8, 12.4], [16.4, 12.9], [15.3, 10.1], [13.5, 8.8], [16.3, 6.6], [17.3, 4.2], [16, 3.8], [14.6, 6], [11.7, 7.4], [7.2, 7.3], [5, 4.2], [2.4, 3.7], [2.3, 5], [4.3, 6.1], [5, 8.3], [3.6, 9.9], [2.5, 8.2], [0.6, 7.7]]),
  cut("saddle", [[7.1, 12.5], [11.9, 12.4], [11, 9.7], [8, 9.6]]),
  cut("light", [[13.7, 14.2], [14.8, 15.8], [16.3, 16], [15.6, 14.2]]),
  oval("light", 17, 14.5, 0.42, 0.42)
];

export default {
  id: "famas-fairground-pony",
  name: "Fairground Pony",
  placement: [1, 0.8, 1.05],
  palette, border, subject,
  surfaces: {}
};
