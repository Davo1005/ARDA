import { cut, line, oval } from "./panel-paint.js";

// A large ribbed paper lantern hangs from a dipping string of smaller lamps.
const palette = {
  ground: "#242749",
  silk: "#ff8b50",
  shade: "#c55258",
  light: "#ffe398",
  cord: "#78b6b8"
};

const border = [
  ...line("cord", [[0, 26], [24, 22], [48, 21], [72, 24], [100, 29]], 0.7),
  oval("shade", 13, 17, 3.8, 4.8),
  ...line("light", [[13, 21.5], [13, 13]], 0.7),
  oval("silk", 25, 15.8, 2.5, 3.8),
  ...line("light", [[25, 19.2], [25, 12.5]], 0.7),
  ...line("shade", [[78, 6], [90, 8], [100, 13]], 1.2)
];

const subject = [
  cut("cord", [[8, 19], [12, 19], [12, 17], [8, 17]]),
  oval("shade", 10, 10.7, 7.7, 6.8, 18),
  oval("silk", 10, 11, 5.9, 6.5, 16),
  oval("light", 10, 11, 2.6, 6.2, 14),
  cut("shade", [[4, 10], [16, 10], [17, 10.7], [3, 10.7]]),
  cut("cord", [[7, 4.7], [13, 4.7], [12.6, 3.5], [7.4, 3.5]]),
  ...line("light", [[10, 3.7], [10, 0.9]], 0.9),
  ...line("silk", [[8.8, 2.4], [8.1, 0.5]], 0.7),
  ...line("silk", [[11.2, 2.4], [12, 0.7]], 0.7)
];

export default {
  id: "mp7-lantern-walk",
  name: "Lantern Walk",
  placement: [9, 0, 0.95],
  palette, border, subject,
  surfaces: {}
};
