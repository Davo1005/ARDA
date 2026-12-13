import ember from "./long-emitter-ember.js";
import tide from "./compact-emitter-tide.js";
import aurora from "./primary-aurora.js";

// Original shell prints. The nose repeats each finish at a wider stroke weight.
function stripe(ink, start, end, width) {
  return { ink, uv: [[start, 0], [start + width, 0], [end + width, 1], [end, 1]] };
}

const emberBands = [];
for (const start of [-0.24, 0.06, 0.36, 0.66]) {
  emberBands.push(stripe("stripe", start, start + 0.33, 0.075));
  emberBands.push(stripe("detail", start + 0.11, start + 0.44, 0.024));
}

const tideGrid = [];
for (const start of [0.12, 0.31, 0.50, 0.69, 0.88]) {
  tideGrid.push(stripe("detail", start, start, 0.024));
}
for (const height of [0.12, 0.34, 0.56, 0.78]) {
  tideGrid.push({ ink: "stripe", uv: [[0, height], [1, height], [1, height + 0.027], [0, height + 0.027]] });
}

const auroraTrellis = [];
for (const start of [-0.50, -0.25, 0, 0.25, 0.50, 0.75, 1]) {
  auroraTrellis.push(stripe("stripe", start, start + 0.45, 0.034));
  auroraTrellis.push(stripe("detail", start, start - 0.45, 0.034));
}

export const echoPrismFinishes = {
  ember: {
    palette: { ground: "#9d4c3d", stripe: "#ffd288", detail: "#783347" },
    surfaces: { glass: "#d58c64", glassLight: "#ffdfa2", glassShade: "#945348" },
    frontPatches: ember.frontPatches,
    patches: emberBands
  },
  tide: {
    palette: { ground: "#20577f", stripe: "#c5f7ff", detail: "#68b9cd" },
    surfaces: { glass: "#72b1c0", glassLight: "#dbf8ff", glassShade: "#386399" },
    frontPatches: tide.frontPatches,
    patches: tideGrid
  },
  aurora: {
    palette: { ground: "#52415f", stripe: "#97cbb4", detail: "#b398c0" },
    surfaces: { glass: "#8ab9c5", glassLight: "#cef6c9", glassShade: "#966cb3" },
    frontPatches: aurora.frontPatches,
    patches: auroraTrellis
  }
};
