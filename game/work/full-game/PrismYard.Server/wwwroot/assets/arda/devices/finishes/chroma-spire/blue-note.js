import { cut, line, oval } from "../five-seven/paper.js";

// A short diagonal piano keyboard breaks away into a single blue eighth note.
const palette = {
  "ground": "#323a57",
  "key": "#f5dfbd",
  "dark": "#283344",
  "blue": "#72bacf",
  "copper": "#d99971"
};

const patches = [
  cut("key", [[0, 5], [12, 11], [19, 42], [8, 38]]),
  ...line("dark", [[2, 12], [13, 17]], 1),
  ...line("dark", [[3, 19], [15, 24]], 1),
  ...line("dark", [[5, 25], [16, 30]], 1),
  ...line("dark", [[7, 32], [18, 36]], 1),
  cut("dark", [[2, 13], [7, 15], [8, 18], [3, 16]]),
  cut("dark", [[3, 20], [9, 23], [10, 26], [4, 24]]),
  cut("dark", [[7, 32], [12, 34], [13, 37], [7, 35]]),
  oval("blue", 10, 49, 4, 2.7, 16),
  ...line("blue", [[13, 50], [13, 66]], 1.8),
  cut("blue", [[13, 66], [20, 63], [21, 59], [17, 58], [18, 61], [13, 62]]),
  ...line("copper", [[17, 48], [23, 50], [28, 49], [33, 52]], 1.1),
  ...line("copper", [[20, 44], [26, 45], [32, 44]], 0.8)
];

const front = [
  cut("key", [[0, 12], [18, 17], [24, 40], [5, 35]]),
  ...line("dark", [[2, 19], [20, 24]], 1.5),
  ...line("dark", [[4, 27], [22, 32]], 1.5),
  cut("dark", [[3, 22], [11, 24], [12, 28], [4, 26]]),
  oval("blue", 13, 51, 5, 3),
  ...line("blue", [[17, 52], [17, 69]], 2),
  cut("copper", [[17, 69], [26, 64], [25, 59], [22, 63], [17, 64]])
];

export default {
  id: "chroma-spire-blue-note", name: "Blue Note", palette, patches, front,
  surfaces: { metal: "#576681" }
};
