import { cut, line, oval } from "../mp7/panel-paint.js";

// Two blue scissor loops meet at a brass pin; dotted seam allowances trace the long panel.
const palette = {
  ground: "#edd6bf",
  blue: "#3f7196",
  trim: "#82b4b0",
  steel: "#657486",
  brass: "#d99a51"
};

const border = [
  cut("trim", [[52, 5], [59, 7], [70, 20], [77, 22], [83, 21], [75, 18], [62, 5]]),
  ...line("blue", [[46, 9], [53, 11]], 0.7),
  ...line("blue", [[56, 12], [62, 15]], 0.7),
  ...line("blue", [[65, 16.5], [71, 19.8]], 0.7),
  ...line("blue", [[75, 21], [81, 22]], 0.7),
  cut("brass", [[83, 11], [100, 14], [100, 16], [87, 14]])
];

const subject = [
  cut("steel", [[6.6, 7], [17.2, 17], [18.9, 17.8], [18.2, 16], [10, 7.6]]),
  cut("steel", [[7.8, 10.4], [18, 7.1], [20, 5.3], [18.5, 5.4], [7.8, 8.9]]),
  oval("blue", 5.4, 6.2, 3.5, 2.9, 16),
  oval("ground", 5.3, 6.2, 2, 1.5),
  oval("blue", 5.5, 11.4, 3.5, 2.8, 16),
  oval("ground", 5.5, 11.5, 2, 1.4),
  cut("blue", [[7, 10.6], [9.7, 9.6], [10.6, 8.4], [8, 9]]),
  cut("blue", [[7.2, 7.3], [8.9, 9.3], [10.3, 9.4], [8.8, 7.6]]),
  oval("brass", 10.2, 9.1, 1.15, 1.15)
];

export default {
  id: "galil-ar-dressmakers-cut",
  name: "Dressmaker's Cut",
  placement: [-1, -0.1, 1.09],
  palette, border, subject,
  surfaces: {}
};
