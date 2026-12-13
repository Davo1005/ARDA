import { cut, line, oval } from "../mp7/panel-paint.js";

// An ornamental bow has a quatrefoil opening, paired with a smaller brass key on the long field.
const palette = {
  ground: "#294b54",
  brass: "#edbd6a",
  pale: "#fae2ab",
  oxide: "#76a99d",
  ink: "#454253"
};

const border = [
  ...line("oxide", [[0, 4], [19, 5], [36, 4], [55, 7]], 0.8),
  oval("oxide", 66, 17, 4.2, 3.7, 14),
  oval("ground", 66, 17, 2.4, 2, 12),
  cut("oxide", [[69, 16.4], [92, 17.6], [92.1, 20.8], [90.4, 20.8], [90.3, 18.9], [88.2, 18.8], [88, 20], [86, 20], [85.8, 18.6], [69, 17.5]]),
  ...line("pale", [[75, 9], [91, 10], [97, 12]], 0.65)
];

const subject = [
  oval("brass", 6.3, 12.7, 4.2, 4.1, 16),
  oval("brass", 6.3, 15.2, 2.05, 2.1),
  oval("brass", 3.8, 12.7, 2, 2.05),
  oval("brass", 8.9, 12.7, 2, 2.05),
  oval("ink", 6.3, 12.7, 2.75, 2.6, 14),
  oval("ground", 6.3, 13.5, 1.5, 1.4),
  cut("brass", [[7.8, 10.4], [9, 11.6], [19.1, 4.9], [17.4, 2.4], [16.2, 3.1], [16.7, 4.2], [15.3, 5], [14.9, 4.2], [13.7, 5], [14.1, 5.8]]),
  ...line("pale", [[8.8, 10.9], [17.7, 4.9]], 0.6),
  oval("pale", 4.4, 15.4, 0.7, 0.6)
];

export default {
  id: "galil-ar-museum-keys",
  name: "Museum Keys",
  placement: [-1, 0.6, 0.98],
  palette, border, subject,
  surfaces: {}
};
