import { arc, cut, line, oval } from "../mp7/panel-paint.js";

// Two open nacre fans frame an oversized pearl; little bubbles trail across the narrower field.
const palette = {
  ground: "#284e64",
  shell: "#e19888",
  blush: "#f1bdb0",
  pearl: "#faebc6",
  sea: "#6faeae"
};

const border = [
  ...arc("sea", 47, 7, 11, 5, 5, 160, 0.85),
  ...arc("sea", 67, 8, 10, 6, -5, 166, 0.85),
  oval("pearl", 74, 18, 1.3, 1.25),
  oval("sea", 80, 22, 2.3, 2.2),
  oval("ground", 80, 22, 1.4, 1.2),
  oval("blush", 91, 16, 1.7, 1.6)
];

const subject = [
  cut("shell", [[9.8, 9], [2.6, 12], [1.4, 14.1], [2.7, 15.6], [4.6, 15.4], [4.8, 17.5], [7.1, 17.2], [8.3, 19], [10.1, 18.2], [12.4, 19.1], [13.9, 17.4], [16.1, 17.6], [16.7, 15.7], [18.8, 15], [18, 12.4]]),
  ...line("blush", [[4, 14.7], [9.7, 10.2]], 0.65),
  ...line("blush", [[7, 16.6], [10, 10.3]], 0.65),
  ...line("blush", [[11.3, 17.5], [10.2, 10.2]], 0.65),
  ...line("blush", [[15.6, 16], [10.6, 10.4]], 0.65),
  cut("blush", [[1, 9.5], [5.7, 11.1], [11, 11.5], [17.7, 10.4], [19.5, 8.6], [17.5, 5.1], [13.4, 3.4], [8.3, 3], [3.7, 5.1]]),
  cut("shell", [[2.7, 8.9], [7.3, 9.8], [12.9, 9.8], [17.5, 8.6], [15, 6.9], [9.9, 6], [5.6, 7]]),
  oval("pearl", 10.2, 9.8, 3.1, 3, 16),
  oval("blush", 9, 10.8, 0.74, 0.6)
];

export default {
  id: "galil-ar-pearl-diver",
  name: "Pearl Diver",
  placement: [-2, 0, 1.04],
  palette, border, subject,
  surfaces: {}
};
