import { bodyPrint, slant, line, facet } from "./body-print.js";

// Fold lines fan apart toward the bottom of the apron.
export default {
  ember: bodyPrint("ember",
    [slant(0.03,0.36,0.075),slant(0.36,0.50,0.092),slant(0.67,0.64,0.105),
      slant(0.86,0.75,0.04,"detail"),line(0.16,0.035,-0.06,"detail")],
    [slant(-0.13,0.27,0.14),slant(0.36,0.48,0.17),slant(0.87,0.72,0.13)]),
  tide: bodyPrint("tide",
    [line(0.21,0.065,-0.13),line(0.57,0.07,-0.19),line(0.86,0.045,-0.12,"detail"),
      slant(0.10,0.36,0.055),slant(0.47,0.54,0.055,"detail"),slant(0.84,0.73,0.055)],
    [line(0.30,0.105,-0.16),line(0.73,0.11,-0.13),slant(0.18,0.39,0.095),slant(0.82,0.69,0.095)]),
  aurora: bodyPrint("aurora",
    [facet(0.24,0.51,0.10,0.41),facet(0.41,0.47,0.065,0.30,"detail"),
      facet(0.58,0.42,0.105,0.40),facet(0.78,0.38,0.085,0.28,"detail"),line(0.82,0.034,-0.21)],
    [facet(0.32,0.54,0.19,0.43),facet(0.55,0.45,0.13,0.33,"detail"),facet(0.75,0.40,0.13,0.28)])
};
