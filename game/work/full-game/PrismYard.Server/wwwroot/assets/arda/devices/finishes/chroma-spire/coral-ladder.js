import { cut, line, oval } from "../five-seven/paper.js";

// A branching antler coral carries pale growing tips from the rock shelf to the crest.
const palette = {
  "ground": "#275167",
  "coral": "#e97f65",
  "bud": "#ffd1a0",
  "kelp": "#5b9c8c",
  "reef": "#477488"
};

const patches = [
  cut("reef", [[-1, -2], [-1, 13], [6, 17], [13, 15], [19, 20], [27, 16], [34, 19], [34, -2]]),
  ...line("coral", [[5, 10], [9, 25], [7, 38], [13, 48], [13, 64]], 3.7),
  ...line("coral", [[9, 27], [15, 31], [19, 40], [19, 47]], 2.4),
  ...line("coral", [[8, 38], [3, 44], [3, 52]], 2.4),
  ...line("coral", [[12, 49], [7, 55], [7, 63]], 2.1),
  ...line("coral", [[13, 58], [18, 62], [19, 69]], 1.8),
  oval("bud", 13, 65, 2, 2),
  oval("bud", 7, 63, 1.65, 2),
  oval("bud", 3, 52, 1.6, 1.9),
  oval("bud", 19, 47, 1.6, 2),
  oval("bud", 19, 69, 1.3, 1.5),
  cut("kelp", [[21, 12], [24, 24], [20, 31], [23, 37], [26, 31], [27, 24], [24, 13]]),
  oval("bud", 25, 56, 1, 1)
];

const front = [
  ...line("coral", [[10, 5], [14, 27], [12, 41], [19, 60], [17, 72]], 3.5),
  ...line("coral", [[13, 30], [22, 38], [25, 49]], 2),
  ...line("coral", [[13, 44], [6, 54], [6, 63]], 2),
  oval("bud", 17, 72, 2, 2),
  oval("bud", 25, 49, 2, 2),
  oval("bud", 6, 63, 2, 2)
];

export default {
  id: "chroma-spire-coral-ladder", name: "Coral Ladder", palette, patches, front,
  surfaces: { metal: "#41677a" }
};
